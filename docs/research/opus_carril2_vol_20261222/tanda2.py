"""Tanda 2: (A) curva a la apertura, dos lados, contra el control del propio movimiento nocturno; (B) oro y bonos tras descompresión;
(C) GVZ alto en índices: vecinos y control. Placebo: calendario corrido (400) dentro de los días válidos."""
import json
import numpy as np, pandas as pd
import medir as M, senales_vol as Z
from edgelab.sdk.stats import bh_fdr
a, S, AQ = M.a, M.S, M.AQUI; X0 = pd.read_parquet(AQ / "R_SESIONES.parquet"); rng = np.random.default_rng(20261222)
M.CAN.update({"REFUGIO": ["GC", "ZN", "ZB"]})
sh = lambda x, k: x.groupby(a.tramo).shift(k); mx = lambda x, k: x.groupby(a.tramo).transform(lambda s: s.rolling(k).max())
_c = {}
def tab(can, v, lado, k, st=1.0):
    key = (can, v, lado, k, st)
    if key not in _c: x = X0[X0.m.isin(M.CAN[can]) & (X0.v == v) & (X0.lado == lado) & (X0.st == st)]; _c[key] = x.pivot(index="fecha", columns="m", values=k)
    return _c[key]
def regla(can, v, s, st=1.0, sub=None):
    """s: serie por fecha en {-1,0,1,nan}."""
    L, C = tab(can, v, 1, "R", st), tab(can, v, -1, "R", st); GL, GC = tab(can, v, 1, "bruto", st), tab(can, v, -1, "bruto", st)
    if sub: L, C, GL, GC = (z[[sub]] for z in (L, C, GL, GC))
    l, c, gl, gc = (z.mean(axis=1) for z in (L, C, GL, GC)); s = s.reindex(l.index); ok = (s.notna() & l.notna() & c.notna()).to_numpy(); q = s.to_numpy()[ok]; f = l.index.to_numpy()[ok]; l, c, gl, gc = (z.to_numpy()[ok] for z in (l, c, gl, gc))
    pnl = lambda q: np.where(q > 0, l, np.where(q < 0, c, 0.)); w = pnl(q); n = int((q != 0).sum())
    if n < 30: return None
    m = pd.Series(w, index=f).groupby(f // 100).sum(); obs = w[q != 0].mean(); pl = np.array([(lambda z: pnl(z)[z != 0].mean())(np.roll(q, k)) for k in rng.integers(15, len(q) - 15, 400)])
    from math import erfc; t = m.mean() / m.std() * len(m) ** .5; g = np.where(q > 0, gl, gc)[q != 0].mean(); r = m[m.index >= 202200]; y = pd.Series(w, index=f).groupby(f // 10000).sum(); co = pd.concat([m, M.ibsM], axis=1).dropna().corr().iloc[0, 1]
    return dict(n=n, dm=n / len(m), largos=(q > 0).sum() / n, bruto=g, neto=obs, plac=pl.mean(), p_pl=(1 + (pl >= obs).sum()) / 401, sh=m.mean() / m.std() * 12 ** .5, sh22=r.mean() / r.std() * 12 ** .5 if r.std() > 0 else np.nan, sin3=m.sort_values()[:-3].sum() / len(m), p=.5 * erfc(t / 2 ** .5), anios=f"{(y > 0).sum()}/{len(y)}", corr=co)
def ses(can, v, x, dia): i = tab(can, v, 1, "R").index; return pd.Series(Z.a_sesion(a, x, i.to_numpy(), dia), index=i)
F = []
def add(bl, nom, can, v, s, **k):
    o = regla(can, v, s, **k)
    if o: F.append(dict(bl=bl, nom=nom, can=can, v=v, **o))
if __name__ == "__main__":
    ro = np.log(a.vix9d_open / a.vix_open); rc = sh(np.log(a.vix9d_close / a.vix_close), 1)
    E = {"VIX": np.log(a.vix_open / sh(a.vix_close, 1)), "9D": np.log(a.vix9d_open / sh(a.vix9d_close, 1)), "9D30": ro - rc}
    noche = tab("IDX4", "G", 1, "bruto", 0.0).mean(axis=1); nq = Z.rango(noche)
    for v in ("R", "T"):
        for c in (.1, .15, .2, .25, .33):
            for k, x in E.items(): q = ses("IDX4", v, Z.rango(x), True); add("A", f"{k}_LS{c}", "IDX4", v, ((q < c) * 1. - (q > 1 - c)).where(q.notna()))
            add("A", f"CONTROL_noche_LS{c}", "IDX4", v, ((nq > 1 - c) * 1. - (nq < c)).where(nq.notna()))
        z = pd.concat([ses("IDX4", v, ro, True), ses("IDX4", v, rc, True)], axis=1).dropna(); u = ((z[0] < 0) & (z[1] >= 0)) * 1. - ((z[0] >= 0) & (z[1] < 0)); add("A", "CRUCE_LS", "IDX4", v, u)
        qq = ses("IDX4", v, Z.rango(E["9D30"]), True); nn = nq.reindex(qq.index); add("A", "9D30_LS.2_noche_neutra", "IDX4", v, (((qq < .2) * 1. - (qq > .8)) * nn.between(.2, .8)).where(qq.notna() & nn.notna()))
    R = {"9D30": a.vix9d_close / a.vix_close, "30_3M": a.vix_close / a.VIX3M, "VIX": a.vix_close, "VVIX": a.VVIX}
    for d0 in (.03, .05, .08):
        T1 = {}
        for k, x in R.items():
            d = d0 if k in ("9D30", "30_3M") else 2 * d0; q = Z.rango(x); p5 = mx(x, 6); T1[k] = ((mx(q, 6) > .8) & (np.log(x / p5) < -d) & (np.log(sh(x, 1) / sh(p5, 1)) >= -d)).astype(float).where(q.notna() & sh(p5, 1).notna())
        al = pd.concat(T1, axis=1); T1["ALGUNA"] = al.max(axis=1).where(al["VIX"].notna())
        for k, s in T1.items():
            for can in ("GC", "BONOS", "REFUGIO"):
                add("B", f"D1_{k}_{d0}", can, "S", ses(can, "S", s, False))
                if k == "ALGUNA": add("B", f"D1x3_{k}_{d0}", can, "S", ses(can, "S", mx(s, 3), False))
    for h in (.6, .7, .8, .9):
        for k, x in {"GVZ": a.gvz_close, "CTRL_VIX": a.vix_close, "CTRL_VXN": a.vxn_close}.items():
            for n in (120, 250, 500): add("C", f"{k}_{h}_n{n}", "IDX4", "S", ses("IDX4", "S", (Z.rango(x, n) > h).astype(float).where(Z.rango(x, n).notna()), False))
    D = pd.DataFrame(F); D["q"] = bh_fdr(D.p.tolist(), .1)[1]; D.round(4).to_csv(AQ / "TANDA2.csv", index=False)
    pd.set_option("display.width", 250); print(len(D)); print(D.round(3).to_string())
