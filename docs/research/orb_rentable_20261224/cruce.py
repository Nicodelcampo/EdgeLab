"""Cruce de años, máximo corregido por selección y placebo que reordena la gestión entre operaciones."""
import sys
import numpy as np, pandas as pd
sys.dont_write_bytecode = True
from motor import *
F = pd.read_csv("variantes.csv"); S = pd.read_csv("mensual.csv", index_col=0); T = pd.read_pickle("ops.pkl")
meses = S.index.to_numpy(); par = (meses//100) % 2 == 0; b = S["base"]; rng = np.random.default_rng(1)
sh = lambda v: v.mean()/v.std()*12**.5
V = F[F.v != "base"]
print("CRUCE: elegida por Sharpe mensual en una mitad; delta de Sharpe contra la base en la otra")
for fam, g in list(V.groupby("fam")) + [("TODAS", V)]:
    for nom, sel, val in (("par->impar", par, ~par), ("impar->par", ~par, par)):
        k = max(g.v, key=lambda v: sh(S[v][sel])); x = S[k][val]; d = x*b[val].std()/x.std() - b[val]
        print(f"{fam:12s} {nom} {k:28s} dentro {sh(S[k][sel])-sh(b[sel]):+.2f} fuera {sh(x)-sh(b[val]):+.2f} dif_igual {d.mean():+.3f} t {d.mean()/d.std()*len(d)**.5:+.2f}")
# máximo t entre todas las variantes, a riesgo igual, con signos por mes al azar
M = np.array([(S[v]*b.std()/S[v].std() - b).to_numpy() for v in V.v]); M = M[np.abs(M).sum(1) > 1e-9]
t = lambda M: M.mean(-1)/M.std(-1, ddof=1)*M.shape[-1]**.5
mx = np.array([t(M*rng.choice([-1, 1], 60)).max() for _ in range(5000)]); obs = t(M)
print(f"max t observado {obs.max():.2f}; p corregido por selección {(mx >= obs.max()).mean():.3f}; percentil 95 del máximo {np.quantile(mx,.95):.2f}")
# placebo: la misma acción de gestión, a los mismos tiempos desde la entrada, sobre otras operaciones
D = cargar(); base = []
for d in D:
    libre = -1
    for m, s, n, p in senales(d):
        if m < libre: continue
        g, fin, _ = salir(d, m, s, p, .4*d["atr"]); libre = fin; base.append((d, m, s, p, g, fin-m, .4*d["atr"]))
fe = np.array([q[0]["fe"] for q in base]); ym = fe//100
def mes(x): return pd.Series(x).groupby(ym).sum().reindex(meses, fill_value=0).to_numpy()
g0 = np.array([q[4]/q[6] for q in base]); c = np.array([C1/q[6] for q in base]); S0 = sh(b)
def aplica(i, tau, f):
    d, m, s, p, g, dur, st = base[i]
    if tau >= dur: return g/st
    r = m+tau
    while r < m+dur-1 and d["x"][r][0] != d["x"][r][0]: r += 1
    o = d["x"][r][0]
    return (f*s*(o-p) + (1-f)*g)/st
print("\nPLACEBO de salidas (delta de Sharpe mensual contra la base)")
for nom, acc, f in (("objetivo_4R", "objetivo_4R", 1), ("objetivo_2R", "objetivo_2R", 1), ("parcial50_2R", "objetivo_2R", .5), ("parcial50_1.5R", "objetivo_1.5R", .5),
                    ("parcial50_0.5R", None, .5), ("trail_0.8atr+vwap", "trail_0.8atr+vwap", 1), ("sale_120m_si<=0R", "sale_120m_si<=0R", 1)):
    if acc is None:
        dur = []
        for d, m, s, p, g, du, st in base:
            _, fin, _ = salir(d, m, s, p, st, tgt=.5); dur.append(fin-m)
    else:
        dur = [salir(d, m, s, p, st, **({"tgt": float(acc.split("_")[1][:-1])} if acc.startswith("obj") else {"trail": .8*d["atr"]} if acc.startswith("trail") else {"ts": (120, 0)}))[1]-m for d, m, s, p, g, du, st in base]
    taus = [x for x, q in zip(dur, base) if x < q[5]]
    real = sh(pd.Series(mes(T[nom].bruto.to_numpy()-T[nom].costo.to_numpy()) if len(T[nom]) == len(base) else S[nom].to_numpy())) - S0
    sim = []
    for _ in range(500):
        g = g0.copy()
        for i, tau in zip(rng.choice(len(base), len(taus), replace=False), rng.permutation(taus)): g[i] = aplica(i, int(tau), f)
        sim.append(sh(pd.Series(mes(g-c))) - S0)
    sim = np.array(sim)
    print(f"{nom:20s} actúa en {len(taus):3d}  real {real:+.3f}  placebo medio {sim.mean():+.3f} p95 {np.quantile(sim,.95):+.3f}  p {(sim >= real).mean():.3f}")
print("\nPLACEBO de tamaño: los mismos pesos repartidos al azar entre operaciones")
for nom in ("peso_(rango15)^-0.5", "peso_(atr/med)^-0.5", "peso_(atr/med)^0.5"):
    o = T[nom]; w = o.w.to_numpy(); real = sh(S[nom]) - S0
    sim = np.array([sh(pd.Series(mes(rng.permutation(w)*(g0-c)))) - S0 for _ in range(2000)])
    print(f"{nom:20s} real {real:+.3f} placebo medio {sim.mean():+.3f} p95 {np.quantile(sim,.95):+.3f} p {(sim >= real).mean():.3f}")
o = T["base"]; print("\nbase: stops", sum(1 for q in base if q[4] <= -.999*q[6]), "de", len(base), "; reentradas", {k: len(T[k])-len(T["base" if "stop0.2" not in k else "stop_0.2"]) for k in T if k.startswith("re_")})
