#!/usr/bin/env python3
"""IMPULSO_0830_BONOS_20261217: sigue en ZN y ZB el impulso del dato macro (08:25 → 08:45 NY) hasta las 15:00 NY.

  python tools/impulso_0830_bonos_20261217.py

Idea ID04 de Gemini (docs/research/frentes_props_20261217/PROPUESTA_25_IDEAS_GEMINI_20261217.md). K68: excluye sesiones con empalme.
Reglas y decisión: docs/research/impulso_0830_bonos_20261217/PREREGISTRO.md."""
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

DIR = ROOT / "docs/research/impulso_0830_bonos_20261217"
MERCADOS = ("ZN", "ZB")
PRE, ENTRADA, SALIDA = 505, 525, 900                       # 08:25, 08:45 y 15:00 NY
VENTANA_UMBRAL, CUANTIL, VENTANA_R = 250, 0.75, 120


def reglas() -> dict[str, pd.DataFrame]:
    filas = []
    for m in MERCADOS:
        A = MC.aperturas(m, [PRE, ENTRADA, SALIDA], ("DESC", "REP"))
        A = A[~A.empalme.astype(bool)].dropna(subset=[PRE, ENTRADA, SALIDA])
        imp = np.log(A[ENTRADA] / A[PRE]) * 1e4; r = np.log(A[SALIDA] / A[ENTRADA]) * 1e4
        umbral = imp.abs().rolling(VENTANA_UMBRAL, min_periods=VENTANA_UMBRAL // 2).quantile(CUANTIL).shift(1)
        U = r.rolling(VENTANA_R).std().shift(1); c, ca = (MC.costo_pb(m, A[ENTRADA], escenario=e) for e in ("base", "adverso"))
        q = pd.DataFrame(dict(imp=imp, r=r, U=U, c=c, ca=ca, umbral=umbral, blq=A.blq)).dropna()
        q = q[q.imp != 0]; s = np.sign(q.imp)
        filas.append(pd.DataFrame(dict(fecha=q.index, bloque=q.blq, mercado=m, clase=np.where(q.imp.abs() >= q.umbral, "EVENTO", "NADA"),
                                       impulso_pb=q.imp, unidad_pb=q.U, bruto=s * q.r / q.U, costo=q.c / q.U, R=(s * q.r - q.c) / q.U,
                                       R_adv=(s * q.r - q.ca) / q.U, stop=False)))
    return {"IMPULSO_0830_BONOS": pd.concat(filas, ignore_index=True).sort_values(["fecha", "mercado"], ignore_index=True)}


def main(): print(json.dumps(RF.correr(DIR, reglas), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
