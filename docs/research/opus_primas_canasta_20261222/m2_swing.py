"""M2: versión swing de la canasta (5 familias, sólo filas DESC) y mejoras: neteo, bandas, frecuencia, riesgo por familia, vol objetivo, retroceso, volatilidad."""
import json
import numpy as np, pandas as pd
from comun import *
from edgelab import costos
from edgelab.research import catalogo_condiciones as CC
C = etf(); C = C[C.SHY.notna()]; idx = C.index; con = contigua(idx); R = retornos(C)
S = pd.read_parquet(AQUI / "sesiones_desc.parquet"); S["t"] = pd.to_datetime(S.fecha.astype(str)); FR = {s: .0003 for s in C}
FRI = pd.DataFrame(.0003, index=idx, columns=C.columns)
for s in ("GC", "SI", "CL"):        # futuros con cierre 16:00 ajustado por empalme; retorno sobre precio crudo previo
    x = S[S.mercado == s].set_index("t"); r = ((x.c_adj - x.c_adj.shift(1)) / x.p1555.shift(1)).where(x.contigua); R[s] = r.reindex(idx).clip(-.2, .2).where(con); FRI[s] = (costos.friccion_rt_puntos(s, "base") / x.p1555).reindex(idx).ffill()
A = list(R.columns); vol = R.rolling(63, min_periods=20).std().shift(0).clip(lower=1e-4); v20 = R.rolling(20, min_periods=10).std().clip(lower=1e-4); Rz = R.fillna(0)
dias = np.array([(i.year * 12 + i.month) for i in idx]); orden = np.busday_count(np.datetime64("2004-01-01"), idx.values.astype("datetime64[D]"))   # reloj de rebalanceo por calendario
hab = {}; 
def habil(y, m): return hab.setdefault((y, m), [pd.Timestamp(d) for d in CC._habiles_del_mes(y, m)])
def sig(t):                               # próxima rueda por calendario (conocido de antemano)
    y, m = t.year, t.month; h = [d for d in habil(y, m) if d > t]
    return h[0] if h else habil(y + (m == 12), m % 12 + 1)[0]
nx = pd.DatetimeIndex([sig(t) for t in idx]); fin = np.array([sum(d >= t for d in habil(t.year, t.month)) for t in nx])        # posición desde el fin del mes de la rueda siguiente
nx2 = pd.DatetimeIndex([sig(t) for t in nx]); lab = np.array([np.busday_count(a, b) for a, b in zip(nx.values.astype("datetime64[D]"), nx2.values.astype("datetime64[D]"))]); prefer = lab > 1
Z = lambda: pd.DataFrame(0., index=idx, columns=A)
def norm(cols, act=None):
    iv = 1 / vol[cols]; w = iv.div(iv.sum(axis=1), axis=0); return (w if act is None else w.where(act, 0)).fillna(0)
def cada(W, k): 
    if k <= 1: return W
    g = orden // k; toca = np.r_[True, g[1:] != g[:-1]]; return W[toca].reindex(idx).ffill().fillna(0)
def fam(look=(21, 63), k_mom=3, k_cr=5, k_dm=21):
    F = {}; W = Z(); b = norm(["SHY", "IEI", "IEF", "TLT"]); W[b.columns] = b.where(pd.Series(np.isin(fin, (3, 2, 1)), idx), 0) * .7; e = norm(["SPY", "QQQ"]); W[e.columns] += e.where(pd.Series(prefer, idx), 0) * .3; F["CALENDARIO"] = W
    W = Z(); c = ["GC", "SI", "GLD", "CL"]; m = nx.month.to_numpy(); act = pd.DataFrame({s: np.isin(m, (2, 3, 4, 5) if s == "CL" else (8, 12, 1)) for s in c}, index=idx); W[c] = norm(c, act); F["ESTACIONALIDAD"] = W
    W = Z(); q = C.HYG / C.LQD; on = q > q.rolling(63, min_periods=30).mean(); ok = q.rolling(63, min_periods=30).count() >= 30; W["HYG"] = (on & ok) * 1.; W["TLT"] = W["IEF"] = (~on & ok) * .5; F["CREDITO"] = cada(W, k_cr)
    W = Z(); u = ["SPY", "QQQ", "EFA", "EEM", "GLD", "TLT"]; x = score(C, 126)[u]; h = (x.rank(axis=1, ascending=False) <= 2) & (x > 0); iv = (1 / vol[u]).where(h, 0); W[u] = iv.div(iv.sum(axis=1).replace(0, np.nan), axis=0).fillna(0); F["DUAL"] = cada(W, k_dm)
    W = Z(); u = ["TLT", "IEF", "GLD", "DBC", "HYG", "LQD"]; x = sum(score(C, n)[u] for n in look); iv = 1 / v20[u]; W[u] = iv.where(x > 0, 0).div(iv.sum(axis=1), axis=0).fillna(0); F["BONOS_METALES"] = cada(W, k_mom)
    return F
def pnl(W, mult=1., parte=False):
    p = W.shift(1).fillna(0); g = (p * Rz).sum(axis=1); c = (.5 * mult * p.diff().abs().fillna(0) * FRI[p.columns].ffill().fillna(.0003)).sum(axis=1); return (g, c) if parte else g - c
def banda(W, b):
    V = W.to_numpy(); o = np.zeros_like(V); cur = V[0].copy()
    for i in range(len(V)): m = np.abs(V[i] - cur) > b; m |= (V[i] == 0) & (cur != 0) & (cur < b); cur = np.where(m, V[i], cur); o[i] = cur
    return pd.DataFrame(o, index=idx, columns=W.columns)
def objetivo(W, n=60, meta=.06, tope=2.):
    s = pnl(W).rolling(n, min_periods=20).std() * 252 ** .5; k = (meta / s).clip(upper=tope).fillna(1); return W.mul(cada(k.to_frame("k"), 5).k, axis=0)
F = fam(); med = lambda D: sum(D.values()) / len(D); B = med(F); V = {}
V["BASE_5_FAMILIAS"] = pd.concat([pnl(w) for w in F.values()], axis=1).mean(axis=1)
W = {"NETEADA": B}
for b in (.01, .02, .04, .08): W[f"BANDA_{b}"] = banda(B, b)
for k in (3, 5, 10, 21): W[f"CADA_{k}"] = cada(B, k)
for n in (20, 60, 120): W[f"VOLOBJ_{n}"] = objetivo(B, n)
for f in F: W[f"SIN_{f}"] = med({a: b for a, b in F.items() if a != f})
for n in (60, 126):
    iv = pd.DataFrame({f: 1 / pnl(w).rolling(n, min_periods=30).std().clip(lower=2e-4) for f, w in F.items()}); iv = iv.div(iv.sum(axis=1), axis=0).fillna(.2); W[f"RIESGO_FAM_{n}"] = sum(F[f].mul(iv[f], axis=0) for f in F)
for nom, kw in dict(MOM_63_126=dict(look=(63, 126)), MOM_21_63_126_252=dict(look=(21, 63, 126, 252)), MOM_126_252=dict(look=(126, 252)), DUAL_SEMANAL=dict(k_dm=5), DUAL_10=dict(k_dm=10), CRED_10=dict(k_cr=10), CRED_DIARIO=dict(k_cr=1), MOM_CADA_10=dict(k_mom=10)).items(): W[nom] = med(fam(**kw))
z1 = (R / v20.shift(1)); z5 = R.rolling(5, min_periods=4).sum() / (v20 * 5 ** .5)       # retroceso: movimiento reciente de cada activo en desvíos
for nom, x, u in (("RETRO_1D", z1, .5), ("RETRO_5D", z5, .5), ("RETRO_5D_FUERTE", z5, 1.)):
    W[nom + "_x1.5_x0.5"] = B * (1 + .5 * (x < -u) - .5 * (x > u)).reindex(columns=B.columns).fillna(1); W[nom + "_SOLO"] = B.where(cada((x < -u).astype(float).rolling(5, min_periods=1).max(), 1) > 0, 0)
    W[nom + "_ESPEJO_SOLO"] = B.where((x > u).astype(float).rolling(5, min_periods=1).max() > 0, 0)
va = v20.rolling(250, min_periods=100).rank(pct=True)
W["MITAD_VOL_ALTA"] = B * (1 - .5 * (va > .8)); W["SOLO_VOL_ALTA"] = B.where(va > .67, 0); W["SOLO_VOL_BAJA"] = B.where(va <= .67, 0)
W["COMBO_NETA_B02_VOL60"] = banda(objetivo(B, 60), .02); W["COMBO_CADA5_VOL60"] = cada(objetivo(B, 60), 5)
for k, w in W.items(): V[k] = pnl(w)
V["CONTROL_PESOS_FIJOS"] = pnl(pd.DataFrame(np.tile(B.mean().to_numpy(), (len(B), 1)), index=idx, columns=A))
ini = "2008-01"; M = {k: mensual(v) for k, v in V.items()}; M = {k: m[m.index >= ini] for k, m in M.items()}; b = M["BASE_5_FAMILIAS"]; O = {}
rng = np.random.default_rng(3)
def difer(m):                             # mejora a igual volatilidad, bootstrap pareado por mes
    x, y = m.to_numpy(), b.to_numpy(); s = lambda a: a.mean(-1) / a.std(-1, ddof=1) * 12 ** .5; i = rng.integers(0, len(x), (3000, len(x))); d = s(x[i]) - s(y[i]); return round(float(s(x) - s(y)), 3), round(float((d <= 0).mean()), 3)
def rot(w): return float(w.shift(1).fillna(0).diff().abs().sum(axis=1).mean() * 21)
for k, m in M.items():
    r = resumen(m); d = difer(m); w = W.get(k); g = mensual(pnl(w, parte=True)[0]) if w is not None else None; m22 = m[m.index >= "2022-01"]; g = g[g.index >= ini] if g is not None else None
    O[k] = dict(r, anual=round(r["media"] * 12 * 100, 2), bruto_anual=round(float(g.mean() * 1200), 2) if g is not None else None, vol=round(float(m.std() * 12 ** .5 * 100), 2), sh22=round(float(m22.mean() / m22.std() * 12 ** .5), 2), mdd=round(float((m.cumsum() - m.cumsum().cummax()).min() * 100), 2), rotacion_mes=round(rot(w), 2) if w is not None else None, expo=round(float(w.abs().sum(axis=1).mean()), 2) if w is not None else None, dSh=d[0], p_mejora=d[1])
for f, w in F.items(): m = mensual(pnl(w)); m = m[m.index >= ini]; O["FAM_" + f] = dict(resumen(m), anual=round(float(m.mean() * 1200), 2), sh22=round(float(m[m.index >= "2022-01"].mean() / m[m.index >= "2022-01"].std() * 12 ** .5), 2)); M["FAM_" + f] = m
# placebo de momento: el mismo libro corrido en el tiempo (200 corrimientos)
Bz, Rr = B.to_numpy(), Rz.to_numpy(); obs = O["NETEADA"]["sharpe"]; pl = []
for z in rng.integers(60, len(B) - 60, 200): x = mensual((np.roll(Bz, z + 1, 0) * Rr).sum(1), idx); x = x[x.index >= ini]; pl.append(x.mean() / x.std() * 12 ** .5)
g = mensual(pnl(B, parte=True)[0]); g = g[g.index >= ini]; gs = g.mean() / g.std() * 12 ** .5; O["_placebo_corrido"] = dict(bruto_sharpe=round(float(gs), 3), media=round(float(np.mean(pl)), 3), p=round((1 + sum(v >= gs for v in pl)) / 201, 3))
I = S[S.ibs10.fillna(False).astype(bool) & S.contigua & ~S.empalme].copy(); I["r"] = (I.p1555 - I.p1830) / I.atr / 4 - I.mercado.map({s: costos.friccion_rt_puntos(m, "base") for s, m in dict(ES="MES", NQ="MNQ", YM="MYM", RTY="M2K").items()}) / I.atr / 4
ib = I.groupby(I.t.dt.to_period("M")).r.sum().reindex(b.index, fill_value=0); O["_corr_ibs10"] = {k: round(float(np.corrcoef(M[k], ib)[0, 1]), 2) for k in ("BASE_5_FAMILIAS", "NETEADA", "RETRO_5D_SOLO")}
json.dump(O, open(AQUI / "m2.json", "w"), indent=0, default=float); pd.DataFrame(M).assign(IBS10=ib).pipe(lambda d: d.set_axis(d.index.astype(str))).to_parquet(AQUI / "m2_mensual.parquet"); B.to_parquet(AQUI / "libro_base.parquet")
pd.set_option("display.width", 250); d = pd.DataFrame({k: v for k, v in O.items() if k[0] != "_"}).T; print(d[["meses", "sharpe", "ic90", "p", "no3", "sh22", "anual", "bruto_anual", "vol", "mdd", "rotacion_mes", "expo", "dSh", "p_mejora"]].to_string()); print(O["_placebo_corrido"], O["_corr_ibs10"])
