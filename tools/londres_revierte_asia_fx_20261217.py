#!/usr/bin/env python3
"""LONDRES_REVIERTE_ASIA_FX_20261217: en 6E y 6B, opera en contra de una sesión asiática grande (18:00 → 03:00 NY) desde 03:05 hasta 09:30
NY. Placebo: la misma operación los días con Asia chica.

  python tools/londres_revierte_asia_fx_20261217.py

Idea ID32 de Gemini. K68: excluye sesiones con empalme. Reglas y decisión: docs/research/londres_revierte_asia_fx_20261217/PREREGISTRO.md."""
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

DIR = ROOT / "docs/research/londres_revierte_asia_fx_20261217"
MERCADOS = ("6E", "6B")
ASIA_INI, ASIA_FIN, ENTRADA, SALIDA = 1080, 180, 185, 570   # 18:00 (víspera), 03:00, 03:05 y 09:30 NY
VENTANA_UMBRAL, CUANTIL, VENTANA_R = 250, 2 / 3, 120


def reglas() -> dict[str, pd.DataFrame]:
    filas = []
    for m in MERCADOS:
        A = MC.aperturas(m, [ASIA_INI, ASIA_FIN, ENTRADA, SALIDA], ("DESC", "REP"))
        A = A[~A.empalme.astype(bool)].dropna(subset=[ASIA_INI, ASIA_FIN, ENTRADA, SALIDA])
        asia = np.log(A[ASIA_FIN] / A[ASIA_INI]) * 1e4; r = np.log(A[SALIDA] / A[ENTRADA]) * 1e4
        um = asia.abs().rolling(VENTANA_UMBRAL, min_periods=VENTANA_UMBRAL // 2).quantile(CUANTIL).shift(1)
        U = r.rolling(VENTANA_R).std().shift(1); c, ca = (MC.costo_pb(m, A[ENTRADA], escenario=e) for e in ("base", "adverso"))
        q = pd.DataFrame(dict(asia=asia, r=r, U=U, c=c, ca=ca, um=um, blq=A.blq)).dropna(); q = q[q.asia != 0]; d = -np.sign(q.asia)
        filas.append(pd.DataFrame(dict(fecha=q.index, bloque=q.blq, mercado=m, clase=np.where(q.asia.abs() >= q.um, "EVENTO", "NADA"), asia_pb=q.asia,
                                       unidad_pb=q.U, bruto=d * q.r / q.U, costo=q.c / q.U, R=(d * q.r - q.c) / q.U, R_adv=(d * q.r - q.ca) / q.U, stop=False)))
    return {"LONDRES_REVIERTE_ASIA": pd.concat(filas, ignore_index=True).sort_values(["fecha", "mercado"], ignore_index=True)}


def main(): print(json.dumps(RF.correr(DIR, reglas), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
