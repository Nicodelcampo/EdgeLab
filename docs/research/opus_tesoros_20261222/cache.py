"""Cache chico DESC: apertura cada 5 min y max/min de cada tramo de 5 min, por sesión."""
# K68: excluye — se guardan contigua/empalme y las reglas los filtran.
import sys, gc
from pathlib import Path
import numpy as np
from edgelab.sdk.senales import cargar, M0
from edgelab.holdout import a5_bloque
D = Path(__file__).parent
for s in sys.argv[1:]:
    M = cargar(s, ("DESC",)); n = len(M.ses)
    assert all(a5_bloque(int(f)) == "DESC" for f in M.ses) and M.ses.max() < 20261001
    k = np.arange(-330, 1000, 5); O = np.full((n, len(k)), np.nan, np.float32); H, L = O.copy(), O.copy()
    for j, a in enumerate(k):
        O[:, j] = M.primera(M.O, a, 15)                                  # primera apertura en 15 min, como el motor
        s1 = slice(M.col(a), M.col(a + 5)); h, l = M.H[:, s1], M.L[:, s1]; ok = np.isfinite(h).any(1)
        H[ok, j] = np.nanmax(h[ok], 1); L[ok, j] = np.nanmin(l[ok], 1)
    h, l = M.rango(570, 956)
    limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]
    np.savez_compressed(D / f"c_{s}.npz", ses=M.ses, k=k, O=O, H=H, L=L, limpia=limpia, contigua=M.contigua, empalme=M.empalme, rango=np.where(h > l, h - l, np.nan))
    print(s, n, M.ses[0], M.ses[-1], limpia.sum(), flush=True); del M; gc.collect()
