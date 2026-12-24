"""Verificacion RETROCESO_EN_TENDENCIA con codigo propio (bucles simples), ETF DESC."""
import json, numpy as np, pandas as pd
from edgelab.holdout import a5_bloque
B = "E:/EdgeLab-rev1206/data/"; U = ["GLD", "TLT", "IEF", "LQD", "DBC"]; X = {}
for s in U + ["SHY", "SPY"]:
    d = pd.read_parquet(B + f"fabrica_primas_prop/{s}.parquet", columns=["fecha", "c"]); d = d[[a5_bloque(int(x)) == "DESC" for x in d.fecha]]; X[s] = pd.Series(d.c.to_numpy(float), pd.to_datetime(d.fecha.astype(str).to_numpy()))
C = pd.DataFrame(X).sort_index(); C = C[C.SHY.notna()]; t = C.index; n = len(t)
v = pd.read_parquet(B + "m1nt8/cboe_volatility_daily.parquet", columns=["risk_free_dtb3_prev"]).iloc[:, 0]; v.index = pd.to_datetime(v.index).tz_localize(None).normalize(); v = v[[a5_bloque(int(i.strftime("%Y%m%d"))) == "DESC" for i in v.index]]; rf = (v.reindex(t).ffill().fillna(0) / 25200).to_numpy()
sig = np.r_[False, np.diff(t.values) / np.timedelta64(1, "D") <= 5]
def activo(s, L=183, k=5, z=1., h=10, signo=-1, solo_tend=False, tend=1, estricto=False):
    p = C[s].to_numpy(); q = C.SHY.to_numpy(); r = np.full(n, np.nan); r[1:] = p[1:] / p[:-1] - 1; r[~sig] = np.nan; r = r - rf
    ok = np.flatnonzero(np.isfinite(r)); sd = np.full(n, np.nan)
    for i in range(n):
        w = r[max(0, i - 19):i + 1]; w = w[np.isfinite(w)]
        if len(w) >= 10: sd[i] = max(w.std(ddof=1), 1e-4)
    pos = np.zeros(n); vto = -1
    for i in range(k + 1, n):
        j = np.searchsorted(t.values, (t[i] - pd.Timedelta(days=L)).to_datetime64(), "right") - 1
        if j < 0: continue
        if estricto and (t[i] - t[j]).days > L + 6: tr = False        # solo si el precio de referencia es el que se usaria en vivo
        else: tr = tend * ((p[i] / p[j]) - (q[i] / q[j])) > 0
        w = r[i - k + 1:i + 1]; ev = np.isfinite(w).all() and np.isfinite(sd[i - k]) and signo * w.sum() / (sd[i - k] * k ** .5) > z
        if solo_tend: pos[i] = tr
        else:
            if tr and ev: vto = i + h - 1
            pos[i] = i <= vto
    w = pos * np.minimum(1, .0025 / np.maximum(np.nan_to_num(sd, nan=9), .001)) / 5
    return np.nan_to_num(w), np.nan_to_num(r)
def libro(costo=1.5e-4, dem=0, **k):
    g = np.zeros(n); c = np.zeros(n); e = np.zeros(n); por = {}
    for s in U:
        w, r = activo(s, **k); p = np.r_[np.zeros(1 + dem), w[:-1 - dem]]; gi = p * r; ci = np.abs(np.diff(p, prepend=0)) * costo; g += gi; c += ci; e += p > 0; por[s] = gi - ci
    return g, c, e, por
def mes(x): y = pd.Series(x, t).groupby(t.to_period("M")).sum(); return y[y.index >= "2008-01"]
sh = lambda m: float(m.mean() / m.std(ddof=1) * 12 ** .5)
def res(g, c, e):
    m = mes(g - c); o = np.sort(m)[:-3]; y = m[m.index >= "2022-01"]; q = t >= "2008-01-01"
    return dict(sh=round(sh(m), 2), sh22=round(sh(y), 2), sin3=round(sh(pd.Series(o)), 2), anual=round(m.mean() * 1200, 2), bruto_pb_act=round(g[q].sum() / max(e[q].sum(), 1) * 1e4 * 5, 2), dias_act=int(e[q].sum()), meses=len(m))
O = {}; L = {}
for nom, k in {"REGLA": {}, "SIEMPRE_TENDENCIA": dict(solo_tend=True), "DEMORA1": dict(dem=1), "COSTO_X4": dict(costo=6e-4), "TREND_ESTRICTA": dict(estricto=True), "SIEMPRE_ESTRICTA": dict(estricto=True, solo_tend=True), "ESPEJO_SUBA": dict(signo=1), "TEND_BAJISTA": dict(tend=-1), "L91": dict(L=91), "L365": dict(L=365), "z0.75": dict(z=.75), "z1.25": dict(z=1.25), "h5": dict(h=5), "h15": dict(h=15), "k3": dict(k=3), "k10": dict(k=10)}.items():
    g, c, e, por = libro(**k); O[nom] = res(g, c, e); L[nom] = mes(g - c); print(nom, O[nom])
    if nom == "REGLA": print("por activo", {s: round(sh(mes(x)), 2) for s, x in por.items()}, "anios", (L[nom].groupby(L[nom].index.year).sum() * 100).round(2).to_dict())
# comprado siempre (sin senal), mismo tamano por vol
w = np.zeros(n); cc = np.zeros(n); e = np.zeros(n)
for s in U:
    a, r = activo(s, solo_tend=True, L=183); p0 = C[s].to_numpy(); sd = pd.Series(np.where(r != 0, r, np.nan)).rolling(20, min_periods=10).std().to_numpy(); q = np.r_[0, np.nan_to_num(np.minimum(1, .0025 / np.maximum(sd, .001)))[:-1]] / 5; w += q * r; cc += np.abs(np.diff(q, prepend=0)) * 1.5e-4; e += q > 0
O["COMPRADO_SIEMPRE"] = res(w, cc, e); L["COMPRADO_SIEMPRE"] = mes(w - cc); print("COMPRADO_SIEMPRE", O["COMPRADO_SIEMPRE"])
def alfa(y, Xs):
    A = np.column_stack([np.ones(len(y))] + [x.to_numpy() for x in Xs]); b = np.linalg.lstsq(A, y.to_numpy(), rcond=None)[0]; u = y - A @ b; se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * (u @ u) / (len(y) - A.shape[1])); return dict(alfa_anual=round(b[0] * 1200, 2), t=round(b[0] / se[0], 2), beta=[round(x, 2) for x in b[1:]])
for desde in ("2008-01", "2022-01"):
    y = L["REGLA"]; k = y.index >= desde
    for b in (["SIEMPRE_TENDENCIA"], ["COMPRADO_SIEMPRE"], ["SIEMPRE_TENDENCIA", "COMPRADO_SIEMPRE"]): O[f"ALFA_{desde}_{'+'.join(b)}"] = a = alfa(y[k], [L[x][k] for x in b]); print(desde, b, a)
# placebo: corre las fechas de los retrocesos conservando tendencia no aplica al codigo por bucles; en su lugar, dias en tendencia CON retroceso contra SIN
D = []
for s in U:
    a, r = activo(s); b, _ = activo(s, solo_tend=True); pa = np.r_[0, a[:-1]]; pb = np.r_[0, b[:-1]]; D.append(pd.DataFrame(dict(s=s, con=(pa > 0), ten=(pb > 0), x=np.maximum(pa, pb) * r * 5, t=t)))
D = pd.concat(D); D = D[(D.t >= "2008-01-01") & (D.con | D.ten)]; q = D.groupby("con").x.agg(["mean", "size"]); q["mean"] *= 1e4; print("pb/dia por activo a riesgo igual, con retroceso vs resto de la tendencia\n", q)
d = D.assign(m=D.t.dt.to_period("M")).groupby("m"); rg = np.random.default_rng(1); G = D.assign(m=D.t.dt.to_period("M")).groupby(["m", "con"]).x.agg(["sum", "size"]).unstack(fill_value=0); G = G.to_numpy(); f = lambda Z: Z[:, 1].sum() / Z[:, 3].sum() - Z[:, 0].sum() / Z[:, 2].sum(); bo = [f(G[rg.integers(0, len(G), len(G))]) for _ in range(4000)]; O["DIF_CON_SIN_RETROCESO"] = dict(pb=f(G) * 1e4, p=float(np.mean(np.array(bo) <= 0))); print(O["DIF_CON_SIN_RETROCESO"])
json.dump(O, open("docs/research/opus_verificacion_1_20261222/v1_etf.json", "w"), indent=0, default=float)
