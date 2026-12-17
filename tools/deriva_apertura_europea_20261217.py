#!/usr/bin/env python3
"""DERIVA_APERTURA_EUROPEA_20261217: compra índices US (micros) de 01:30 a 03:30 NY tras una venta en la sesión regular previa.

  python tools/deriva_apertura_europea_20261217.py

K68: excluye sesiones con empalme. Reglas y decisión: docs/research/deriva_apertura_europea_20261217/PREREGISTRO.md."""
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

DIR = ROOT / "docs/research/deriva_apertura_europea_20261217"
MERCADOS = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K"}  # datos del mini, costo del micro que se opera en la prop
ENTRADA, SALIDA, RTH_INI, ULT_INI, RTH_FIN = 90, 210, 570, 900, 955
CONDICION = {"VENTA_DIA": RTH_INI, "VENTA_ULTIMA_HORA": ULT_INI}; VENTANA_UMBRAL, CUANTIL, VENTANA_R, HUECO_DIAS = 250, 1 / 3, 120, 4


def reglas() -> dict[str, pd.DataFrame]:
    filas = {k: [] for k in CONDICION}
    for datos, micro in MERCADOS.items():
        A = MC.aperturas(datos, [ENTRADA, SALIDA, RTH_INI, ULT_INI, RTH_FIN], ("DESC", "REP"))
        A = A[~A.empalme.astype(bool)].dropna(subset=[ENTRADA, SALIDA])
        dias = pd.to_datetime(A.index.astype(str), format="%Y%m%d"); contigua = (dias.to_series().diff().dt.days <= HUECO_DIAS).to_numpy()
        r = np.log(A[SALIDA] / A[ENTRADA]) * 1e4; U = r.rolling(VENTANA_R).std().shift(1)
        c, ca = (MC.costo_pb(micro, A[ENTRADA], escenario=e) for e in ("base", "adverso"))
        for k, ini in CONDICION.items():
            previa = (np.log(A[RTH_FIN] / A[ini]) * 1e4).shift(1).where(contigua)  # sesión regular de la víspera: conocida a las 16:00
            umbral = previa.rolling(VENTANA_UMBRAL, min_periods=VENTANA_UMBRAL // 2).quantile(CUANTIL).shift(1)
            q = pd.DataFrame(dict(r=r, U=U, c=c, ca=ca, previa=previa, umbral=umbral, blq=A.blq)).dropna()
            filas[k].append(pd.DataFrame(dict(fecha=q.index, bloque=q.blq, mercado=datos, clase=np.where(q.previa <= q.umbral, "EVENTO", "NADA"),
                                              previa_pb=q.previa, unidad_pb=q.U, bruto=q.r / q.U, costo=q.c / q.U, R=(q.r - q.c) / q.U,
                                              R_adv=(q.r - q.ca) / q.U, stop=False)))
    return {k: pd.concat(v, ignore_index=True).sort_values(["fecha", "mercado"], ignore_index=True) for k, v in filas.items()}


def main(): print(json.dumps(RF.correr(DIR, reglas), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
