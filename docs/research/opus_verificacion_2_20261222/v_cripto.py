"""Verificador: FC84 y mezcla con CRIPTO_COMBO, codigo propio (numpy, sin importar motor.py ni panel.py). Solo DESC, filtrado por dia al leer."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.holdout import a5_bloque
A = Path(__file__).parent; R = A.parent; D = Path("E:/EdgeLab-rev1206/data"); rg = np.random.default_rng(3); OUT = {}
G = pd.date_range("2021-01-01", "2026-09-30 20:00", freq="4h"); dg = G.normalize(); ud = dg.unique(); es = {d: a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in ud}; desc = np.array([es[d] for d in dg]); T_ = len(G)
U = pd.read_csv(R / "cripto_pit_20261127/UNIVERSO_PIT.csv"); U = U[(U.mes >= "2021-01") & (U.mes <= "2026-09")]; L = pd.read_csv(R / "cripto_prop_hyro_20261215/BYBIT_LISTADO.csv").set_index("binance"); NO = {"USDC", "BUSD", "TUSD", "FDUSD", "USDP", "PAXG", "XAU", "XAG", "BTCDOM", "DEFI", "EUR", "GBP"}
sy = [q.name[:-11] for q in sorted((D / "crypto_binance_pit_4h").glob("*_4h.parquet")) if q.name[:-11].isascii()]; C, Q, N, B, F = [], [], [], [], []; ok = []
import re
EXC = set(re.search(r'EXC = set\("([^"]+)"', (R / "opus_cripto_20261222/panel.py").read_text(encoding="utf-8")).group(1).split()); sy = [s for s in sy if s[:-4] not in EXC]
for s in sy:
    d = pd.read_parquet(D / f"crypto_binance_pit_4h/{s}_4h.parquet", columns=["close", "qvol", "count", "taker_qvol"]); d = d[~d.index.duplicated()].reindex(G); d[~desc] = np.nan
    if d.close.notna().sum() < 60: continue
    p = D / f"crypto_binance_pit_1d/{s}_1d_funding.parquet"; f = pd.Series(np.nan, ud)
    if p.exists(): q = pd.read_parquet(p, columns=["funding"]).funding; q.index = q.index.tz_localize(None).normalize(); f = q.groupby(level=0).last().reindex(ud); f[[not es[i] for i in ud]] = np.nan
    ok.append(s); C.append(d.close.to_numpy(float)); Q.append(d.qvol.to_numpy(float)); N.append(d["count"].to_numpy(float)); B.append(d.taker_qvol.to_numpy(float)); F.append(f.reindex(dg).to_numpy())
C, Q, N, B, F = (pd.DataFrame(np.array(x).T, G, ok) for x in (C, Q, N, B, F)); K = len(ok); print("monedas", K)
r = C.pct_change(fill_method=None); r = r.where(r.abs() <= 1.5).clip(-.95, 1.5); mes = G.strftime("%Y-%m"); uni = {m: set(g.simbolo) for m, g in U.groupby("mes")}; pit = np.array([[s in uni.get(m, ()) for s in ok] for m in sorted(set(mes))])[np.searchsorted(sorted(set(mes)), mes)]
def elig(baja=2):
    byb = np.zeros((T_, K), bool)
    for j, s in enumerate(ok):
        a, b = L.alta.get(s), L.baja.get(s); a = pd.Timestamp(a) if isinstance(a, str) else pd.Timestamp("2099-01-01")
        if a < pd.Timestamp("2026-10-01"):
            byb[:, j] = G >= a + pd.Timedelta(days=180)
            if isinstance(b, str) and b < "2026-10-01": byb[:, j] &= G < pd.Timestamp(b) - pd.Timedelta(days=baja)
    v3 = (r.rolling(360, min_periods=42).std() * 2190 ** .5).to_numpy(); rk = Q.where(C.notna()).rolling(180, min_periods=42).mean().where(C.notna()).rank(axis=1, ascending=False).to_numpy(); base = pit & (v3 >= .25) & C.notna().to_numpy(); E = np.zeros((T_, K), bool); an = np.zeros(K, bool)
    for t in range(T_): an = base[t] & ((rk[t] <= 20) | (an & (rk[t] <= 25))); E[t] = an
    return E & byb & (Q.rolling(180, min_periods=42).median().to_numpy() * 6 >= 5e7)
def zs(x, E): x = pd.DataFrame(np.where(E, x, np.nan)); y = x.sub(x.mean(axis=1), axis=0).div(x.std(axis=1), axis=0).clip(-3, 3); y[x.notna().sum(axis=1) < 5] = np.nan; return y.to_numpy()
iv = (1 / (r.rolling(180, min_periods=42).std() * 2190 ** .5).clip(lower=.15)).to_numpy(); v90 = r.rolling(90, min_periods=42).std().clip(lower=.002); Fp = F.shift(6)
def senal(E, w=.5, L_=84):
    mp = L_ // 2; act = np.log1p(N.clip(lower=1).rolling(L_, min_periods=mp).mean() / N.clip(lower=1).rolling(180, min_periods=42).mean()); ef = (C - C.shift(L_)) / C.diff().abs().rolling(L_, min_periods=mp).sum(); of = ((2 * B - Q) / Q.clip(lower=1e-6)).clip(-1, 1); of = of.rolling(L_, min_periods=mp)
    return .35 * zs(ef * act, E) + .35 * zs(C.pct_change(L_, fill_method=None).clip(-.95, 3) / v90 * act, E) + .3 * zs(of.mean() / of.std().clip(lower=1e-4), E) + w * np.nan_to_num(zs(-Fp, E))
rn, fn = np.nan_to_num(r.to_numpy()), np.nan_to_num(F.to_numpy()) / 6
def tramo(S, ph, K_=6, H=12):
    W = np.zeros((T_, K)); lg, sc = [], []; w = np.zeros(K); g = np.zeros(T_); rot = np.zeros(T_); p = np.zeros(K)
    for t in range(T_):
        g[t] = p @ rn[t] - p @ fn[t]; p = p * (1 + rn[t])
        if t % 6 == ph:
            q = np.flatnonzero(np.isfinite(S[t]) & np.isfinite(iv[t])); w = np.zeros(K)
            if len(q) >= max(10, 2 * K_):
                o = q[np.argsort(S[t][q])]; top, bot = list(o[::-1]), list(o); nl = [x for x in top[:H] if x in lg][:K_]; nl += [x for x in top if x not in nl][:K_ - len(nl)]; ns = [x for x in bot[:H] if x in sc and x not in nl][:K_]; ns += [x for x in bot if x not in ns and x not in nl][:K_ - len(ns)]; lg, sc = nl, ns
                w[lg] = .5 * iv[t][lg] / iv[t][lg].sum(); w[sc] = -.5 * iv[t][sc] / iv[t][sc].sum()
            else: lg, sc = [], []
            rot[t] = np.abs(w - p).sum(); p = w
    return g, rot
def serie(S, K_=6, H=12):
    X = [tramo(S, ph, K_, H) for ph in range(6)]; return pd.Series(sum(x[0] for x in X) / 6, G).groupby(dg).sum(), pd.Series(sum(x[1] for x in X) / 6, G).groupby(dg).sum()
def sh(x): return round(float(x.mean() / x.std(ddof=1) * 365 ** .5), 2)
E = elig(); S = senal(E); g, rot = serie(S); su = pd.read_csv(R / "opus_cripto_20261222/SERIE_FC84_DESC.csv", index_col=0, parse_dates=True).iloc[:, 0]; ad = su.index; assert all(es[d] for d in ad)
def ms(x): return x.groupby(x.index.to_period("M")).sum()
def rr(x): m = ms(x); mj = m.sort_values().index[-3:]; return dict(dias=len(x), meses=len(m), anual=round(float(x.mean() * 36500), 1), sh=sh(x), sin3=sh(x[~x.index.to_period("M").isin(mj)]), por_anio={int(k): sh(v) for k, v in x.groupby(x.index.year)}, meses_pos=round(float((m > 0).mean()), 2), t_mensual=round(float(m.mean() / m.std() * len(m) ** .5), 2))
p = (g - .001 * rot).reindex(ad); OUT["FC84 bruto"], OUT["FC84 neto 20pb"] = rr(g.reindex(ad)), rr(p); OUT["corr con la serie original"] = float(p.corr(su)); OUT["FC84 40pb"] = sh((g - .002 * rot).reindex(ad))
g2, t2 = serie(senal(elig(-0))); OUT["FC84 sin salir antes de la baja"] = sh((g2 - .001 * t2).reindex(ad))
f = R / "cripto_prop_hyro_20261215/SERIES_DESC_REP.csv.gz"; bl = pd.read_csv(f, usecols=["bloque"]).bloque; cb = pd.read_csv(f, skiprows=set(bl.index[bl != "DESC"] + 1), parse_dates=["dt"]).set_index("dt"); cb.index = cb.index.tz_localize(None); j = ad.intersection(cb.index); assert all(es[d] for d in j); c, a = cb.taker[j], p[j]
OUT["COMBO"], OUT["COMBO bruto"] = rr(c), sh(cb.bruto[j]); mz = a / a.std() + c / c.std(); OUT["mezcla vol completa"] = rr(mz / mz.std() * .01); OUT["corr diaria"] = float(a.corr(c))
va, vc = (x.rolling(60, min_periods=20).std().shift(1) for x in (a, c)); q = va.notna() & vc.notna() & (va > 0); m2 = (a / va + c / vc)[q]; OUT["mezcla vol previa 60d"] = dict(rr(m2 / m2.std() * .01), combo_mismos_dias_vol_previa=sh((c / vc)[q]), combo_mismos_dias=sh(c[q])); OUT["mezcla 50/50 capital"] = sh(a + c)
n = len(j); I = (rg.integers(0, n, (4000, n // 20 + 1))[:, :, None] + np.arange(20)).reshape(4000, -1)[:, :n] % n; sr = lambda x: x[I].mean(1) / x[I].std(1) * 365 ** .5; zz = sr(mz.to_numpy()); cc = sr(c.to_numpy()); OUT["p mezcla no mejora"] = float((zz <= cc).mean()); OUT["mejora IC90"] = np.quantile(zz - cc, [.05, .5, .95]).round(2).tolist()
X = np.c_[np.ones(n), c]; be = np.linalg.lstsq(X, a, rcond=None)[0]; e = a - X @ be; OUT["alfa FC84 sobre COMBO"] = dict(anual=round(be[0] * 36500, 1), beta=round(be[1], 2), t=round(float(be[0] / (e @ e / (n - 2) * np.linalg.inv(X.T @ X)[0, 0]) ** .5), 2))
VV = {}
for w in (0, .5, 1.):
    for L_ in (42, 70, 84, 98, 126):
        g1, t1 = serie(senal(E, w, L_)); y = (g1 - .001 * t1)[j]; VV[f"w{w}_L{L_}"] = [sh(y), sh(y / y.std() + c / c.std())]
OUT["vecinos [solo, mezcla]"] = VV; OUT["vecinos media"] = np.mean(list(VV.values()), 0).round(2).tolist(); OUT["mezcla con FC84 a la mitad de ventaja"] = sh((a - a.mean() / 2) / a.std() + c / c.std()); OUT["ambas a la mitad"] = sh((a - a.mean() / 2) / a.std() + (c - c.mean() / 2) / c.std())
ib = []
for m in ("NQ", "ES", "YM", "RTY"): o = pd.read_csv(R / f"ath_plantillas_20261209/OPS_IBS10-{m}_DESC.csv.gz", parse_dates=["salida"]); ib.append(o.groupby(o.salida.dt.to_period("M")).R.sum())
OUT["corr mensual IBS10"] = float(ms(mz).corr(pd.concat(ib, axis=1).fillna(0).sum(axis=1).reindex(ms(mz).index).fillna(0)))
(A / "v_cripto.json").write_text(json.dumps(OUT, indent=1, default=float), encoding="utf-8"); [print(k, v) for k, v in OUT.items()]
for h in (10, 11, 12, 13, 14): g1, t1 = serie(S, 6, h); y = (g1 - .001 * t1)[j]; print("banda H", h, sh(y), sh(y / y.std() + c / c.std()))
for k in (5, 7, 8): g1, t1 = serie(S, k, 2 * k); y = (g1 - .001 * t1)[j]; print("K", k, sh(y), sh(y / y.std() + c / c.std()))
