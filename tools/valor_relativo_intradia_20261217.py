#!/usr/bin/env python3
"""VALOR_RELATIVO_INTRADIA_20261217: contra el desvío de la mañana entre oro y plata y entre euro y libra, sale 15:55 NY.

  python tools/valor_relativo_intradia_20261217.py

K68: excluye sesiones con empalme en cualquiera de las dos patas. Reglas y decisión: docs/research/valor_relativo_intradia_20261217/PREREGISTRO.md."""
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

DIR = ROOT / "docs/research/valor_relativo_intradia_20261217"
PARES = {"PLATA_ORO": ("SI", "GC"), "EURO_LIBRA": ("6E", "6B")}; INICIOS = {"NOCHE": 1085, "MANANA": 480}; SENIAL, ENTRADA, SALIDA = 600, 601, 955


def reglas() -> dict[str, pd.DataFrame]:
    out, ms = {}, [*INICIOS.values(), SENIAL, ENTRADA, SALIDA]; previo = lambda s: s.rolling(MC.VENTANA_BETA).std().shift(1)
    for par, (a, b) in PARES.items():
        A, B = (MC.aperturas(s, ms, ("DESC", "REP")) for s in (a, b)); x = MC.residuo(A, B, ENTRADA, SALIDA); U = previo(x.e)
        for n, ini in INICIOS.items():
            s = MC.residuo(A, B, ini, SENIAL).e; z = (s / previo(s)).reindex(x.index); q = x.assign(z=z, U=U).dropna(); q = q[q.z != 0]
            bruto = -np.sign(q.z) * q.e / q.U; c, ca = (MC.costo_pb(a, q.pa, b, q.pb, q.beta, e) / q.U for e in ("base", "adverso"))
            out[f"{par}_{n}"] = pd.DataFrame(dict(fecha=q.index, bloque=q.blq, clase=np.where(q.z.abs() >= 1.5, "EVENTO", "NADA"), lado=-np.sign(q.z), z=q.z, beta=q.beta, unidad_pb=q.U, bruto=bruto, costo=c, R=bruto - c, R_adv=bruto - ca, stop=False)).reset_index(drop=True)
    return out


def main(): print(json.dumps(RF.correr(DIR, reglas), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
