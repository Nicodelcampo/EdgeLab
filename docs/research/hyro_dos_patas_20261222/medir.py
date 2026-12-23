"""Cuenta HyroTrader con FC84 + RUPTURA_NY_ALCISTA juntas (sólo DESC). Antes: opus_cripto_20261222/panel.py (arma _cache)."""
import sys, json, numpy as np, pandas as pd
from pathlib import Path
B = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(B / "opus_cripto_20261222"), str(B.parents[1])]
import motor as M
from edgelab.propfirm import cuenta
from edgelab.holdout import a5_bloque
d = M.cargar(); G = d["G"]; r = d["r"].to_numpy(); f = (d["F"] / 6).to_numpy(); E, IV = M.elegibles(d, True); R = M.rasgos(d, E, 84); s = M.triple(R) + .5 * R["FNEG"]
WA = sum(M.pesos(s, E, IV, 6, 12, 6, h, 0., False, False)[0] for h in range(6)) / 6
F = pd.read_csv(M.DIR / "SERIE_FC84_DESC.csv", index_col=0, parse_dates=True).iloc[:, 0]; ad = F.index
z = np.load(M.CA / "p1h.npz"); H = pd.DatetimeIndex(z["t"]); g = pd.date_range(H[0], H[-1], freq="1h"); C = pd.DataFrame(z["c"], index=H).reindex(g); r1 = C.pct_change(fill_method=None).clip(-.95, 1.5).to_numpy(); pc = C.shift(1).to_numpy()
hi, lo = (pd.DataFrame(z[k], index=H).reindex(g).to_numpy() / pc - 1 for k in "hl"); ix = G.get_indexer((g - pd.Timedelta(hours=1)).floor("4h") - pd.Timedelta(hours=4)); w = np.where(ix[:, None] >= 0, WA[ix], 0.)
fu = -np.nansum(w * f[G.get_indexer(g.floor("4h"))] / 4, 1) - np.abs(np.diff(w, axis=0, prepend=np.zeros((1, w.shape[1])))).sum(1) * .001
e = np.nansum(w * r1, 1) + fu; x = np.nansum(np.where(w > 0, w * lo, w * hi), 1) + fu; dg = g.normalize(); ac = pd.Series(e, index=g).groupby(dg).cumsum()
a = pd.DataFrame(dict(n=pd.Series(e, index=g).groupby(dg).sum(), m1=ac.groupby(dg).min(), mx=(ac - e + x).groupby(dg).min())).reindex(ad)
b = pd.read_csv(B / "opus_nuevo_cripto_20261222/SERIE_RUPTURA_NY_DESC.csv", index_col=0, parse_dates=True).reindex(ad).fillna(0.)
assert {a5_bloque(int(t.strftime("%Y%m%d"))) for t in ad} == {"DESC"}
sh = lambda v: float(v.mean() / v.std() * 365 ** .5); print("días", len(ad), "Sharpe FC84 1H", round(sh(a.n), 2), "ruptura", round(sh(b.neto), 2), "corr", round(a.n.corr(b.neto), 2)); P = cuenta.planes(); out = {}
ua, ub = a.n.std() * 365 ** .5, b.neto.std() * 365 ** .5                     # a volatilidad 1 cada pata
ESC = {"mitad": (.5, .5), "vecinos a la mitad": (.5 * 1.61 / 2.10, .5 * 1.03 / 1.28), "FC84 líquida a la mitad": (.5 * 1.04 / 2.10, .5 * 1.03 / 1.28), "sólo FC84 a la mitad": (.5, 0.), "cero": (0., 0.)}
for wa, wb in ((1, 0), (2, 1), (1, 1), (0, 1)):
    base = wa * a.n / ua + wb * b.neto / ub; sd = base.std() * 365 ** .5
    for v in (.12, .15, .20):
        for t, (fa, fb) in ESC.items():
            q = []
            for m in ("m1", "mx"):
                da, db = (1 - fa) * a.n.mean(), (1 - fb) * b.neto.mean(); n = (wa * (a.n - da) / ua + wb * (b.neto - db) / ub) * v / sd; mn = (wa * np.minimum(a[m] - da, 0) / ua + wb * np.minimum(b.minimo - db, 0) / ub) * v / sd
                y = cuenta.resumir(cuenta.correr(n, mn, P["HYRO_UN_PASO"], caminos=4000, dias=730, costo_plano=.002 * v / sd * wa / ua), 365); q += [y["p_retiro12"], y["neto12"]]
            out[f"{wa}:{wb}|v{int(v*100)}|{t}"] = q
T = pd.DataFrame(out, index=["P_1h", "neto_1h", "P_peor", "neto_peor"]).T; print(T.to_string()); T.to_csv(Path(__file__).with_name("CUENTA.csv"))
