"""Rehace con otro código la señal «tres de acuerdo» y el retorno 18:05→16:35 en NQ y CL, desde el panel sin las funciones de `medir.py`. Uso: verificar.py. K68: excluye igual que `medir.py`."""
import math
import sys
from pathlib import Path

import numpy as np

DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR), str(DIR.parents[2])]; import medir as Q  # noqa: E402

for s in ("NQ", "CL"):
    X = Q.mercado(s); M = Q.S.cargar_con_pasado(s, ("DESC",)); c = M.S.c16.to_numpy(float); at = np.asarray(Q.S.ancho_sesion(M), float); pos = {int(d): i for i, d in enumerate(M.ses)}; igual = tot = 0; suma = []
    P = [0.0]; ult = c[0]
    for i in range(1, len(c)):
        P.append(P[-1] + (math.log(c[i] / ult) if np.isfinite(c[i]) and np.isfinite(ult) and not M.empalme[i] else 0.0)); ult = c[i] if np.isfinite(c[i]) else ult
    for d in X.index:
        i = pos[int(d)]; j = i - 1
        while j >= 0 and not np.isfinite(c[j]): j -= 1
        if j < 251: continue
        g = {np.sign(round(P[j] - P[j - n], 12)) for n in (20, 60, 250)}; mia = g.pop() if len(g) == 1 else 0.0; tot += 1; igual += mia == X["s", "tres de acuerdo"][d]
        a, z = (next((M.O[i, k - Q.S.M0] for k in range(m, m + 10) if np.isfinite(M.O[i, k - Q.S.M0])), np.nan) for m in (-355, 995)); suma.append(mia * (z - a) / at[i] if mia else np.nan)
    q = X["s", "tres de acuerdo"].abs() > 0; print(s, "señales iguales", igual, "de", tot, "| bruto", round(np.nanmean(suma), 4), "contra", round(float((X["s", "tres de acuerdo"] * X["r", "18:05→16:35"])[q].mean()), 4))
