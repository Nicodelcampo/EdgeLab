"""FC84 con codigo propio (sin motor.py): numpy/pandas, 6 tramos, deriva, funding real, solo DESC."""
import json, sys, numpy as np, pandas as pd
from pathlib import Path
from edgelab.holdout import a5_bloque
B = Path("E:/EdgeLab-rev1206/data"); R = Path("docs/research"); src = (R / "opus_cripto_20261222/panel.py").read_text(encoding="utf8"); EXC = set(src.split('EXC = set("')[1].split('"')[0].split())
g = pd.date_range("2021-01-01", "2026-09-30 20:00", freq="4h"); dd = g.normalize(); ud = dd.unique(); es = pd.Series([a5_bloque(int(x.strftime("%Y%m%d"))) == "DESC" for x in ud], ud); DE = es[dd].to_numpy(); ok = g[DE]
u = pd.read_csv(R / "cripto_pit_20261127/UNIVERSO_PIT.csv"); u = u[(u.mes >= "2021-01") & (u.mes <= "2026-09")]; syms = [s for s in sorted(u.simbolo.unique()) if s.isascii() and s[:-4] not in EXC and (B / f"crypto_binance_pit_4h/{s}_4h.parquet").exists()]
P = {k: {} for k in "cqntf"}
for s in syms:
    d = pd.read_parquet(B / f"crypto_binance_pit_4h/{s}_4h.parquet", columns=["close", "qvol", "count", "taker_qvol"]); d.index = pd.DatetimeIndex(d.index).tz_localize(None); d = d[d.index.isin(ok)]
    for k, c in zip("cqnt", d.columns): P[k][s] = d[c].astype(float)
    f = B / f"crypto_binance_pit_1d/{s}_1d_funding.parquet"
    if f.exists(): q = pd.read_parquet(f, columns=["funding"]).funding; q.index = pd.DatetimeIndex(q.index).tz_localize(None).normalize(); P["f"][s] = q[q.index.isin(ok.normalize())]
C, Q, N, T = (pd.DataFrame(P[k]).reindex(index=g, columns=syms) for k in "cqnt"); Fd = pd.DataFrame(P["f"]).reindex(index=ud, columns=syms); assert C[~DE].isna().all().all()
FB = Fd.reindex(dd).to_numpy(); FP = Fd.shift(1).reindex(dd).to_numpy(); falta = {s: 1 for s in set(u.simbolo) - set(syms) if s[:-4] not in EXC}; print("monedas", len(syms), "del universo sin velas", list(falta)[:10], "BTC funding diario medio pb", np.nanmean(Fd.BTCUSDT) * 1e4, "indice", g[0], flush=True)
r = C / C.shift(1) - 1; r = r.where(r.abs() <= 1.5).clip(-.95, 1.5); ra = r.to_numpy()
mes = {m: set(x) for m, x in u.groupby("mes").simbolo}; pit = np.array([[s in mes.get(m, ()) for s in syms] for m in pd.unique(g.strftime("%Y-%m"))]); im = pd.factorize(g.strftime("%Y-%m"))[0]; pit = pit[im]
Y = pd.read_csv(R / "cripto_prop_hyro_20261215/BYBIT_LISTADO.csv").set_index("binance")
def bybit(antes=2, edad=180):
    o = np.zeros(C.shape, bool)
    for j, s in enumerate(syms):
        if s not in Y.index or not isinstance(Y.alta[s], str): continue
        k = g >= pd.Timestamp(Y.alta[s]) + pd.Timedelta(days=edad)
        if isinstance(Y.baja[s], str) and Y.baja[s] < "2026-10-01": k &= g < pd.Timestamp(Y.baja[s]) - pd.Timedelta(days=antes)
        o[:, j] = k
    return o
v360, v180, v90 = (r.rolling(a, min_periods=b).std() for a, b in ((360, 42), (180, 42), (90, 42))); rk = Q.where(C.notna()).rolling(180, min_periods=42).mean().where(C.notna()).rank(axis=1, ascending=False).to_numpy(); med = Q.rolling(180, min_periods=42).median().to_numpy() * 6
def eleg(by, qmin=5e7, desfase=0):
    base = pit & (v360.to_numpy() * 2190 ** .5 >= .25) & C.notna().to_numpy(); o = np.zeros_like(base); p = np.zeros(base.shape[1], bool)
    for i in range(len(o)): p = base[i] & ((rk[i] <= 20) | (p & (rk[i] <= 25))); o[i] = p
    return o & by & (med >= qmin)
def zz(x, E):
    x = pd.DataFrame(np.where(E, np.asarray(x, float), np.nan)); n = x.notna().sum(axis=1); return x.sub(x.mean(axis=1), axis=0).div(x.std(axis=1), axis=0).clip(-3, 3).where(n >= 5).to_numpy()
def puntaje(E, L=84, wf=.5, W=(.35, .35, .30)):
    m = max(L // 2, 6); act = np.log1p(N.clip(lower=1).rolling(L, min_periods=m).mean() / N.clip(lower=1).rolling(180, min_periods=42).mean()); mv = C - C.shift(L); ef = mv / C.diff().abs().rolling(L, min_periods=m).sum(); of = ((2 * T - Q) / Q.clip(lower=1e-6)).clip(-1, 1); x = (C / C.shift(L) - 1).clip(-.95, 3) / v90.clip(lower=.002) * act; o = of.rolling(L, min_periods=m).mean() / of.rolling(L, min_periods=m).std().clip(lower=1e-4)
    return W[0] * zz(ef * act, E) + W[1] * zz(x, E) + W[2] * zz(o, E) + (wf * np.nan_to_num(zz(-FP, E)) if wf else 0)
def tramo(S, E, fase, K=6, H=12, atraso=0, iv=True):
    n, m = S.shape; w = np.zeros(m); LA = set(); SA = set(); G_ = np.zeros(n); Fu = np.zeros(n); Ro = np.zeros(n); vol = np.maximum(np.nan_to_num(v180.to_numpy() * 2190 ** .5, nan=9), .15); pend = {}
    for t in range(n):
        if w.any(): x = np.nan_to_num(ra[t]); G_[t] = w @ x; Fu[t] = -(w @ np.nan_to_num(FB[t])) / 6; w = w * (1 + x)
        if t % 6 == fase:
            e = np.flatnonzero(E[t] & np.isfinite(S[t])); nw = np.zeros(m)
            if len(e) < 12: LA, SA = set(), set()
            else:
                o = e[np.argsort(-S[t][e], kind="stable")]; top = [j for j in o[:H] if j in LA][:K]; top += [j for j in o if j not in top][:K - len(top)]; inv = o[::-1]; bot = [j for j in inv[:H] if j in SA and j not in top][:K]; bot += [j for j in inv if j not in bot and j not in top][:K - len(bot)]; LA, SA = set(top), set(bot)
                a, b = (1 / vol[t][q] if iv else np.ones(len(q)) for q in (top, bot)); nw[top] = .5 * a / a.sum(); nw[bot] = -.5 * b / b.sum()
            pend[t + atraso] = nw
        if t in pend: nw = pend.pop(t); Ro[t] = np.abs(nw - w).sum(); w = nw
    return G_, Fu, Ro
sh = lambda x: float(x.mean() / x.std(ddof=1) * 365 ** .5)
dia = lambda x, D: pd.Series(x, g).groupby(dd).sum().reindex(D)
def correr(E, S, desde="2022-01-01", D=None, **k):
    if D is None: v = pd.Series(np.isfinite(S).sum(1) >= 10, g).groupby(dd).min(); D = v.index[v.to_numpy() & (v.index >= desde)]
    X = [np.zeros(len(g)) for _ in range(3)]
    for f in range(6): X = [a + b / 6 for a, b in zip(X, tramo(S, E, f, **k))]
    return X, D
def res(X, D, c=10):
    p = dia(X[0] + X[1] - X[2] * c / 1e4, D); m = p.groupby(p.index.to_period("M")).sum(); b = m.nlargest(3).index
    return dict(dias=len(D), bruto=round(sh(dia(X[0] + X[1], D)), 2), sh=round(sh(p), 2), sh40=round(sh(dia(X[0] + X[1] - X[2] * .002, D)), 2), t_mes=round(m.mean() / m.std(ddof=1) * len(m) ** .5, 2), meses=len(m), sin3=round(sh(p[~p.index.to_period("M").isin(b)]), 2), anual=round(p.mean() * 36500, 1), precio=round(dia(X[0], D).mean() * 36500, 1), fund=round(dia(X[1], D).mean() * 36500, 1), mdd=round((p.cumsum() - p.cumsum().cummax()).min() * 100, 1), sh24=round(sh(p[p.index >= "2024"]), 2), anios={int(a): round(x.sum() * 100, 1) for a, x in p.groupby(p.index.year)}), p
O = {}; E0 = eleg(bybit()); S0 = puntaje(E0); X0, D0 = correr(E0, S0)
def show(n, X, D): O[n], p = res(X, D); print(n, O[n], flush=True); return p
p = show("FC84", X0, D0); o = pd.read_csv(R / "opus_cripto_20261222/SERIE_FC84_DESC.csv", index_col=0, parse_dates=True).iloc[:, 0]; j = p.index.intersection(o.index); O["corr_con_original"] = float(np.corrcoef(p[j], o[j])[0, 1]); print("corr con la serie del agente", O["corr_con_original"], "dif max", float((p[j] - o[j]).abs().max()), len(o), len(p))
b = dia(np.nan_to_num(ra[:, syms.index("BTCUSDT")]), D0); print("corr BTC", np.corrcoef(b, p)[0, 1]); O["corr_btc"] = float(np.corrcoef(b, p)[0, 1])
show("atraso_4h", correr(E0, S0, atraso=1)[0], D0); show("atraso_24h", correr(E0, S0, atraso=6)[0], D0); show("peso_igual", correr(E0, S0, iv=False)[0], D0)
for L in (42, 63, 105, 126): show(f"L{L}", *correr(E0, puntaje(E0, L)))
for w in (0, .25, 1.): show(f"fund{w}", *correr(E0, puntaje(E0, wf=w)))
for K, H in ((4, 8), (8, 14)): show(f"K{K}", correr(E0, S0, K=K, H=H)[0], D0)
for n, W in dict(solo_CM4=(1, 0, 0), solo_XSM=(0, 1, 0), solo_OFI=(0, 0, 1)).items(): show(n, *correr(E0, puntaje(E0, wf=0, W=W)))
E1 = eleg(bybit(antes=0)); show("sin_anticipar_baja", *correr(E1, puntaje(E1)))
E2 = eleg(np.ones(C.shape, bool)); show("universo_binance_2021", *correr(E2, puntaje(E2), desde="2021-01-01"))
E3 = eleg(bybit(), qmin=1.5e8); show("liquidez_150M", *correr(E3, puntaje(E3)))
# lado largo y corto por separado contra canasta igual del universo elegible
rg = np.random.default_rng(11); PL = []
for i in range(25):
    h = np.cumsum(rg.standard_normal(S0.shape), 0); x = h.copy(); x[84:] -= h[:-84]; X = [np.zeros(len(g))] * 3
    for f in (0, 3): X = [a + b / 2 for a, b in zip(X, tramo(np.where(np.isfinite(S0), x, np.nan), E0, f))]
    PL.append(sh(dia(X[0] + X[1] - X[2] * .001, D0)))
O["placebo_ruido"] = dict(media=float(np.mean(PL)), max=float(np.max(PL)), sd=float(np.std(PL))); print(O["placebo_ruido"])
json.dump(O, open("docs/research/opus_verificacion_1_20261222/v4_cripto.json", "w"), indent=0, default=float)
