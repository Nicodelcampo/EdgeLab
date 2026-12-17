#!/usr/bin/env python3
"""GEX_REGIMEN_INTRADIA_20261217: con la gamma de los dealers del cierre previo, sigue (GEX bajo) o revierte (GEX alto) la primera hora
de los índices US, de 10:30 a 15:55 NY, con costo de micros.

  python tools/gex_regimen_intradia_20261217.py

Idea ID01 de Gemini; pista F-GEX-DIA-TENDENCIA-REV. K61: GEX de una fecha anterior a la sesión. K68: excluye sesiones con empalme.
Reglas y decisión: docs/research/gex_regimen_intradia_20261217/PREREGISTRO.md."""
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

DIR = ROOT / "docs/research/gex_regimen_intradia_20261217"
GEX = ROOT / "data/dix/DIX_squeezemetrics_20261212.csv"
MERCADOS = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K"}
APERTURA, ENTRADA, SALIDA = 570, 630, 955                  # 09:30, 10:30 y 15:55 NY
VENTANA_PCT, BAJO, ALTO, VENTANA_MOV, CUANTIL_MOV, VENTANA_R = 250, 0.2, 0.8, 250, 2 / 3, 120


def gex_previo() -> pd.Series:
    """Percentil causal del GEX (250 fechas previas, incluida la propia) indexado por la primera sesión posterior (K61)."""
    g = pd.read_csv(GEX, parse_dates=["date"]).dropna(subset=["gex"]).set_index("date").gex.sort_index()
    pct = g.rolling(VENTANA_PCT, min_periods=VENTANA_PCT // 2).apply(lambda v: (v[:-1] < v[-1]).mean(), raw=True)
    return pct.dropna()


def reglas() -> dict[str, pd.DataFrame]:
    pct = gex_previo(); filas = {"GEX_BAJO_SIGUE": [], "GEX_ALTO_REVIERTE": []}
    for datos, micro in MERCADOS.items():
        A = MC.aperturas(datos, [APERTURA, ENTRADA, SALIDA], ("DESC", "REP"))
        A = A[~A.empalme.astype(bool)].dropna(subset=[APERTURA, ENTRADA, SALIDA])
        dias = pd.to_datetime(A.index.astype(str), format="%Y%m%d")
        g = pd.Series(pct.reindex(pct.index.union(dias)).ffill().shift(1).reindex(dias).to_numpy(), index=A.index)   # fecha GEX < sesión
        h1 = np.log(A[ENTRADA] / A[APERTURA]) * 1e4; r = np.log(A[SALIDA] / A[ENTRADA]) * 1e4
        um = h1.abs().rolling(VENTANA_MOV, min_periods=VENTANA_MOV // 2).quantile(CUANTIL_MOV).shift(1)
        U = r.rolling(VENTANA_R).std().shift(1); c, ca = (MC.costo_pb(micro, A[ENTRADA], escenario=e) for e in ("base", "adverso"))
        q = pd.DataFrame(dict(g=g, h1=h1, r=r, U=U, c=c, ca=ca, um=um, blq=A.blq)).dropna()
        q = q[(q.h1.abs() >= q.um) & (q.h1 != 0)]                  # sólo primeras horas grandes: la condición de régimen es la prueba
        for k, s, ev in (("GEX_BAJO_SIGUE", 1.0, q.g <= BAJO), ("GEX_ALTO_REVIERTE", -1.0, q.g >= ALTO)):
            d = s * np.sign(q.h1)
            filas[k].append(pd.DataFrame(dict(fecha=q.index, bloque=q.blq, mercado=datos, clase=np.where(ev, "EVENTO", "NADA"), gex_pct=q.g,
                                              h1_pb=q.h1, unidad_pb=q.U, bruto=d * q.r / q.U, costo=q.c / q.U, R=(d * q.r - q.c) / q.U,
                                              R_adv=(d * q.r - q.ca) / q.U, stop=False)))
    return {k: pd.concat(v, ignore_index=True).sort_values(["fecha", "mercado"], ignore_index=True) for k, v in filas.items()}


def main(): print(json.dumps(RF.correr(DIR, reglas), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
