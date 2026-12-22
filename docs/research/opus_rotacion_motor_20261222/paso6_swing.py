"""(b) Versión swing: tendencia no-equity (tipo MVC1) y curva/crédito (tipo RP4) reconstruidas sólo con DESC, en exceso de caja, con variantes de rotación, banda, caja y volatilidad.
No es la regla original: los retrasos se acortan a 63 ruedas dentro del tramo DESC y faltan TIP, UUP, SLV y USO en los datos locales. Sirve para comparar variantes entre sí."""
import sys, json; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from paso2_grilla import *
from edgelab.sdk.stats import bootstrap_p_mensual
from edgelab.sdk.datos import raiz_datos
rf = pd.read_parquet(raiz_datos() / "m1nt8/cboe_volatility_daily.parquet", columns=["risk_free_dtb3_prev"]); rf.index = [int(pd.Timestamp(x).strftime("%Y%m%d")) for x in rf.index]
rf = rf[[x < 20261001 and MA.a5_bloque(x) == "DESC" for x in rf.index]].iloc[:, 0]; rf = rf.groupby(level=0).last().reindex(P.index).ffill(); rf = (rf / (100 if rf.median() > 0.2 or rf.max() > 1 else 1)) / 252
ETF = ["SHY", "IEI", "IEF", "TLT", "LQD", "HYG", "GLD", "DBC"]; FX = ["EURUSD", "GBPUSD", "AUDUSD", "JPYUSD"]; A = ETF + FX; r = np.expm1(R[A]); usa_caja = pd.Series({a: 0.0 if a in FX else 1.0 for a in A}); mesd = P.index.to_numpy() // 100
sd = pd.DataFrame({a: r[a].dropna().rolling(63, min_periods=30).std().reindex(P.index) for a in A}) * math.sqrt(252); kt = P.groupby(T).cumcount()
def senal(hs, forma):
    s = 0
    for h in hs:
        m = pd.DataFrame({a: MA.mom(P[a], T, h) for a in A}); L = np.minimum(kt, h).clip(lower=1); zz = m.div(sd / math.sqrt(252)).div(np.sqrt(L), axis=0); s = s + (np.tanh(zz / 1.5) if forma == "tanh" else np.sign(zz)) / len(hs)
    return s
def rp4():
    w = pd.DataFrame(0.0, index=P.index, columns=A); cu = MA.sobre_media(P.IEI / P.TLT, T, 63); cr = MA.sobre_media(P.HYG / P.LQD, T, 63); up, st = cu > 0, cr < 0      # curva: IEI/TLT como sustituto de TNX-IRX
    w.loc[up, ["IEF", "TLT"]] += .125; w.loc[up, "SHY"] -= .25; w.loc[~up, ["SHY", "GLD"]] += [.15, .1]; w.loc[~up, "TLT"] -= .25; w.loc[st, ["GLD", "IEF", "EURUSD"]] += [.2, .2, -.1]; w.loc[~st, "LQD"] += .25; w.loc[~st, "SHY"] -= .25
    return w.where((cu.notna() & cr.notna()), 0.0).div(w.abs().sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
def cohortes(W, n):
    o = 0; g = np.arange(len(W)) % n
    for k in range(n): x = W.copy(); x[g != k] = np.nan; x[(kt == 9).to_numpy()] = W[(kt == 9).to_numpy()]; o = o + x.groupby(T).ffill().fillna(0) / n
    return o
def banda(W, b):
    X = W.to_numpy().copy(); t = T.to_numpy()
    for i in range(1, len(X)):
        if t[i] == t[i - 1]: q = np.abs(X[i] - X[i - 1]) <= b * np.maximum(np.abs(X[i]), 0.03); X[i] = np.where(q, X[i - 1], X[i])
    return pd.DataFrame(X, W.index, W.columns)
def correr(nom, W, bps, vt=None, tope=3.0, corr0=[]):
    W = W.fillna(0); Wp = W.groupby(T).shift(1)
    if vt:
        x = (Wp * r.fillna(0)).sum(axis=1).where(Wp.notna().all(axis=1)).dropna(); v = (x.rolling(60, min_periods=30).std() * math.sqrt(252)).shift(1).reindex(P.index).ffill(); W2 = W.mul((vt / v).clip(upper=tope).fillna(1.0), axis=0); Wp = W2.groupby(T).shift(1); W = W2
    ok = Wp.notna().all(axis=1) & r.notna().sum(axis=1).gt(6); g = (Wp * r.fillna(0)).sum(axis=1); caja = (Wp * usa_caja).sum(axis=1) * rf; dw = Wp.groupby(T).diff().abs().sum(axis=1); c = dw * bps / 2e4 + (-Wp).clip(lower=0)[ETF].sum(axis=1) * .005 / 252
    b = (g - caja)[ok]; n = b - c[ok]; mm = lambda x: x.groupby(x.index.to_numpy() // 100).sum(); mb, mn = mm(b), mm(n); t = mn.mean() / mn.std() * math.sqrt(len(mn)); m3 = np.sort(mn)[:-3]; n22 = mn[mn.index >= 202201]; eq = n.cumsum()
    return mn, dict(id=nom, bps=bps, meses=len(mn), vol=round(n.std() * math.sqrt(252) * 100, 1), rota=round(dw[ok].mean() * 252 / 2, 1), bruto=round(sharpe(mb), 2), sharpe=round(sharpe(mn), 2), con_caja=round(sharpe(mm(g[ok] - c[ok])), 2), sh22=round(sharpe(n22), 2), sin3=round(sharpe(m3), 2), p=0.5 * math.erfc(t / math.sqrt(2)), mdd=round((eq - eq.cummax()).min() / n.std() / math.sqrt(252), 2))
F, S = [], {}
def add(n, W, bps, **k): S[n], f = correr(n, W, bps, **k); F.append(f)
def tend(hs=(21, 63), forma="tanh", quita=(), largo=False):
    s = senal(hs, forma).drop(columns=list(quita)); s = s.clip(lower=0) if largo else s; w = s / sd[s.columns].clip(lower=.03); return w.div(w.abs().sum(axis=1).replace(0, np.nan), axis=0).reindex(columns=A).fillna(0)
B = tend(); C5 = cohortes(B, 5)
for n, W, k in [("T_BASE_5coh", C5, {}), ("T_diario", B, {}), ("T_10coh", cohortes(B, 10), {}), ("T_21coh", cohortes(B, 21), {}), ("T_banda20", banda(B, .2), {}), ("T_banda50", banda(B, .5), {}), ("T_volobj10", C5, dict(vt=.10)), ("T_volobj10_banda50", banda(B, .5), dict(vt=.10)), ("T_volobj5", C5, dict(vt=.05)),
    ("T_sin_SHY_IEI", cohortes(tend(quita=["SHY", "IEI"]), 5), {}), ("T_sin_SHY_IEI_banda50", banda(tend(quita=["SHY", "IEI"]), .5), {}), ("T_sin_FX", cohortes(tend(quita=FX), 5), {}), ("T_solo_FX", cohortes(tend(quita=ETF), 5), {}), ("T_largo", cohortes(tend(largo=True), 5), {}), ("T_largo_sinSHY", cohortes(tend(largo=True, quita=["SHY", "IEI"]), 5), {}),
    ("T_signo", cohortes(tend(forma="signo"), 5), {}), ("T_h21", cohortes(tend((21,)), 5), {}), ("T_h63", cohortes(tend((63,)), 5), {}), ("T_h10_21_63", cohortes(tend((10, 21, 63)), 5), {}), ("T_acuerdo", cohortes(tend().where(np.sign(senal((21,), "signo")) == np.sign(senal((63,), "signo")), 0), 5), {})]: add(n, W, 5, **k)
Q = rp4()
for n, W, k in [("RP_BASE_5coh", cohortes(Q, 5), {}), ("RP_diario", Q, {}), ("RP_10coh", cohortes(Q, 10), {}), ("RP_21coh", cohortes(Q, 21), {}), ("RP_banda50", banda(cohortes(Q, 5), .5), {}), ("RP_volobj5", cohortes(Q, 5), dict(vt=.05)), ("RP_sin_corto_SHY", cohortes(Q.assign(SHY=Q.SHY.clip(lower=0)), 5), {})]: add(n, W, 10, **k)
eq = {}
iv = (1 / sd[["IEF", "TLT", "GLD", "DBC", "HYG"]]); iv = iv.div(iv.sum(axis=1), axis=0).reindex(columns=A).fillna(0); add("PASIVA_1/vol(control)", cohortes(iv, 21), 5); add("PASIVA_volobj5(control)", cohortes(iv, 21), 5, vt=.05)
add("T+PASIVA", cohortes(iv, 21) * .5 + banda(B, .5) * .5, 5)
G = pd.DataFrame(F); G["q"] = bh_fdr(G.p.tolist(), .1)[1]; G.to_csv(AQ / "swing.csv", index=False); pd.set_option("display.width", 220); print("caja media anual %", round(rf.mean() * 25200, 2)); print(G.to_string())
rgn = lambda W: None
for n, b in (("T_banda50", "T_BASE_5coh"), ("T_sin_SHY_IEI_banda50", "T_BASE_5coh"), ("T_volobj10_banda50", "T_BASE_5coh"), ("RP_21coh", "RP_BASE_5coh")):
    a, c = S[n] / S[n].std(), S[b] / S[b].std(); d = (a - c).dropna(); print(n, "-", b, "dif. mensual en desvíos", round(d.mean(), 3), "t", round(d.mean() / d.std() * math.sqrt(len(d)), 2), "corr", round(S[n].corr(S[b]), 2))
ib = pd.Series(IBSm, index=MES)
print("corr IBS10", {k: round(S[k].corr(ib), 2) for k in ("T_BASE_5coh", "RP_BASE_5coh", "PASIVA_1/vol(control)")})
# Series originales publicadas (sólo filas DESC): escala por volatilidad previa y mezcla
import gzip
o = {}
for ruta, cs in (("macro_cta_vrp_20261127/SERIES_DESC_REP.csv.gz", ["MVC1_CTA_NonEq_MultiHorizon", "MVC4_MoreiraMuir_VolManaged"]), ("macro_risk_premia_20261127/SERIES_MACRO_RP_DR.csv.gz", ["RP4_Rates_Curve_Credit"])):
    d = pd.read_csv(AQ.parent / ruta, index_col=0, usecols=lambda c: c in cs or c.startswith("Unnamed")); d.index = [int(str(x)[:10].replace("-", "")) for x in d.index]; d = d[[x >= 20080101 and MA.a5_bloque(x) == "DESC" for x in d.index]]
    for c in cs: o[c[:4]] = d[c].dropna()
O = pd.DataFrame(o).dropna(); f2 = []
def pub(n, x): m = x.groupby(x.index.to_numpy() // 100).sum(); f2.append(dict(id=n, sharpe=round(sharpe(m), 2), sh22=round(sharpe(m[m.index >= 202201]), 2), sin3=round(sharpe(np.sort(m)[:-3]), 2)))
for c in O:
    pub("ORIG_" + c, O[c])
    for n in (20, 60, 120): v = O[c].rolling(n, min_periods=15).std().shift(1); pub(f"ORIG_{c}_volobj{n}", (O[c] * (O[c].std() / v).clip(upper=2.5)).dropna())
    cu = O[c].cumsum(); pub(f"ORIG_{c}_solo_si_sube60", O[c] * (cu.shift(1) > cu.shift(61)))
w = O / O.rolling(60, min_periods=30).std().shift(1); pub("ORIG_MVC1+RP4_igual_riesgo", (w.MVC1 + w["RP4_"]).dropna()); pub("ORIG_3_igual_riesgo", w.sum(axis=1).loc[w.dropna().index]); f2 = pd.DataFrame(f2); f2.to_csv(AQ / "swing_series_publicadas.csv", index=False); print(f2.to_string())
