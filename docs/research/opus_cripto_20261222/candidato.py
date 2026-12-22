"""Candidato FC84 (elegido tras ver los vecinos): triple L=84 + 0,5·z(-funding del día anterior), K6/H12, 24 h en 6 tramos de 4 h.
Contraste en universo amplio 2021+, ejecución con velas 1H, aporte sobre CRIPTO_COMBO, IBS10, BH y cuenta HyroTrader con freno diario."""
import json, numpy as np, pandas as pd, motor as M, sys
from math import erf, sqrt
sys.path.insert(0, str(M.DIR.parents[2])); from edgelab.propfirm import cuenta
d = M.cargar(); G = d["G"]; r = d["r"].to_numpy(); f = (d["F"] / 6).to_numpy(); dias0 = pd.DatetimeIndex(sorted(set(G[d["desc"]].normalize()))); sal = {}
F = M.DIR.parent / "cripto_prop_hyro_20261215/SERIES_DESC_REP.csv.gz"; c = pd.read_csv(F, usecols=["bloque"]); cb = pd.read_csv(F, skiprows=set(c.index[c.bloque != "DESC"] + 1), parse_dates=["dt"]).set_index("dt"); cb.index = cb.index.tz_localize(None)
def hacer(bybit, w, K, H, L=84, uni=None):
    E, IV = uni or M.elegibles(d, bybit); R = M.rasgos(d, E, L); s = M.triple(R) + w * R["FNEG"]; di = dias0[dias0 >= ("2022-01-01" if bybit else "2021-01-01")]
    ad = di[pd.Series(np.isfinite(s).sum(1) >= 10, index=G).groupby(G.normalize()).min().reindex(di).astype(bool).to_numpy()]; X = [0, 0, 0]; WA = 0; ph_ = []
    for ph in range(6):
        W, reb = M.pesos(s, E, IV, K, H, 6, ph, 0., False, False); q = M.libro(W, reb, r, f, 1); WA = WA + W / 6; X = [X[i] + q[i] / 6 for i in range(3)]; ph_.append(M.sh(M.diario(G, q[0] + q[1] - q[2] * .001, ad)))
    return X, ad, WA, ph_, E
def D(X, ad, c=10): return M.diario(G, X[0] + X[1] - X[2] * c / 1e4, ad)
print("== universo amplio 2021+ (PIT) y sólo 2021"); extra = []
for w, K, H in ((0, 6, 12), (.25, 6, 12), (.5, 6, 12), (1., 6, 12), (.5, 5, 10), (.5, 7, 14)):
    X, ad, *_ = hacer(False, w, K, H); p = D(X, ad); o = M.resumen(p); o["sh_b"] = round(M.sh(D(X, ad, 0)), 2); extra.append(o); sal[f"PIT_w{w}_K{K}"] = o; print(w, K, o)
X, ad, WA, ph, E = hacer(True, .5, 6, 12); p = D(X, ad); print("== FC84 Bybit", M.resumen(p), "fases", np.round(ph, 2)); sal["FC84"] = M.resumen(p); sal["fases"] = ph
sal["descomp_anual_pct"] = {k: float(M.diario(G, X[i], ad).mean() * m) for i, (k, m) in enumerate((("precio", 36500), ("funding", 36500), ("costo20", -36.5)))}; print(sal["descomp_anual_pct"], {c: round(M.sh(D(X, ad, c)), 2) for c in (0, 5, 10, 15, 20, 30)})
gr = np.abs(WA).sum(1); neta = np.abs(X[2]).sum(); print("bruto medio", gr[gr > 0].mean(), "peso máx", np.abs(WA).max(), "rot/mes", M.diario(G, X[2], ad).mean() * 30.4)
# beta a BTC y placebo de la pieza funding: mezclar la señal de funding entre monedas
b = M.diario(G, r[:, list(d["cols"]).index("BTCUSDT")], ad).fillna(0); print("beta BTC", np.polyfit(b, p, 1)[0], "corr", np.corrcoef(b, p)[0, 1])
R = M.rasgos(d, E, 84); T = M.triple(R); fn = np.where(E, R["FNEG"], np.nan); E2, IV = M.elegibles(d); rg = np.random.default_rng(3); PL = []
for i in range(60):
    x = np.zeros_like(T); u = rg.random(E.shape[1]); m = fn[:, np.argsort(u)]                                   # funding de otra moneda; si no existe, 0
    s = T + .5 * np.nan_to_num(m); tot = 0
    for h in (0, 2, 4):
        W, reb = M.pesos(s, E, IV, 6, 12, 6, h, 0., False, False); q = M.libro(W, reb, r, f, 1); tot = tot + (q[0] + q[1] - q[2] * .001) / 3
    PL.append(M.sh(M.diario(G, tot, ad)))
print("placebo funding barajado entre monedas: media", np.mean(PL), "p95", np.quantile(PL, .95), "máx", max(PL)); sal["placebo_funding"] = [float(np.mean(PL)), float(np.quantile(PL, .95)), float(max(PL))]
# diferencia pareada contra COMBO
j = ad.intersection(cb.index); a = p[j]; co = cb.taker[j]; rg = np.random.default_rng(5); n = len(j); dif = []; mej = []
for i in range(4000):
    ix = (rg.integers(0, n, n // 20 + 1)[:, None] + np.arange(20)).ravel()[:n] % n; A, B = a.values[ix], co.values[ix]; dif.append(M.sh(A) - M.sh(B)); mej.append(M.sh(A / a.std() + B / co.std()) - M.sh(B))
sal["contra_combo"] = dict(sh=M.sh(a), combo=M.sh(co), mezcla=M.sh(a / a.std() + co / co.std()), p_no_supera=float(np.mean(np.array(dif) <= 0)), p_mezcla_no_mejora=float(np.mean(np.array(mej) <= 0))); print(sal["contra_combo"])
# IBS10
ib = [];
for m in ("NQ", "ES", "YM", "RTY"):
    o = pd.read_csv(M.DIR.parent / f"ath_plantillas_20261209/OPS_IBS10-{m}_DESC.csv.gz", parse_dates=["salida"]); ib.append(o.groupby(o.salida.dt.to_period("M")).R.sum())
mm = pd.concat([p.groupby(p.index.to_period("M")).sum().rename("x"), pd.concat(ib, axis=1).fillna(0).sum(axis=1).rename("i")], axis=1).dropna(subset=["x"]).fillna(0); sal["corr_ibs10"] = float(mm.corr().iloc[0, 1]); print("corr IBS10 mensual", sal["corr_ibs10"], len(mm))
# 1H
z = np.load(M.CA / "p1h.npz"); H = pd.DatetimeIndex(z["t"]); g = pd.date_range(H[0], H[-1], freq="1h"); C1 = pd.DataFrame(z["c"], index=H).reindex(g); r1 = C1.pct_change(fill_method=None).clip(-.95, 1.5).to_numpy(); pc = C1.shift(1).to_numpy(); hi = pd.DataFrame(z["h"], index=H).reindex(g).to_numpy() / pc - 1; lo = pd.DataFrame(z["l"], index=H).reindex(g).to_numpy() / pc - 1
def horario(atr):
    t4 = (g - pd.Timedelta(hours=atr)).floor("4h") - pd.Timedelta(hours=4); ix = G.get_indexer(t4); w = np.where(ix[:, None] >= 0, WA[ix], 0.); falta = float((np.abs(w) * ~np.isfinite(r1)).sum() / np.abs(w).sum())
    x = np.nansum(w * r1, 1); fx = f[G.get_indexer(g.floor("4h"))] / 4; fu = -np.nansum(w * fx, 1); ex = np.nansum(np.where(w > 0, w * lo, w * hi), 1); dw = np.abs(np.diff(w, axis=0, prepend=np.zeros((1, w.shape[1])))).sum(1); return x + fu - dw * .001, ex + fu - dw * .001, np.abs(w).sum(1), falta
for atr in (0, 1, 2, 4):
    e, ex, gg, fa = horario(atr); q = M.diario(g, e, ad); print("1H atraso", atr, "h: Sharpe", round(M.sh(q), 2), "peso sin vela 1H", round(fa, 3)); sal[f"sh_1h_atraso{atr}"] = M.sh(q)
# Hyro
e, ex, gg, _ = horario(1); dg = g.normalize(); q0 = M.diario(g, e, ad); sd = q0.std() * sqrt(365); P = cuenta.planes(); HY = {}
def frenar(k, tope):
    """tope (fracción de la cuenta): si el día cae hasta ahí al cierre de una hora, cierra todo hasta 00 UTC (paga salida y reentrada)."""
    pn = pd.Series(e, index=g).groupby(dg); ac = pn.cumsum().to_numpy(); prev = ac - e; ext = pd.Series(prev + ex, index=g); res, mn, nf = [], [], 0; A = ac.reshape(-1, 24); X_ = ext.to_numpy().reshape(-1, 24); GG = gg.reshape(-1, 24); dd = pd.DatetimeIndex(dg.to_numpy().reshape(-1, 24)[:, 0]); C_ = np.where(A * k <= -tope)
    fin = A[:, -1].copy(); mi = np.minimum(A.min(1), 0); mx = np.minimum(X_.min(1), mi)
    for t in np.unique(C_[0]):
        h = C_[1][C_[0] == t][0]
        if h < 23: cst = GG[t, h] * .002; fin[t] = A[t, h] - cst; mi[t] = A[t, :h + 1].min() - cst; mx[t] = min(X_[t, :h + 1].min(), mi[t]); nf += 1
    return pd.Series(fin, index=dd).reindex(ad).to_numpy(), pd.Series(mi, index=dd).reindex(ad).to_numpy(), pd.Series(mx, index=dd).reindex(ad).to_numpy(), nf / len(dd)
for plan in ("HYRO_UN_PASO", "HYRO_DOS_PASOS"):
    for v in (.10, .15, .20, .25):
        k = v / sd
        for tope in (9., .02, .03):
            fi, mi, mx, nf = frenar(k, tope); mu = fi.mean(); o = {}
            for t, ff in (("mitad", .5), ("cero", 0.), ("medida", 1.)):
                for mt, mn in (("1h", mi), ("ext", mx)):
                    if t == "medida" and mt == "ext": continue
                    o[f"{t}_{mt}"] = cuenta.resumir(cuenta.correr((fi - (1 - ff) * mu) * k, np.minimum(mn - (1 - ff) * mu, 0) * k, P[plan], caminos=4000, dias=730, costo_plano=.002 * k), 365)
            n = f"{plan}|v{int(v*100)}|freno{'no' if tope > 1 else tope}"; HY[n] = dict(o, frenos=nf, sh=M.sh(fi)); print(n, "Sh", round(M.sh(fi), 2), "frenos", round(nf, 3), {a: (b["p_retiro12"], b["neto12"], b["evals24"]) for a, b in o.items()})
sal["hyro"] = HY
# misma cuenta, CRIPTO_COMBO y mezcla, con el mínimo de 4 h disponible (mismo k por vol)
m4 = M.diario(g, e, ad); mi4 = pd.Series(frenar(1, 9.)[1], index=ad); A = {"COMBO": (co, cb.min_4h[j]), "FC84": (m4[j], mi4[j]), "MEZCLA50": (.5 * co + .5 * m4[j], .5 * cb.min_4h[j] + .5 * mi4[j])}
for n, (x, m) in A.items():
    for v in (.15, .20):
        k = v / (x.std() * sqrt(365)); o = {t: cuenta.resumir(cuenta.correr((x - (1 - ff) * x.mean()) * k, np.minimum(m - (1 - ff) * x.mean(), 0) * k, P["HYRO_UN_PASO"], caminos=4000, dias=730, costo_plano=.002 * k), 365) for t, ff in (("mitad", .5), ("cero", 0.))}; sal[f"cuenta_{n}_{v}"] = o; print(n, v, "Sh", round(M.sh(x), 2), {a: (b["p_retiro12"], b["neto12"]) for a, b in o.items()})
# BH sobre todo lo mirado (normal de una cola del t mensual)
t = [x["t_m"] for x in json.load(open(M.DIR / "AUDITORIA.json")).values()] + [x["t_m"] for x in json.load(open(M.DIR / "EXPLORAR1.json"))] + [x["t_m"] for k, x in json.load(open(M.DIR / "EXPLORAR2.json")).items() if "t_m" in x] + [x["t_m"] for x in extra]
from statistics import NormalDist
pv = np.array([1 - NormalDist().cdf(x) for x in t]); o = np.sort(pv); N = len(o); qv = np.minimum.accumulate((o * N / np.arange(1, N + 1))[::-1])[::-1]; tt = sal["FC84"]["t_m"]; p0 = 1 - NormalDist().cdf(tt)
sal["bh"] = dict(n=N, p=p0, q=float(qv[np.searchsorted(o, p0)]), t=tt); print(sal["bh"]); json.dump(sal, open(M.DIR / "CANDIDATO.json", "w"), indent=0, default=float); p.to_csv(M.DIR / "SERIE_FC84_DESC.csv", header=["neto_20pb_1x"])
