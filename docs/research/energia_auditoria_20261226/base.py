"""Tabla por sesión de CL y NG hecha desde el parquet M1, sin usar edgelab.sdk (sólo el sellado). Uso: PYTHONPATH=. python base.py <salida.pkl>"""
import sys
import numpy as np, pandas as pd
from edgelab.holdout import a5_bloque
out = {}
for s in ("CL", "NG"):
    d = pd.read_parquet(f"data/m1nt8/{s}_M1_nonadj_utc.parquet")
    d = d[d.index < "2026-09-30 21:00"]                          # nada de la sesión 2026-10-01
    ny = d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    ses = (ny + pd.Timedelta(hours=6)).normalize()               # la sesión abre 18:00 y lleva la fecha del día siguiente
    k = (ses.year * 10000 + ses.month * 100 + ses.day).to_numpy()
    b = {int(x): a5_bloque(int(x)) == "DESC" for x in np.unique(k)}; ok = np.array([b[int(x)] for x in k])
    d, k = d[ok], k[ok]; m = (ny.hour * 60 + ny.minute).to_numpy()[ok]; m = np.where(m >= 1080, m - 1440, m)
    d = d.assign(k=k, m=m); g = d.groupby("k")
    def ab(a, tol=5): q = d[(d.m >= a) & (d.m <= a + tol)]; return q.groupby("k").open.first()
    def ult(a): q = d[d.m < a]; return q.groupby("k").close.last()
    f = d[d.m < 1019].groupby("k")
    R = pd.DataFrame(dict(hi=f.high.max(), lo=f.low.min(), ap=g.open.first(), ci=g.close.last(), m_fin=g.m.last(), velas=g.size(), vol=g.volume.sum()))
    for n, t in dict(e571=571, e572=572, e576=576, e625=625, e632=632, e645=645, e660=660, e870=870, e955=955).items(): R[n] = ab(t)
    R["c955"] = ult(955); R["c571"] = ult(571)
    j = d.close.to_numpy(); salto = np.abs(d.open.to_numpy()[1:] - j[:-1]); mis = k[1:] == k[:-1]
    R["salto_int"] = pd.Series(np.where(mis, salto, 0), k[1:]).groupby(level=0).max()
    R["salto_int_m"] = d.m.to_numpy()[1:][pd.DataFrame(dict(k=k[1:], s=np.where(mis, salto, 0))).reset_index(drop=True).groupby("k").s.idxmax().reindex(R.index).fillna(0).astype(int)]
    out[s] = R; print(s, len(R), R.index[0], R.index[-1], "mínimo precio", R.lo.min(), R.lo.idxmin()); del d, g, f
pd.to_pickle(out, sys.argv[1])
