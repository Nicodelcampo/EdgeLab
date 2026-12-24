"""Mecanismo 2: funding como carry transversal + señal de 14 días, tramos cada 4 h. Vecinos, placebo de ruido, aporte sobre CRIPTO_COMBO."""
import json, itertools, sys, numpy as np, pandas as pd, motor as M
d = M.cargar(); G = d["G"]; r = d["r"].to_numpy(); f = (d["F"] / 6).to_numpy(); dias0 = pd.DatetimeIndex(sorted(set(G[d["desc"]].normalize()))); sal = {}
F = M.DIR.parent / "cripto_prop_hyro_20261215/SERIES_DESC_REP.csv.gz"; c = pd.read_csv(F, usecols=["bloque"]); cb = pd.read_csv(F, skiprows=set(c.index[c.bloque != "DESC"] + 1), parse_dates=["dt"]).set_index("dt"); cb.index = cb.index.tz_localize(None); assert (cb.bloque == "DESC").all()
E, IV = M.elegibles(d); dias = dias0[dias0 >= "2022-01-01"]
def activos(s): return dias[pd.Series(np.isfinite(s).sum(1) >= 10, index=G).groupby(G.normalize()).min().reindex(dias).astype(bool).to_numpy()]
def cartera(s, K, H, step=6, atraso=0, partes=False):
    tot = []
    for ph in range(step):
        W, reb = M.pesos(s, E, IV, K, H, step, ph, 0., False, False)
        if atraso: W = np.vstack([np.zeros((atraso, W.shape[1])), W[:-atraso]]); reb = np.r_[np.zeros(atraso, bool), reb[:-atraso]]
        tot.append(M.libro(W, reb, r, f, 1)[:3])
    return [sum(x[i] for x in tot) / step for i in range(3)]
def ser(x, ad, cost=10): return M.diario(G, x[0] + x[1] - x[2] * cost / 1e4, ad)
def aporte(p):
    j = p.index.intersection(cb.index); a = p[j]; b = cb.taker[j]; m = pd.DataFrame(dict(a=a, b=b)).groupby(j.to_period("M")).sum(); X = np.c_[np.ones(len(m)), m.b]; co, *_ = np.linalg.lstsq(X, m.a, rcond=None); e = m.a - X @ co
    ta = co[0] / np.sqrt(e.var(ddof=0) * len(m) / (len(m) - 2) * np.linalg.inv(X.T @ X)[0, 0]); an = lambda x: x / x.std()
    return dict(combo=round(M.sh(b), 2), corr_d=round(float(np.corrcoef(a, b)[0, 1]), 2), corr_m=round(float(m.corr().iloc[0, 1]), 2), t_alfa=round(float(ta), 2), mezcla25=round(M.sh(.75 * an(b) + .25 * an(a)), 2), mezcla50=round(M.sh(an(b) + an(a)), 2))
print("--- funding solo: ventana y origen (precio / funding)")
for v in (1, 3, 7, 14):
    x = -d["F"].rolling(6 * v, min_periods=6 * min(v, 3)).mean().shift(6); s = M.z(x, E); ad = activos(s)
    for K, H in ((4, 10), (6, 12)):
        q = cartera(s, K, H); p = ser(q, ad); o = M.resumen(p); o.update(precio=round(float(M.diario(G, q[0], ad).mean() * 36500), 1), fund=round(float(M.diario(G, q[1], ad).mean() * 36500), 1), costo=round(float(M.diario(G, q[2], ad).mean() * 36.5), 1), **aporte(p)); sal[f"FUND{v}d_K{K}"] = o; print(v, K, o)
print("--- vecinos"); SER = {}
for L in (56, 70, 84, 98, 112):
    R = M.rasgos(d, E, L)
    for w, (K, H) in itertools.product((0, .25, .5, 1.), ((5, 10), (6, 12), (7, 14))):
        s = M.triple(R) + w * R["FNEG"]; ad = activos(s); q = cartera(s, K, H); p = ser(q, ad); o = M.resumen(p); o.update(d=len(ad), rot=round(float(M.diario(G, q[2], ad).mean() * 30.4), 1), sh40=round(M.sh(ser(q, ad, 20)), 2), sh_b=round(M.sh(ser(q, ad, 0)), 2), **aporte(p))
        if (K, L) == (6, 84): o["atraso4h"] = round(M.sh(ser(cartera(s, K, H, atraso=1), ad)), 2)
        n = f"L{L}_w{w}_K{K}"; sal[n] = o; SER[n] = p; print(n, {k: v for k, v in o.items() if k not in ("anios",)})
print(sal["L84_w0.25_K6"], sal["L84_w0.25_K6"]["anios"])
print("--- componentes L84 K6 sin mezclar OFI"); R = M.rasgos(d, E, 84)
for n, s in {"CM4+XSM": .5 * R["CM4"] + .5 * R["XSM"], "CM4+XSM+.18F": .5 * R["CM4"] + .5 * R["XSM"] + .18 * R["FNEG"], "MOM+.25F": R["MOM"] + .25 * R["FNEG"], "MOM+.5F": R["MOM"] + .5 * R["FNEG"]}.items():
    ad = activos(s); p = ser(cartera(s, 6, 12), ad); o = M.resumen(p); o.update(**aporte(p)); sal[n] = o; SER[n] = p; print(n, o)
print("--- placebo: puntaje de ruido con la misma persistencia, mismas monedas, misma banda")
s0 = M.triple(R) + .25 * R["FNEG"]; ad = activos(s0); rg = np.random.default_rng(7); PL = []; ro = []
for i in range(60):
    e = np.cumsum(rg.standard_normal(E.shape), 0); x = e.copy(); x[84:] -= e[:-84]; q = cartera(np.where(np.isfinite(s0), x, np.nan), 6, 12, 2); PL.append(M.sh(ser(q, ad))); ro.append(M.diario(G, q[2], ad).mean() * 30.4)
print("placebo media", np.mean(PL), "p95", np.quantile(PL, .95), "max", max(PL), "rot", np.mean(ro)); sal["placebo"] = dict(media=float(np.mean(PL)), p95=float(np.quantile(PL, .95)), max=float(max(PL)), rot=float(np.mean(ro)))
json.dump(sal, open(M.DIR / "EXPLORAR2.json", "w"), indent=0); pd.DataFrame(SER).to_pickle(M.CA / "ser2.pkl")
