"""Verificacion YEN y ZB->CL con codigo propio. Uso: v2_fut.py <tmp>"""
import json, sys, numpy as np, pandas as pd
from edgelab import costos
from edgelab.holdout import a5_bloque
T = sys.argv[1]; O = {}; rg = np.random.default_rng(7); al = lambda h: (int(h[:2]) * 60 + int(h[3:]) - (1440 if h >= "18:00" else 0)) + 360
def cargar(s):
    z = np.load(f"{T}/{s}.npz"); M = {k: z[k] for k in z.files}; M["s"] = s; f = pd.to_datetime(M["ses"].astype(str)); M["f"] = f
    # contigua: no hay dia habil CME omitido (hueco <=4 dias corridos y sin saltear habil L-V salvo feriado)
    M["cont"] = np.r_[False, np.diff(f.values) / np.timedelta64(1, "D") <= 4]; M["limpia"] = M["cont"] & ~M["roll"] & ~np.r_[False, M["roll"][:-1]]
    h = M["h"][:, al("09:30"):al("15:55") + 1]; l = M["l"][:, al("09:30"):al("15:55") + 1]; ok = np.isfinite(h).any(1); R = np.full(len(f), np.nan); R[ok] = np.nanmax(h[ok], 1) - np.nanmin(l[ok], 1); R[R <= 0] = np.nan
    M["atr"] = pd.Series(R).rolling(20, min_periods=10).mean().shift(1).to_numpy(); return M
def px(M, h, tol=15):
    a = al(h); W = M["o"][:, a:a + tol + 1]; ok = np.isfinite(W); i = ok.argmax(1); return np.where(ok.any(1), W[np.arange(len(W)), i], np.nan), a + i
def operar(M, lado, a, b, stop=None, extra=0., inst=None, limpia=True):
    """lado por sesion (0 = nada). Devuelve bruto y costo en R, NaN si no se puede operar."""
    pe, ie = px(M, a); ps, is_ = px(M, b); u = M["atr"] * (stop or 1); n = len(pe); G = np.full(n, np.nan)
    for i in np.flatnonzero(lado != 0):
        if not (np.isfinite(pe[i]) and np.isfinite(ps[i]) and np.isfinite(u[i])) or (limpia and not M["limpia"][i]): continue
        x = ps[i]
        if stop:
            sp = pe[i] - lado[i] * u[i]; o, h, l = (M[k][i, ie[i]:is_[i]] for k in "ohl"); t = np.flatnonzero(l <= sp if lado[i] > 0 else h >= sp)
            if len(t): x = sp if t[0] == 0 else (min(sp, o[t[0]]) if lado[i] > 0 else max(sp, o[t[0]]))
        G[i] = lado[i] * (x - pe[i]) / u[i]
    return G, (costos.friccion_rt_puntos(inst or M["s"], "base") + extra) / u
sh = lambda m: round(float(m.mean() / m.std(ddof=1) * 12 ** .5), 2)
def res(M, G, c, k=1., ini=0):
    q = np.isfinite(G); r = np.where(q, G - k * c, 0.); me = M["ses"] // 100; m = pd.Series(r).groupby(me).sum(); m = m[m.index >= ini]; e = r[q]; an = pd.Series(r).groupby(M["ses"] // 10000).sum(); y = m[m.index >= 202201]; m3 = np.sort(m)[:-3]
    return dict(ops=int(q.sum()), ops_mes=round(q.sum() / len(m), 2), bruto=round(G[q].mean(), 3), costo=round(c[q].mean(), 3), neto=round(e.mean(), 3), mediana=round(float(np.median(e)), 3), t_op=round(e.mean() / e.std(ddof=1) * len(e) ** .5, 2), sh=sh(m), sh22=sh(y), neto22=round(float(e[M["ses"][q] >= 20220101].mean()), 3), sin3=round(m3.mean() / m3.std(ddof=1) * 12 ** .5, 2), anios=f"{(an > 0).sum()}/{(an != 0).sum()}"), m
def show(n, x): O[n] = x[0]; print(n, x[0], flush=True); return x[1]
def ibs10():
    """IBS10 ES: compra 18:30-15:55 si IBS de la sesion previa < 0,10."""
    M = cargar("ES"); a, b = al("09:30"), al("15:55"); H = np.nanmax(np.where(np.isfinite(M["h"][:, a:b]), M["h"][:, a:b], -1e9), 1); L = np.nanmin(np.where(np.isfinite(M["l"][:, a:b]), M["l"][:, a:b], 1e9), 1); c = px(M, "15:55", 5)[0]; x = (c - L) / (H - L); s = np.r_[0, (x[:-1] < .1) * 1.]; s[~M["cont"]] = 0
    G, k = operar(M, s, "18:30", "15:55", inst="MES"); r, m = res(M, G, k); O["IBS10_ES"] = r; print("IBS10_ES", r); return m, dict(zip(M["ses"], s))
IB, ibd = ibs10(); corr = lambda m: round(float(pd.concat([m, IB], axis=1).fillna(0).corr().iloc[0, 1]), 2)
# ---------- YEN
d = pd.read_parquet("E:/EdgeLab-rev1206/data/fabrica_primas_prop/SPY.parquet", columns=["fecha", "c"]); cal = d.fecha.to_numpy(int); d = d[[x >= 20080101 and a5_bloque(int(x)) == "DESC" for x in d.fecha]]; ps = np.searchsorted(cal, d.fecha.to_numpy(int)); r = np.log(d.c.to_numpy(float)); r = np.r_[np.nan, np.diff(r)]; r[np.r_[True, np.diff(ps) != 1]] = np.nan; q = np.isfinite(r); F = d.fecha.to_numpy(int)[q]; r = r[q]
def zspy(n=60): return r / pd.Series(r).rolling(n, min_periods=min(30, n)).std().shift(1).to_numpy()
def asesion(M, f, z, tope=4):
    i = np.searchsorted(f, M["ses"], "left") - 1; ok = i >= 0; df = (M["f"] - pd.to_datetime(f[np.maximum(i, 0)].astype(str))).days; return np.where(ok & (df <= tope), z[np.maximum(i, 0)], 0.)
J = cargar("6J"); tk = costos.tick_size("6J"); print("costo 6J USD", costos.friccion_rt_usd("6J"), "tick", tk); z = np.nan_to_num(asesion(J, F, zspy())); s = np.where(np.abs(z) >= 2, np.sign(z), 0)
G, c = operar(J, s, "18:30", "15:55", 1.5, .5 * tk); m = show("YEN", res(J, G, c, ini=200801)); print("corr IBS10", corr(m)); O["YEN"]["corr_ibs"] = corr(m)
show("YEN_costo_x2", res(J, G, c, 2)); show("YEN_sin_filtro_empalme", res(J, *operar(J, s, "18:30", "15:55", 1.5, .5 * tk, limpia=False))); show("YEN_sin_stop", res(J, *operar(J, s, "18:30", "15:55", None, .5 * tk)))
for n, k in dict(sube=s > 0, baja=s < 0, sin_2008_2020=~np.isin(J["ses"] // 100, (200809, 200810, 200811, 202002, 202003, 202004)), desde_2015=J["ses"] >= 20150101, antes_2015=J["ses"] < 20150101).items(): show("YEN_" + n, res(J, np.where(k, G, np.nan), c))
for a, b in (("18:30", "03:00"), ("03:00", "09:30"), ("09:30", "15:55"), ("18:45", "15:55"), ("20:00", "15:55"), ("18:30", "12:00")): show(f"YEN_{a}_{b}", res(J, *operar(J, s, a, b, 1.5, .5 * tk if a[0] == "1" else 0.)))
for u in (1., 1.5, 1.75, 2.25, 2.5): show(f"YEN_u{u}", res(J, *operar(J, np.where(np.abs(z) >= u, np.sign(z), 0), "18:30", "15:55", 1.5, .5 * tk)))
b1 = np.where((np.abs(z) >= 1) & (np.abs(z) < 2), np.sign(z), 0); show("YEN_entre_1_y_2", res(J, *operar(J, b1, "18:30", "15:55", 1.5, .5 * tk)))
# choque medido con ES propio (09:30->15:55 mas noche: 15:55 a 15:55) en lugar de SPY
E = cargar("ES"); ce = np.log(px(E, "15:55", 5)[0]); re = np.r_[np.nan, np.diff(ce)]; re[~E["limpia"]] = np.nan; q = np.isfinite(re); ze = re[q] / pd.Series(re[q]).rolling(60, min_periods=30).std().shift(1).to_numpy(); x = np.nan_to_num(asesion(J, E["ses"][q], ze)); show("YEN_choque_ES", res(J, *operar(J, np.where(np.abs(x) >= 2, np.sign(x), 0), "18:30", "15:55", 1.5, .5 * tk)))
# siempre comprado / vendido y placebo de signo: mismas fechas, signo al azar; y mismo signo en fechas al azar
show("YEN_siempre_largo", res(J, *operar(J, np.ones(len(s)), "18:30", "15:55", 1.5, .5 * tk)))
Gp, cp = operar(J, np.ones(len(s)), "18:30", "15:55", 1.5, .5 * tk); Gn, _ = operar(J, -np.ones(len(s)), "18:30", "15:55", 1.5, .5 * tk); obs = np.nanmean(G); P1, P2 = [], []; val = np.flatnonzero(np.isfinite(G)); hay = np.flatnonzero(np.isfinite(Gp) & (J["ses"] >= 20080101)); ns = len(val); npos = int((s[val] > 0).sum())
hv = pd.Series(J["atr"] / px(J, "18:30")[0]).to_numpy(); 
for _ in range(20000):
    sg = rg.random(ns) < .5; P1.append(np.where(sg, Gp[val], Gn[val]).mean()); k = rg.choice(hay, ns, False); P2.append((Gp[k[:npos]].sum() + Gn[k[npos:]].sum()) / ns)
O["YEN_placebos"] = dict(p_signo_azar=float(np.mean(np.array(P1) >= obs)), p_fechas_azar=float(np.mean(np.array(P2) >= obs))); print(O["YEN_placebos"], "en dias IBS10 activos", res(J, np.where([ibd.get(k, 0) > 0 for k in J["ses"]], G, np.nan), c)[0]["ops"])
# ---------- ZB -> CL
def senal(src, n=60, h="15:45", mult=1.):
    B = cargar(src); p = np.log(px(B, h, 4)[0]); x = np.r_[np.nan, np.diff(p)]; x[~B["limpia"]] = np.nan; q = np.isfinite(x); v = x[q]; z = np.full(len(x), np.nan); z[q] = v / np.sqrt(pd.Series(v ** 2).rolling(n, min_periods=30).mean().shift(1).to_numpy()); return B, z
C = cargar("CL")
def cl(src="ZB", u=.75, a="09:30", b="12:00", stop=None, inst=None, h="15:45", n=60, sg=-1):
    B, z = senal(src, n, h); i = np.searchsorted(B["ses"], C["ses"]) ; zc = np.zeros(len(C["ses"]))
    pv = np.r_[0, C["ses"][:-1]]; j = np.searchsorted(B["ses"], pv); j2 = np.minimum(j, len(z) - 1); ok = (B["ses"][j2] == pv) & C["cont"]; zc = np.where(ok, np.nan_to_num(z[j2]), 0); s = np.where(np.abs(zc) > u, sg * np.sign(zc), 0); return s, zc, operar(C, s, a, b, stop, inst=inst)
s, zc, (G, c) = cl(); m = show("CL", res(C, G, c, ini=201101)); O["CL"]["corr_ibs"] = corr(m)
for n, k in {"MCL": dict(inst="MCL"), "u0.5": dict(u=.5), "u0.6": dict(u=.6), "u0.7": dict(u=.7), "u0.8": dict(u=.8), "u1.0": dict(u=1.), "u1.25": dict(u=1.25), "u1.5": dict(u=1.5), "ZN": dict(src="ZN"), "ES": dict(src="ES"), "h15:00": dict(h="15:00"), "h15:55": dict(h="15:55"), "n120": dict(n=120), "n40": dict(n=40), "0900": dict(a="09:00"), "1000": dict(a="10:00"), "1100": dict(b="11:00"), "1425": dict(b="14:25"), "1555": dict(b="15:55"), "noche": dict(a="18:30", b="09:00"), "stop1": dict(stop=1.)}.items(): show("CL_" + n, res(C, *cl(**k)[2]))
for n, k in dict(compra=s > 0, vende=s < 0, sin_2020=~np.isin(C["ses"] // 100, (202003, 202004)), hasta_2018=C["ses"] < 20190101, de_2019=C["ses"] >= 20190101).items(): show("CL_" + n, res(C, np.where(k, G, np.nan), c))
Gp, _ = operar(C, np.ones(len(s)), "09:30", "12:00"); val = np.flatnonzero(np.isfinite(G)); obs = np.nanmean(G); P1 = [np.where(rg.random(len(val)) < .5, 1, -1) @ Gp[val] / len(val) for _ in range(20000)]; O["CL_placebo"] = dict(p_signo_azar=float(np.mean(np.array(P1) >= obs)), siempre_largo_bruto=float(np.nanmean(Gp))); print(O["CL_placebo"])
json.dump(O, open("docs/research/opus_verificacion_1_20261222/v2_fut.json", "w"), indent=0, default=float)
