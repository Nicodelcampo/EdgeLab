"""Verificador: reimplementacion propia de RETROCESO_EN_TENDENCIA en futuros 18:30 (cand. 2) + nulo de seleccion del cand. 3. K68: empalme cobra otra vuelta y usa el ajuste."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.holdout import a5_bloque
A = Path(__file__).parent; rg = np.random.default_rng(5); OUT = {}
def etf(s):
    d = pd.read_parquet(f"E:/EdgeLab-rev1206/data/fabrica_primas_prop/{s}.parquet", columns=["c"]).c; d.index = pd.to_datetime(d.index).tz_localize(None).normalize()
    return d[[a5_bloque(int(i.strftime("%Y%m%d"))) == "DESC" for i in d.index]]
C = pd.DataFrame({s: etf(s) for s in ("GLD", "TLT", "IEF", "DBC", "SHY")}).sort_index(); C = C[C.SHY.notna()]; ix = C.index
b = pd.read_parquet("E:/EdgeLab-rev1206/data/m1nt8/cboe_volatility_daily.parquet", columns=["risk_free_dtb3_prev"]).iloc[:, 0]; b.index = pd.to_datetime(b.index).tz_localize(None).normalize(); b = b[[a5_bloque(int(i.strftime("%Y%m%d"))) == "DESC" for i in b.index]]
salto = np.r_[True, np.diff(ix.values).astype("timedelta64[D]").astype(int) > 5]; r = C.pct_change(fill_method=None).clip(-.2, .2); r[salto] = np.nan; r = r.sub((b.reindex(ix).ffill().fillna(0) / 25200).clip(lower=0), axis=0); v = r.rolling(20, min_periods=10).std().clip(lower=1e-4)
def tend(L): k = ix.searchsorted(ix - pd.Timedelta(days=round(L * 365.25 / 252)), side="right") - 1; X = C.to_numpy(); q = X / np.where((k >= 0)[:, None], X[np.maximum(k, 0)], np.nan) - 1; return pd.DataFrame(q - q[:, [4]], ix, C.columns) > 0
def ev(n, z): return r.rolling(n, min_periods=n).sum() / (v.shift(n) * n ** .5) < -z
MP = dict(ZN="IEF", ZB="TLT", GC="GLD", CL="DBC", HG="DBC"); F = {}
for s in MP:
    z = np.load(A / "_c" / f"{s}.npz"); o = z["o"].astype(float); f = lambda h: np.where(np.isfinite(o[:, h]), o[:, h], np.where(np.isfinite(o[:, h + 1]), o[:, h + 1], o[:, h + 2])); hh, ll = pd.DataFrame(z["h"][:, 186:263]).max(axis=1), pd.DataFrame(z["l"][:, 186:263]).min(axis=1)
    x = pd.DataFrame(dict(a=f(6), c=f(263), adj=z["adj"], con=z["contigua"], emp=z["empalme"]), index=pd.to_datetime(z["ses"].astype(str))); x["u"] = (hh - ll).where(hh > ll).rolling(20, min_periods=10).mean().shift(1).to_numpy(); F[s] = x[x.u > 0]
def libro(est, modo="orig", solo=None, mult=1.):
    """est: DataFrame bool por rueda ETF. orig: igual al candidato; honesto: si el estado se renueva justo al cierre de hoy, a las 15:55 ya se salio y se reentra 18:30."""
    P, por, no = [], {}, 0
    for s, e in MP.items():
        if solo and s not in solo: continue
        x = F[s]; k = ix.searchsorted(x.index, "left") - 1; ok = (k >= 0) & ((x.index - ix[np.maximum(k, 0)]).days <= 4); a = ok & est[0][e].to_numpy()[np.maximum(k, 0)]; ant = ok & est[1][e].to_numpy()[np.maximum(k, 0)]      # ant: lo que se sabia una rueda antes para esta misma sesion
        of = (x.adj - x.c).round(6); dia = ((x.c - x.a) / x.u).fillna(0).to_numpy(); sig = a & np.r_[False, a[:-1]] & x.con.to_numpy(); 
        if modo == "honesto": sig &= ant
        noche = ((x.a + of - (x.c + of).shift(1)) / x.u).fillna(0).to_numpy(); ent = a & (~sig | x.emp.to_numpy()); y = np.where(a, dia, 0) + np.where(sig, noche, 0); br = pd.Series(y, x.index); y = y - ent * mult * (costos.friccion_rt_puntos(s) / x.u).to_numpy(); no += ent.sum()
        P.append(pd.DataFrame({s: y / 5, s + "_b": br / 5}, index=x.index)); 
    X = pd.concat(P, axis=1).fillna(0).sort_index(); X = X[X.index >= "2010-01"]; n = X[[c for c in X if "_b" not in c]].sum(axis=1); bb = X[[c for c in X if "_b" in c]].sum(axis=1); g = lambda q: q.groupby(q.index.year * 100 + q.index.month).sum()
    return g(n), g(bb), no, {c: sh(g(X[c])) for c in X if "_b" not in c}
def sh(m): return round(float(m.mean() / m.std(ddof=1) * 12 ** .5), 3)
def est(L=126, n=5, z=1., h=10, T=None, E=None):
    T = tend(L) if T is None else T; E = ev(n, z) if E is None else E; q = (E & T).astype(float); return q.rolling(h, min_periods=1).max() > 0, (q.shift(1).rolling(h - 1, min_periods=1).max() > 0)
def rr(m, bb=None, no=0): B = m.to_numpy()[rg.integers(0, len(m), (4000, len(m)))].mean(1); return dict(meses=len(m), neto=round(m.mean(), 3), bruto=None if bb is None else round(bb.mean(), 3), sh=sh(m), sin3=sh(np.sort(m)[:-3]), sh22=sh(m[m.index > 202200]), sh_pre22=sh(m[m.index < 202200]), p=float((B <= 0).mean()), ops_mes=round(no / len(m), 2), anios=f"{(m.groupby(m.index // 100).sum() > 0).sum()}/{m.index.to_series().floordiv(100).nunique()}")
T0, E0 = tend(126), ev(5, 1.); S = est(T=T0, E=E0); m0, b0, n0, por = libro(S); OUT["candidato"] = rr(m0, b0, n0); OUT["por"] = por; mh, bh, nh, _ = libro(S, "honesto"); OUT["sin mirar el cierre de 16:00 para la noche"] = rr(mh, bh, nh)
OUT["por_anio"] = {int(k): round(float(q), 2) for k, q in m0.groupby(m0.index // 100).sum().items()}
OUT["costo x2"] = rr(libro(S, mult=2)[0]); mt, bt, nt, _ = libro((T0, T0)); OUT["siempre en tendencia"] = rr(mt, bt, nt); un = pd.DataFrame(True, ix, C.columns); mu, bu, nu, _ = libro((un, un)); OUT["comprado siempre"] = rr(mu, bu, nu)
j = rg.integers(0, len(m0), (4000, len(m0))); s2 = lambda q: q.to_numpy()[j].mean(1) / q.to_numpy()[j].std(1); OUT["p_no_supera_tendencia"], OUT["p_no_supera_comprado"] = float((s2(m0) <= s2(mt)).mean()), float((s2(m0) <= s2(mu)).mean())
X = np.c_[np.ones(len(mt)), mt.to_numpy()]; be, *_ = np.linalg.lstsq(X, m0.to_numpy(), rcond=None); e = m0.to_numpy() - X @ be; se = (e @ e / (len(e) - 2) * np.linalg.inv(X.T @ X)[0, 0]) ** .5; OUT["alfa sobre siempre en tendencia"] = dict(R_mes=round(be[0], 3), beta=round(be[1], 2), t=round(be[0] / se, 2), t_ingenuo=round(m0.mean() / m0.std() * len(m0) ** .5, 2))
V = {}
for L in (63, 126, 252):
    for n in (3, 5, 10):
        for z in (.75, 1., 1.25): V[f"{L}/{n}/{z}"] = sh(libro(est(L, n, z))[0])
OUT["vecinos27"] = dict(media=np.mean(list(V.values())), min=min(V.values()), max=max(V.values()), positivos=sum(q > 0 for q in V.values()), supera_tend=sum(q > sh(mt) for q in V.values())); OUT["vecinos_det"] = V
OUT["hold"] = {h: sh(libro(est(h=h, T=T0, E=E0))[0]) for h in (5, 15, 20)}
pl = []
for q in rg.integers(40, len(ix) - 40, 300): w = pd.DataFrame(np.roll(E0.to_numpy(), int(q), 0), ix, C.columns); m = libro(est(T=T0, E=w))[0]; pl.append((sh(m), m.mean()))
pl = np.array(pl); OUT["placebo conserva tendencia, corre retrocesos"] = dict(media=pl.mean(0).round(3).tolist(), p_sh=float((1 + (pl[:, 0] >= sh(m0)).sum()) / 301), p_R=float((1 + (pl[:, 1] >= m0.mean()).sum()) / 301))
OUT["tras suba"] = rr(libro(est(T=T0, E=r.rolling(5).sum() / (v.shift(5) * 5 ** .5) > 1))[0])
(A / "v_retro.json").write_text(json.dumps(OUT, indent=1, default=float), encoding="utf-8"); [print(q, w) for q, w in OUT.items()]
