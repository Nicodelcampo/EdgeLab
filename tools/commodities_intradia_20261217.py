#!/usr/bin/env python3
"""COMMODITIES_INTRADIA_20261217: relevo Londres–NY en CL, HG y SI (idea ID05 de Gemini); ID27, ID60 e ID61 se contaron y quedaron
fuera por frecuencia (CONTADAS_FUERA). Placebo: la misma dirección los días sin la condición.

  python tools/commodities_intradia_20261217.py

K61: umbrales con sesiones previas y señales terminadas antes de la entrada. K68: excluye sesiones con empalme.
Reglas y decisión: docs/research/commodities_intradia_20261217/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

from edgelab.research import movimiento_costo as MC  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402
from edgelab.sdk.datos import sesiones_y_velas_nt8  # noqa: E402

DIR = ROOT / "docs/research/commodities_intradia_20261217"
BLOQUES = ("DESC", "REP")
VENTANA_UMBRAL, VENTANA_R, TERCIO, MEDIANA, IBS_EXTREMO, REZAGO, DIAS_SEMANA = 250, 120, 2 / 3, 0.5, 0.15, 0.25, 5
MIERCOLES = 2


def _q(s: pd.Series, p: float) -> pd.Series: return s.rolling(VENTANA_UMBRAL, min_periods=VENTANA_UMBRAL // 2).quantile(p).shift(1)


def rango(sym: str, ini: int, fin: int) -> pd.DataFrame:
    """Máximo y mínimo por sesión en [ini, fin) minutos NY; si ini > fin cruza la medianoche (ini es de la víspera)."""
    _, D = sesiones_y_velas_nt8(sym, BLOQUES); x = D[(D.m >= ini) | (D.m < fin)] if ini > fin else D[(D.m >= ini) & (D.m < fin)]
    return x.groupby("f").agg(h=("h", "max"), l=("l", "min"))


def _ap(sym, minutos): A = MC.aperturas(sym, list(minutos), BLOQUES); return A[~A.empalme.astype(bool)]


def _filas(sym, A, ent, sal, d, evento) -> pd.DataFrame:
    r = np.log(A[sal] / A[ent]) * 1e4; U = r.rolling(VENTANA_R, min_periods=VENTANA_R // 2).std().shift(1); c, ca = (MC.costo_pb(sym, A[ent], escenario=e) for e in ("base", "adverso"))
    q = pd.DataFrame(dict(r=r, U=U, c=c, ca=ca, d=d, ev=evento, blq=A.blq)).dropna(); q = q[q.d != 0]
    return pd.DataFrame(dict(fecha=q.index, bloque=q.blq, mercado=sym, clase=np.where(q.ev.astype(bool), "EVENTO", "NADA"), unidad_pb=q.U,
                             bruto=q.d * q.r / q.U, costo=q.c / q.U, R=(q.d * q.r - q.c) / q.U, R_adv=(q.d * q.r - q.ca) / q.U, stop=False))


def relevo_londres(sym: str) -> pd.DataFrame:
    """ID05: Asia (18:00–03:00) comprimida (tercio inferior del rango) y Londres (03:00→08:00) grande (tercio superior): sigue a Londres 08:05→14:30."""
    A = _ap(sym, (180, 480, 485, 870)); R = rango(sym, 1080, 180).reindex(A.index)
    asia = np.log(R.h / R.l) * 1e4; lon = np.log(A[480] / A[180]) * 1e4
    ev = (asia <= _q(asia, 1 - TERCIO)) & (lon.abs() >= _q(lon.abs(), TERCIO))
    return _filas(sym, A, 485, 870, np.sign(lon), ev & _q(asia, 1 - TERCIO).notna())


def retroceso_globex(sym: str) -> pd.DataFrame:
    """ID27: semana previa grande (tercio superior de |5 sesiones|) y Globex 18:00→09:00 en contra (|.| ≥ mediana): a favor de la semana 09:05→14:30."""
    A = _ap(sym, (1080, 540, 545, 870)); S, _ = sesiones_y_velas_nt8(sym, BLOQUES); c = S.c.reindex(A.index)
    sem = np.log(c / c.shift(DIAS_SEMANA)).shift(1) * 1e4; glo = np.log(A[540] / A[1080]) * 1e4
    ev = (sem.abs() >= _q(sem.abs(), TERCIO)) & (np.sign(glo) == -np.sign(sem)) & (glo.abs() >= _q(glo.abs(), MEDIANA))
    return _filas(sym, A, 545, 870, np.sign(sem), ev)


def desequilibrio_manana(sym: str) -> pd.DataFrame:
    """ID60: sin miércoles; rango 09:00–11:00 ≥ mediana y cierre de la mañana en el 15 % extremo: a favor 11:05→14:30."""
    A = _ap(sym, (660, 665, 870)); R = rango(sym, 540, 660).reindex(A.index); rg = np.log(R.h / R.l) * 1e4
    ibs = (A[660] - R.l) / (R.h - R.l); dias = pd.to_datetime(A.index.astype(str), format="%Y%m%d").weekday
    ev = (rg >= _q(rg, MEDIANA)) & ((ibs >= 1 - IBS_EXTREMO) | (ibs <= IBS_EXTREMO)) & (dias != MIERCOLES)
    return _filas(sym, A, 665, 870, np.sign(ibs - MEDIANA), ev)


def oro_lidera(sym: str) -> pd.DataFrame:
    """ID61: oro 03:00→09:00 grande (tercio superior) y el metal rezagado (avance a favor < 0,25 de su desvío): metal a favor del oro 09:05→14:30."""
    G = _ap("GC", (180, 540)); A = _ap(sym, (180, 540, 545, 870)); g = (np.log(G[540] / G[180]) * 1e4).reindex(A.index)
    m = np.log(A[540] / A[180]) * 1e4; um = m.rolling(VENTANA_R, min_periods=VENTANA_R // 2).std().shift(1)
    ev = (g.abs() >= _q(g.abs(), TERCIO)) & (np.sign(g) * m < REZAGO * um)
    return _filas(sym, A, 545, 870, np.sign(g), ev)


# Contadas sin resultados y fuera por frecuencia (< 4 operaciones/mes medidas): retroceso_globex 1,7, desequilibrio_manana 2,6, oro_lidera 2,8.
CONTADAS_FUERA = {"CL_RETROCESO_GLOBEX": (retroceso_globex, ("CL",)), "CL_DESEQUILIBRIO_MANANA": (desequilibrio_manana, ("CL",)),
                  "ORO_LIDERA_METALES": (oro_lidera, ("SI", "HG"))}
REGLAS = {"RELEVO_LONDRES_NY": (relevo_londres, ("CL", "HG", "SI"))}


def reglas() -> dict[str, pd.DataFrame]:
    return {k: pd.concat([f(s) for s in syms], ignore_index=True).sort_values(["fecha", "mercado"], ignore_index=True) for k, (f, syms) in REGLAS.items()}


def main(): print(json.dumps(RF.correr(DIR, reglas), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
