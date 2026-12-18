#!/usr/bin/env python3
"""IBS_DIA_SIGUIENTE_RTH_20261217: ¿cuánto del IBS de índices vive dentro de la sesión regular siguiente? Señal IBS < 0,10 del rango
09:30–15:55 (cierre = apertura de 15:55); compra la apertura de las 09:30 de la sesión siguiente y vende a las 15:55 del mismo día, plana
de noche (apta para props). Placebo: la misma compra los días sin señal. Además describe la noche (15:55 → 09:30) de las mismas señales.

  python tools/ibs_dia_siguiente_rth_20261217.py

K61: la señal se conoce a las 15:55 de la víspera. K68: excluye sesiones con empalme y pares de sesiones no contiguas.
Reglas y decisión: docs/research/ibs_dia_siguiente_rth_20261217/PREREGISTRO.md."""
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

DIR = ROOT / "docs/research/ibs_dia_siguiente_rth_20261217"
BLOQUES = ("DESC", "REP")
INDICES = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K"}
RTH, CIERRE, IBS_TOPE, VENTANA_R, HUECO_DIAS = 570, 955, 0.10, 120, 4


def tabla(datos: str) -> pd.DataFrame:
    """Por sesión: IBS de la víspera, retorno de la noche (15:55 víspera → 09:30) y de la sesión (09:30 → 15:55), en pb."""
    S, D = sesiones_y_velas_nt8(datos, BLOQUES); x = D[(D.m >= RTH) & (D.m < CIERRE)].groupby("f").agg(h=("h", "max"), l=("l", "min"))
    A = MC.aperturas(datos, [RTH, CIERRE], BLOQUES); A = A.join(x)
    ibs = (A[CIERRE] - A.l) / (A.h - A.l); dias = pd.to_datetime(A.index.astype(str), format="%Y%m%d")
    contigua = (dias.to_series().diff().dt.days <= HUECO_DIAS).to_numpy(); emp = A.empalme.astype(bool) | A.empalme.astype(bool).shift(1, fill_value=True)
    q = pd.DataFrame(dict(ibs_prev=ibs.shift(1), noche=np.log(A[RTH] / A[CIERRE].shift(1)) * 1e4, dia=np.log(A[CIERRE] / A[RTH]) * 1e4, p=A[RTH], blq=A.blq))
    q = q[contigua & ~emp.to_numpy()]; q["U"] = q.dia.rolling(VENTANA_R, min_periods=VENTANA_R // 2).std().shift(1); return q.dropna()


def reglas() -> dict[str, pd.DataFrame]:
    filas = []
    for datos, micro in INDICES.items():
        q = tabla(datos); c, ca = (MC.costo_pb(micro, q.p, escenario=e) for e in ("base", "adverso"))
        filas.append(pd.DataFrame(dict(fecha=q.index, bloque=q.blq, mercado=datos, clase=np.where(q.ibs_prev < IBS_TOPE, "EVENTO", "NADA"),
                                       noche_R=q.noche / q.U, unidad_pb=q.U, bruto=q.dia / q.U, costo=c / q.U, R=(q.dia - c) / q.U, R_adv=(q.dia - ca) / q.U, stop=False)))
    return {"IBS_SESION_SIGUIENTE": pd.concat(filas, ignore_index=True).sort_values(["fecha", "mercado"], ignore_index=True)}


def main(): print(json.dumps(RF.correr(DIR, reglas), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
