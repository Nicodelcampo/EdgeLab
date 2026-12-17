#!/usr/bin/env python3
"""NG_EIA_CONTINUACION_20261217: futuro de gas, a favor del movimiento 10:30–10:45 NY tras el informe de inventarios del jueves.

  python tools/ng_eia_continuacion_20261217.py

K68: excluye sesiones con empalme. Regla, costos y decisión: docs/research/ng_eia_continuacion_20261217/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path: sys.path.insert(0, _p)

from edgelab import costos  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402
from edgelab.sdk.datos import sesiones_y_velas_nt8 as cargar  # noqa: E402

DIR = ROOT / "docs/research/ng_eia_continuacion_20261217"; UMBRAL = {"NG_CONT": 0.0, "NG_CONT_U15": 0.15}


def operaciones() -> pd.DataFrame:
    S, D = cargar("NG"); D = D[D.m.between(630, 875)]; base, adv = (costos.friccion_rt_puntos("NG", e) for e in ("base", "adverso")); out = []
    for f, x in D.groupby("f"):
        s = S.loc[f]; m = x.m.to_numpy()
        if s.empalme or not (np.isfinite(s.atr) and s.atr > 0) or not {630, 644, 645} <= set(m) or not (m >= 865).any(): continue
        o, h, l, c = (x[k].to_numpy(float) for k in "ohlc"); i, j = int(np.searchsorted(m, 645)), int(np.searchsorted(m, 865)); mov = c[i - 1] - o[0]
        if mov == 0: continue
        z = 1 if mov > 0 else -1; e = o[i]; T = 0.5 * s.atr; st = e - z * T; toca = np.flatnonzero((l[i:j] <= st) if z > 0 else (h[i:j] >= st)); hay = bool(len(toca))
        sal = (min(st, o[i + toca[0]]) if z > 0 else max(st, o[i + toca[0]])) if hay else o[j]; g = z * (sal - e) / T
        out.append(dict(fecha=int(f), bloque=s.blq, dia=pd.Timestamp(str(f)).weekday(), lado=z, mov_atr=abs(mov) / s.atr, D=T, precio=e, bruto=g, spread=base / T, costo=base / T, R=g - base / T, R_adv=g - adv / T, stop=hay))
    return pd.DataFrame(out)


def reglas() -> dict[str, pd.DataFrame]:
    O = operaciones(); O["clase"] = np.where(O.dia == 3, "INFORME", "NADA"); return {k: O[O.mov_atr > u] for k, u in UMBRAL.items()}


def main(): print(json.dumps(RF.correr(DIR, reglas, "INFORME"), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
