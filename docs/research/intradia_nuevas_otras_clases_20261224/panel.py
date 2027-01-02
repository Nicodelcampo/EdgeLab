"""Panel de 5 minutos por sesión CME (18:00-17:00 NY), sólo DESC, 13 futuros. Uso: panel.py <carpeta_cache>"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from edgelab.sdk.datos import sesiones_y_velas_nt8 as cargar
SAL = Path(sys.argv[1])
MK = "CL NG GC SI HG ZN ZB 6E 6B ES".split()
for s in MK:
    S, D = cargar(s, ("DESC",))
    D["k"] = ((D.m - 1080) % 1440) // 5                       # 0 = 18:00-18:05 (la marca es la APERTURA de la vela de un minuto)
    D = D[D.k < 276]; g = D.groupby(["f", "k"]); T = {}
    for n, x in dict(o=g.o.first(), h=g.h.max(), l=g.l.min(), c=g.c.last(), v=g.v.sum()).items():
        T[n] = x.unstack().reindex(index=S.index, columns=range(276)).to_numpy(np.float64)
    np.savez_compressed(SAL / f"{s}.npz", f=S.index.to_numpy(np.int64), atr=S.atr.to_numpy(float), emp=S.empalme.to_numpy(bool), cont=S.contigua.to_numpy(bool), bid=S.bid.to_numpy(), ccrudo=S.c_crudo.to_numpy(float), **T)
    r = D[(D.m >= 505) & (D.m <= 514)]; j = (r.h - r.l).groupby(r.m).mean()
    print(s, len(S), int(S.index[0]), int(S.index[-1]), "rango medio 08:28-08:32:", (j.loc[508:512] / j.mean()).round(2).tolist(), flush=True)
