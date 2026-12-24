"""Verificador: grilla propia de 5 min por sesion (solo DESC). K68: guarda contigua/empalme."""
import sys, gc
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk.datos import sesiones_y_velas_nt8
from edgelab.holdout import a5_bloque
A = Path(__file__).parent / "_c"; A.mkdir(exist_ok=True)
for s in sys.argv[1:]:
    S, D = sesiones_y_velas_nt8(s, ("DESC",)); D = D[["f", "m", "o", "h", "l", "c"]]
    assert all(a5_bloque(int(x)) == "DESC" for x in D.f.unique()) and D.f.max() < 20261001
    k = np.where(D.m >= 1080, D.m - 1440, D.m); ok = k < 1000; D = D[ok]; b = (k[ok] + 360) // 5
    g = D.groupby([D.f.to_numpy(), b], sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
    ses = S.index.to_numpy(np.int64); i = np.searchsorted(ses, g.index.get_level_values(0)); j = g.index.get_level_values(1).to_numpy(int); Z = {}
    for q in "ohlc": Z[q] = np.full((len(ses), 272), np.nan, np.float32 if s != "6J" else float); Z[q][i, j] = g[q].to_numpy()
    np.savez_compressed(A / f"{s}.npz", ses=ses, contigua=S.contigua.to_numpy(bool), empalme=S.empalme.to_numpy(bool), adj=S.c16.to_numpy(float), **Z)
    print(s, len(ses), ses[0], ses[-1], int(S.empalme.sum()), flush=True); del S, D, g; gc.collect()
