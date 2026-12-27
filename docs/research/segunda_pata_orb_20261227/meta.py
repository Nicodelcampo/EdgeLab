"""Cuánto tiene que rendir una segunda pata independiente. La pata inventada tiene la forma de los días de ORB_NQ, sorteada aparte (relación cero), con otro tamaño y otro nivel. Uso: meta.py → META.csv

K68: excluye — hereda las operaciones de `cuenta.py`."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR)); import medir as Q  # noqa: E402

if __name__ == "__main__":
    d, _ = Q.CU.dias(); d = d[d.index >= Q.DESDE]; op = d.R.notna().to_numpy(); media = d.R.mean(); d = d.fillna(0.0); base = (d.R * d.usd).to_numpy(); u = d.usd[op].mean(); n = len(d); N, H = 4000, Q.H; out = []
    J1, J2 = (((np.random.default_rng(s).integers(0, n, (N, H // Q.BL + 1))[:, :, None] + np.arange(Q.BL)) % n).reshape(N, -1)[:, :H] for s in (5, 6)); idx = np.arange(N * H).reshape(N, H)
    def serie(r):
        c = np.where(op, base[op].mean() * (1 - r / media) + 2.0 * d.ops * (r > 0), 0.0); return base - c, np.minimum((d.lo * d.usd).to_numpy() - c, 0)
    p, l = serie(.092); 
    for tam in (.25, .5, 1.0):
        for r in (0.0, .03, .05, .092, .137):
            q, m = serie(r); x = Q.correr((p[J1] + tam * q[J2]).ravel(), (l[J1] + tam * m[J2]).ravel(), idx)[:, 1]; out.append(dict(tamano_contra_orb=tam, neto_R_por_dia=r, usd_mes=base[op].mean() * r / media * tam * op.mean() * 21, neto12=x.mean(), pierde=(x < 0).mean()))
    x = Q.correr(p[J1].ravel(), l[J1].ravel(), idx)[:, 1]; out.insert(0, dict(tamano_contra_orb=0, neto_R_por_dia=0, usd_mes=0, neto12=x.mean(), pierde=(x < 0).mean())); C = pd.DataFrame(out).round(3); C.to_csv(DIR / "META.csv", index=False, lineterminator="\n"); print(round(u), C.to_string())
