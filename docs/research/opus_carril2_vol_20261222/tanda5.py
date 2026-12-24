"""Tanda 5: contraste de la regla candidata ALGUNA/REF4 (vecinos, mercados afuera, costo adverso, solapamiento con ID08, riesgo)."""
import json
import numpy as np, pandas as pd
import tanda4 as T4
T, M, a, D1, R = T4.T, T4.M, T4.a, T4.D1, T4.R; F = T4.F; F.clear(); add = T4.add; z = lambda c, v, x: T.ses(c, v, x, False); TOD = ["GC", "ZN", "ZB", "6J"]
M.CAN.update({f"sin_{m}": [k for k in TOD if k != m] for m in TOD})
def AL(e=1., w=6, u=.8, n=250):
    al = pd.concat({k: D1(k, (.05 if k in ("9D30", "30_3M") else .1) * e, w, u, n) for k in R}, axis=1); return al.max(axis=1).where(al["VIX"].notna())
B = AL(); s = z("REF4", "S", B)
for e in (.6, .8, 1.2, 1.6): add(f"caida_x{e}", "REF4", "S", z("REF4", "S", AL(e)))
for w in (4, 5, 8): add(f"w{w}", "REF4", "S", z("REF4", "S", AL(w=w)))
for u in (.7, .9): add(f"u{u}", "REF4", "S", z("REF4", "S", AL(u=u)))
for n in (150, 500): add(f"n{n}", "REF4", "S", z("REF4", "S", AL(n=n)))
for v in ("G", "G12", "S20", "S1630"): add("BASE", "REF4", v, z("REF4", v, B))
for st in (.75, 1.5): add("BASE", "REF4", "S", s, st=st)
for m in TOD: add("BASE", f"sin_{m}", "S", z(f"sin_{m}", "S", B)); add("solo", m, "S", z(m, "S", B)) if m != "x" else 0
add("BASE", "6E", "S", z("6E", "S", B)); add("rezago1_corto", "REF4", "S", -z("REF4", "S", T.sh(B, 1))); add("rezago1_corto_G12", "REF4", "G12", -z("REF4", "G12", T.sh(B, 1)))
D = pd.DataFrame(F); D.round(4).to_csv(T.AQ / "TANDA5.csv", index=False); pd.set_option("display.width", 250); print(len(D)); print(D.round(3).to_string())
l = T.tab("REF4", "S", 1, "R").mean(axis=1); ad = T.tab("REF4", "S", 1, "adv").mean(axis=1); g = T.tab("REF4", "S", 1, "bruto").mean(axis=1); on = s > 0
f = l.index.to_numpy(); ok = s.notna(); m = l.where(on, 0)[ok].groupby(f[ok] // 100).sum(); eq = m.cumsum()
id8 = M.S["CRUZA_ABAJO_1.1_x3"]; i = z("IDX4", "S", id8); r8 = T.tab("IDX4", "S", 1, "R").mean(axis=1).where(i > 0, 0); m8 = r8.groupby(r8.index // 100).sum(); c = pd.concat([m, m8, M.ibsM], axis=1).dropna(); c.columns = ["ref", "id08", "ibs"]
r = lambda x: round(float(x), 4); w = (m > 0).sum() / (m != 0).sum(); bl = np.random.default_rng(1); bs = np.array([bl.choice(m.to_numpy(), len(m)).mean() for _ in range(4000)]); sh = lambda x: r(x.mean() / x.std() * 12 ** .5)
o = dict(dias=int(on.sum()), bruto=r(g[on].mean()), neto=r(l[on].mean()), adverso=r(ad[on].mean()), t_dia=r(l[on].mean() / l[on].std() * on.sum() ** .5), p_boot=r((1 + (bs <= 0).sum()) / 4001), sharpe=sh(m), meses=len(m), acierto_dia=r((l[on] > 0).mean()), mdd_R=r((eq.cummax() - eq).max()), peor_dia=r(l[on].min()), corr=c.corr().round(3).to_dict(), sh_id08_mas_ref=sh(c.ref + c.id08), sh_ibs=sh(c.ibs), sh_ibs_mas_ref=sh(c.ibs + c.ref), sh_adverso=sh(ad.where(on, 0)[ok].groupby(f[ok] // 100).sum()),
         por_mercado=T.tab("REF4", "S", 1, "R")[on].mean().round(3).to_dict(), dow=l[on].groupby(pd.to_datetime(f[on].astype(str)).dayofweek).agg(["size", "mean"]).round(3).to_dict())
(T.AQ / "CANDIDATA.json").write_text(json.dumps(o, indent=1, default=float) + "\n", encoding="utf-8"); print(json.dumps(o, indent=0, default=float))
import glob; tot = {k: len(pd.read_csv(T.AQ / f"{k}.csv")) for k in ("TANDA1", "TANDA2", "TANDA3", "TANDA4", "TANDA5")}
from edgelab.sdk.stats import bh_fdr
A = pd.concat([pd.read_csv(T.AQ / f"{k}.csv").assign(t=k) for k in tot]); q = np.array(bh_fdr(A.p.tolist(), .1)[1]); lim = (A.nom.fillna("").str.contains("ALGUNA") & (A.can == "REF4") & (A.era == "todo")).to_numpy(); print(tot, sum(tot.values()), "q candidata", q[lim], "min p", A.p.min())
