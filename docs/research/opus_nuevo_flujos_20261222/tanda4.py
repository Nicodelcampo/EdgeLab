"""Tanda 4: (a) candidato con velas de 1 min y su stop, (b) nulo de seleccion: lado al azar por dia sobre toda la busqueda, (c) relacion con IBS10, (d) BH global."""
import json, gc, numpy as np, pandas as pd
from base import *; from base import _loc
from edgelab.sdk.senales import cargar
SH = lambda p, h: np.array([_loc(int(f), "Asia/Shanghai", h) for f in p.ses]); out = {}
p = panel("GC"); q = panel("SI"); E = SH(p, "15:00") + 5; sig = (p.px(SH(p, "15:00")) - p.px("19:00")) / p.u; sg = lambda x, k: np.where(np.abs(x) > k, np.sign(x), 0)
# (c) IBS10 por sesion: compra 18:30, vende 16:30 si el IBS 09:30-15:55 de la sesion previa contigua < 0,10
D = []
for s in ("ES", "NQ", "YM", "RTY"):
    m = panel(s); a, b = (570 + 360) // 5, (955 + 360) // 5; h, l = np.nanmax(np.nan_to_num(m.h[:, a:b], nan=-1e9), 1), np.nanmin(np.nan_to_num(m.l[:, a:b], nan=1e9), 1); D.append(ops(m, (m.previo((m.px("15:55") - l) / (h - l)) < .10).astype(int), "18:30", "16:30"))
D = pd.concat(D); ib = (D.bruto - D.costo).groupby(D.fecha).mean(); ibm = ib.groupby(ib.index // 100).sum()
for k in (.25, .3, .35):
    o = ops(p, sg(sig, k), E, "16:30", stop=.75); x = (o.bruto - o.costo).to_numpy(); xm = pd.Series(x, o.fecha // 100).groupby(level=0).sum(); ms = np.unique(p.ses // 100); a, b = xm.reindex(ms, fill_value=0), ibm.reindex(ms, fill_value=0); S = lambda z: z.mean() / z.std() * 12 ** .5
    out[f"GC_k{k}"] = dict(**mide(o), corr_ibs=round(a.corr(b), 3), dias_comunes=len(set(o.fecha) & set(ib.index)), sh_ibs=round(S(b), 2), sh_mezcla=round(S(a / a.std() + b / b.std()), 2), stops=round(o.stop.mean(), 3), peor=round(x.min(), 2), mdd=round(float((np.maximum.accumulate(np.r_[0, x.cumsum()]) - np.r_[0, x.cumsum()]).max()), 2), por_anio=pd.Series(x, o.fecha // 10000).groupby(level=0).sum().round(2).to_dict())
    print(k, out[f"GC_k{k}"])
# (b) nulo de seleccion
rng = np.random.default_rng(11); todos = np.unique(np.concatenate([panel(s).ses for s in ("GC", "SI", "HG", "CL")])); ms = todos // 100; um, im = np.unique(ms, return_inverse=True); G = np.zeros((len(todos), len(um)), np.float32); G[np.arange(len(todos)), im] = 1
L, C = [], []
def celda(m, s, e, sal, st=None):
    a, b = np.zeros(len(todos), np.float32), np.zeros(len(todos), np.float32)
    for g, v in ((1, a), (-1, b)): o = ops(m, g * s, e, sal, stop=st); v[np.searchsorted(todos, o.fecha)] = (o.bruto - o.costo).to_numpy()
    L.append(a); C.append(b)
for s in ("GC", "SI", "HG", "CL"):
    m = panel(s)
    for k in (0., .15, .25, .35):
        for cor in ("13:00", "14:00", "15:00", "16:00", "17:00"):
            t = SH(m, cor); z = sg((m.px(t) - m.px("19:00")) / m.u, k)
            for sal in ("08:20", "09:25", "11:00", "13:25", "16:30"): celda(m, z, t + 5, sal)
for k in (.2, .25, .3, .35, .4, .45):
    for st in (.5, .75, 1.):
        for sal in ("13:25", "16:30"): celda(p, sg(sig, k), E, sal, st)
L, C = np.array(L), np.array(C); sh = lambda Z: (lambda M: M.mean(1) / M.std(1, ddof=1) * 12 ** .5)(Z @ G); obs = sh(L); nul = []
for _ in range(300): f = rng.random(len(todos)) < .5; nul.append(sh(np.where(f, L, C)).max())
nul = np.array(nul); i30 = len(L) - 36 + 2 * 6 + 3
out["nulo_seleccion"] = dict(celdas=len(L), max_obs=round(float(obs.max()), 3), obs_k30=round(float(obs[i30]), 3), q50=round(float(np.median(nul)), 3), q95=round(float(np.quantile(nul, .95)), 3), p_max=round(float((1 + (nul >= obs.max()).sum()) / 301), 4), p_k30=round(float((1 + (nul >= obs[i30]).sum()) / 301), 4)); print(out["nulo_seleccion"])
# (d) BH sobre todo lo mirado con p (tanda 1 cuenta ambos lados)
ps = {}
for n in (1, 2, 3):
    for k, v in json.load(open(A / f"TANDA{n}.json"))["medidas"].items():
        if "p" in v: ps[f"{n}|{k}"] = v["p"]
        if "p_otro" in v: ps[f"{n}|{k}|otro"] = v["p_otro"]
qv = dict(zip(ps, bh_fdr(list(ps.values()))[1])); out["bh"] = dict(m=len(ps), min_q=round(min(qv.values()), 3), **{f"k{k}": round(qv[f"3|2stop|GC|k{k}|s0.75|16:30"], 3) for k in (.25, .3, .35)}); print(out["bh"])
json.dump(out, open(A / "TANDA4.json", "w"), indent=1, default=float)
# (a) 1 minuto
del L, C, G; gc.collect(); M = cargar("GC", ("DESC",)); assert (M.ses == p.ses).all(); s = sg(sig, .3); R = []
for i in np.flatnonzero(s != 0):
    if not p.limpia[i] or not p.u[i] > 0: continue
    a, b = M.col(int(E[i])), M.col(990); oo = M.O[i, a:b + 6]; w = np.flatnonzero(np.isfinite(oo[:5])); z = np.flatnonzero(np.isfinite(oo[b - a:]))
    if not len(w) or not len(z): continue
    e = oo[w[0]]; r = .75 * p.u[i]; g = s[i]; y = oo[b - a + z[0]]; ad = M.L[i, a:b] if g > 0 else -M.H[i, a:b]; niv = g * e - r; t = np.flatnonzero(ad <= niv); y = g * y if not len(t) else min(niv, g * M.O[i, a + t[0]]); R.append((M.ses[i], (y - g * e) / r, p.costo / r, (p.costo + .2) / r))
d = pd.DataFrame(R, columns=["fecha", "bruto", "costo", "adv"]); d["sym"] = "GC"; out["m1_k0.3"] = mide(d); print("M1", out["m1_k0.3"]); json.dump(out, open(A / "TANDA4.json", "w"), indent=1, default=float)
