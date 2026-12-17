#!/usr/bin/env python3
"""SENAL_NOCTURNA_CRUZADA_20261217: un movimiento grande de otro mercado antes de la entrada (yen, Nikkei frente a ES, bonos antes de la
apertura, cobre, crudo) marca la dirección de la sesión regular del mercado operado. Cinco reglas fijas (ideas ID51, ID52, ID55, ID56 e
ID57 de Gemini). Placebo de cada regla: la misma operación los días con señal chica.

  python tools/senal_nocturna_cruzada_20261217.py

K61: la señal termina antes de la entrada y la correlación de ID55 usa sesiones previas. K68: excluye sesiones con empalme en cualquiera
de los mercados. Reglas y decisión: docs/research/senal_nocturna_cruzada_20261217/PREREGISTRO.md."""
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

DIR = ROOT / "docs/research/senal_nocturna_cruzada_20261217"
INDICES = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K"}
# regla: (señal, minutos de la señal, signo, operados {datos: costo}, entrada, salida); 1080 = 18:00 NY de la víspera
REGLAS = {
    "YEN_A_INDICES": ("6J", (1080, 510), -1, INDICES, 575, 955),
    "NIKKEI_MENOS_ES_A_INDICES": ("NKD-ES", (1140, 120), 1, INDICES, 575, 955),
    "BONOS_PREAPERTURA_A_NQ_RTY": ("ZN*corr", (505, 565), 1, {"NQ": "MNQ", "RTY": "M2K"}, 575, 955),
    "COBRE_A_RTY_YM": ("HG", (1080, 540), 1, {"RTY": "M2K", "YM": "MYM"}, 575, 955),
    "CRUDO_A_BONOS": ("CL", (1080, 510), -1, {"ZN": "ZN", "ZB": "ZB"}, 515, 900),
}
VENTANA_UMBRAL, CUANTIL, VENTANA_R, VENTANA_CORR = 250, 2 / 3, 120, 60


def _ap(sym: str, minutos) -> pd.DataFrame:
    A = MC.aperturas(sym, list(minutos), ("DESC", "REP")); return A[~A.empalme.astype(bool)]


def senal(nombre: str, ini: int, fin: int) -> pd.Series:
    """Retorno de la señal en pb, indexado por sesión. «NKD-ES»: diferencia; «ZN*corr»: ZN por el signo de la correlación diaria ES–ZN
    de las 60 sesiones previas (15:55 a 15:55)."""
    if nombre == "NKD-ES":
        a, b = _ap("NKD", (ini, fin)), _ap("ES", (ini, fin))
        return (np.log(a[fin] / a[ini]) - np.log(b[fin] / b[ini])).dropna() * 1e4
    if nombre == "ZN*corr":
        z, e = _ap("ZN", (ini, fin, 955)), _ap("ES", (955,))
        rz, re_ = np.log(z[955]).diff(), np.log(e[955]).diff()
        x = pd.DataFrame(dict(rz=rz, re=re_)).dropna(); co = x.rz.rolling(VENTANA_CORR).corr(x.re).shift(1)
        s = np.log(z[fin] / z[ini]) * 1e4
        return (s * np.sign(co.reindex(s.index))).dropna()
    a = _ap(nombre, (ini, fin)); return (np.log(a[fin] / a[ini]) * 1e4).dropna()


def reglas() -> dict[str, pd.DataFrame]:
    out = {}
    for k, (nom, (ini, fin), signo, oper, ent, sal) in REGLAS.items():
        s = senal(nom, ini, fin); um = s.abs().rolling(VENTANA_UMBRAL, min_periods=VENTANA_UMBRAL // 2).quantile(CUANTIL).shift(1); filas = []
        for datos, costo in oper.items():
            A = _ap(datos, (ent, sal)).dropna(subset=[ent, sal]); r = np.log(A[sal] / A[ent]) * 1e4; U = r.rolling(VENTANA_R).std().shift(1)
            c, ca = (MC.costo_pb(costo, A[ent], escenario=e) for e in ("base", "adverso"))
            q = pd.DataFrame(dict(s=s, um=um, r=r, U=U, c=c, ca=ca, blq=A.blq)).dropna(); q = q[q.s != 0]; d = signo * np.sign(q.s)
            filas.append(pd.DataFrame(dict(fecha=q.index, bloque=q.blq, mercado=datos, clase=np.where(q.s.abs() >= q.um, "EVENTO", "NADA"), senal_pb=q.s,
                                           unidad_pb=q.U, bruto=d * q.r / q.U, costo=q.c / q.U, R=(d * q.r - q.c) / q.U, R_adv=(d * q.r - q.ca) / q.U, stop=False)))
        out[k] = pd.concat(filas, ignore_index=True).sort_values(["fecha", "mercado"], ignore_index=True)
    return out


def main(): print(json.dumps(RF.correr(DIR, reglas), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
