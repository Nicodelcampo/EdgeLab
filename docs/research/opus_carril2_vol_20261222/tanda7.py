"""Tanda 7: el yen solo. Curvas por separado, épocas, percentil, stops y salidas, y controles (yen que cayó, índices que subieron, VIX que cayó) sin la señal."""
import contextlib, io, json
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()): import tanda5 as T5
T, Z, a, F, z = T5.T, T5.T4.Z, T5.a, T5.F, T5.z; F.clear(); add = T5.add; B = T5.B; s = z("6J", "S", B)
add("BASE", "6J", "S", s, (None, (2006, 2011), (2011, 2014), (2014, 2018), (2018, 2022), (2022, 2027)))
for k, d in (("9D30", .05), ("30_3M", .05), ("VIX", .1), ("VVIX", .1)): add(f"solo_{k}", "6J", "S", z("6J", "S", T5.D1(k, d)))
for u in (.7, .9): add(f"u{u}", "6J", "S", z("6J", "S", T5.AL(u=u)))
for w in (4, 5, 8): add(f"w{w}", "6J", "S", z("6J", "S", T5.AL(w=w)))
for st in (.5, .75, 1.5, 0.0): add("BASE", "6J", "S", s, st=st)
for v in ("G1", "G", "G12", "L", "S20", "S1630"): add("BASE", "6J", v, z("6J", v, B))
P = pd.read_parquet(T.AQ / "_prev_refugio.parquet"); p = P[P.m == "6J"].set_index("fecha").prev.reindex(s.index); q = Z.rango(p); ix = pd.concat({k: pd.read_parquet(T.AQ / f"_prev_{k}.parquet").set_index("fecha").ret_prev for k in ("ES", "NQ", "YM")}, axis=1).mean(axis=1).reindex(s.index); qi = Z.rango(ix)
dv = Z.rango(np.log(a.vix_close / T.sh(a.vix_close, 1))); qv = z("6J", "S", dv); no = s == 0; c = lambda x, *r: x.astype(float).where(np.logical_and.reduce([k.notna() for k in (s, *r)]))
add("CTRL_yen_cayó.2_sin_señal", "6J", "S", c((q < .2) & no, q)); add("CTRL_indices_subieron.2_sin_señal", "6J", "S", c((qi > .8) & no, qi)); add("CTRL_VIX_cayó.15_sin_señal", "6J", "S", c((qv < .15) & no, qv)); add("CTRL_VIX_cayó.15_todo", "6J", "S", c(qv < .15, qv))
add("señal_yen_cayó", "6J", "S", c((s > 0) & (q < .5), q)); add("señal_yen_no_cayó", "6J", "S", c((s > 0) & (q >= .5), q))
D = pd.DataFrame(F); D.round(4).to_csv(T.AQ / "TANDA7.csv", index=False); print(len(D)); print(D.drop(columns=["bl"], errors="ignore").round(3).to_string())
l, ad = (T.tab("6J", "S", 1, k)["6J"] for k in ("R", "adv")); on = s > 0; f = l.index.to_numpy(); ok = s.notna(); m = l.where(on, 0)[ok].groupby(f[ok] // 100).sum(); e = m.cumsum(); m2 = ad.where(on, 0)[ok].groupby(f[ok] // 100).sum(); x = l[on]
rg = np.random.default_rng(1); bs = np.array([rg.choice(m.to_numpy(), len(m)).mean() for _ in range(20000)]); dw = x.groupby(pd.to_datetime(f[on].astype(str)).dayofweek).mean().round(3).to_dict()
o = dict(neto_adverso=x.size and ad[on].mean(), sharpe_adverso=m2.mean() / m2.std() * 12 ** .5, p_boot=(1 + (bs <= 0).sum()) / 20001, t_dia=x.mean() / x.std() * len(x) ** .5, mdd_R=(e.cummax() - e).max(), acierto=(x > 0).mean(), sin_10_mejores_dias=x.sort_values()[:-10].mean(), dow=dw, corr=pd.concat([m, T5.m8, T5.M.ibsM], axis=1).dropna().corr().iloc[0].round(3).tolist())
(T.AQ / "CANDIDATA_6J.json").write_text(json.dumps(o, indent=1, default=float) + "\n", encoding="utf-8"); print(json.dumps(o, default=float))
from edgelab.sdk.stats import bh_fdr
A = pd.concat([pd.read_csv(T.AQ / f"TANDA{k}.csv").assign(t=k) for k in range(1, 8)], ignore_index=True); A["q"] = bh_fdr(A.p.tolist(), .1)[1]; print(len(A), A[(A.t == 7) & (A.nom == "BASE") & (A.era == "todo") & (A.v == "S")][["p", "q"]], A.nsmallest(8, "p")[["t", "nom", "can", "v", "p", "q"]])
