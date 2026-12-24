"""M6: candidato swing. Placebo ajustado por elección (81 vecinos), placebo que conserva la tendencia, futuros con entrada 18:30, peor día/mes y BH sobre TODO lo mirado."""
import json, itertools, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from comun import *
from edgelab import costos
C = etf(); C = C[C.SHY.notna()]; idx = C.index; R = retornos(C); v20 = R.rolling(20, min_periods=10).std().clip(lower=1e-4); U = ["GLD", "TLT", "IEF", "LQD", "DBC"]; RR = R[U].fillna(0).to_numpy(); me = idx.year * 12 + idx.month; ok = idx >= "2008-01-01"
um = np.unique(me[ok]); pos = np.searchsorted(um, me); esc = (.0025 / v20[U].clip(lower=.001)).clip(upper=1).to_numpy() / len(U); rng = np.random.default_rng(9)
def partes(L, n, z): return (score(C, L)[U] > 0).to_numpy(), ((R[U].rolling(n, min_periods=n).sum() / (v20[U].shift(n) * n ** .5)) < -z).to_numpy()
def pnl(t, f, h):
    e = np.nan_to_num(esc) * (pd.DataFrame((f & t).astype(float)).rolling(h, min_periods=1).max().to_numpy() > 0); p = np.vstack([np.zeros((1, len(U))), e[:-1]]); d = (p * RR).sum(1) - np.abs(np.diff(p, axis=0, prepend=p[:1])).sum(1) * .00015
    m = np.bincount(pos[ok], d[ok], len(um)); return m.mean() / m.std(ddof=1) * 12 ** .5
G = {(L, n, z): partes(L, n, z) for L, n, z in itertools.product((63, 126, 252), (3, 5, 10), (.75, 1., 1.25))}; obs = {(k, h): pnl(*G[k], h) for k in G for h in (5, 10, 15)}
r0 = obs[((126, 5, 1.), 10)]; mx = max(obs.values()); A, Bm, D = [], [], []
for s in rng.integers(60, len(idx) - 60, 120):
    x = {(k, h): pnl(G[k][0], np.roll(G[k][1], s, 0), h) for k in G for h in (5, 10, 15)}; A.append(x[((126, 5, 1.), 10)]); Bm.append(np.mean(list(x.values()))); D.append(max(x.values()))
O = dict(regla=r0, placebo_conserva_tendencia=dict(media=np.mean(A), p=(1 + sum(a >= r0 for a in A)) / 121), promedio_81=dict(obs=np.mean(list(obs.values())), placebo=np.mean(Bm), p=(1 + sum(b >= np.mean(list(obs.values())) for b in Bm)) / 121), mejor_de_81=dict(obs=mx, placebo_mediana=np.median(D), p=(1 + sum(d >= mx for d in D)) / 121, p_regla_vs_mejor_azar=(1 + sum(d >= r0 for d in D)) / 121))
# futuros
S = pd.read_parquet(AQUI / "sesiones_desc.parquet"); S["t"] = pd.to_datetime(S.fecha.astype(str)); MAP = dict(ZN="IEF", ZB="TLT", GC="GLD", CL="DBC", HG="DBC"); t0, f0 = G[(126, 5, 1.)]; reg = pd.DataFrame(pd.DataFrame((f0 & t0).astype(float)).rolling(10, min_periods=1).max().to_numpy() > 0, idx, U); ten = pd.DataFrame(t0, idx, U)
def fut(est, giro=0, d1=0):
    """Entra 18:30 de la noche posterior al cierre que decide, sale 15:55; la noche intermedia (15:55→18:30) se cobra si sigue."""
    T, por, ops = [], {}, 0
    for s, e in MAP.items():
        x = S[(S.mercado == s) & S.atr.gt(0)].set_index("t"); k = idx.searchsorted(x.index, "left") - 1; d = (x.index - idx[np.maximum(k, 0)]).days; a = np.where((k >= 0) & (d <= 4), est[e].to_numpy()[np.maximum(k, 0)], False).astype(bool)
        if giro: a = np.roll(a, giro)
        off = (x.c_adj - x.p1555).round(6)                     # c_adj trae el ajuste de empalme; p1555 y p1830 son crudos de la misma sesión
        dia = (x.p1555 - x.p1830) / x.atr; prev = a & np.r_[False, a[:-1]] & x.contigua.to_numpy(); noche = (x.p1830 + off - (x.p1555 + off).shift(1)) / x.atr
        r = np.where(a, dia.fillna(0), 0) + np.where(prev, noche.fillna(0), 0); ent = a & ~prev | (a & x.empalme.to_numpy()); cc = costos.friccion_rt_puntos(s, "base") / x.atr; q = pd.Series(r - np.where(ent, cc, 0), x.index) / len(MAP); T.append(q); ops += int(ent.sum()); m = mensual(q); m = m[m.index >= "2010-01"]; por[s] = round(float(m.mean() / m.std() * 12 ** .5), 2)
    y = pd.concat(T, axis=1).fillna(0).sum(axis=1).sort_index(); y = y[y.index >= "2010-01"]; return y, por, ops
y, por, ops = fut(reg); m = mensual(y); z, _, _ = fut(ten); mz = mensual(z); sh = lambda a: float(a.mean() / a.std(ddof=1) * 12 ** .5); pl = [sh(mensual(fut(reg, int(g))[0])) for g in rng.integers(60, 2000, 100)]
i = rng.integers(0, len(m), (4000, len(m))); a, b = m.to_numpy()[i], mz.to_numpy()[i]; s2 = lambda a: a.mean(1) / a.std(1, ddof=1); B = pd.read_parquet(AQUI / "m2_mensual.parquet"); B.index = pd.PeriodIndex(B.index, freq="M")
O["futuros_1830"] = dict(resumen(m), sh22=sh(m[m.index >= "2022-01"]), R_mes=float(m.mean()), ops_mes=ops / len(m), por=por, peor_dia=float(y.min()), peor_mes=float(m.min()), mdd=float((y.cumsum() - y.cumsum().cummax()).min()), siempre=sh(mz), p_vs_siempre=float((s2(a) <= s2(b)).mean()), placebo=dict(media=np.mean(pl), p=(1 + sum(v >= sh(m) for v in pl)) / 101), corr_ibs10=float(m.corr(B.IBS10)), corr_canasta=float(m.corr(B.BASE_5_FAMILIAS)), dias_en_mercado=float((y != 0).mean()))
P = {}; 
for f in ("m1", "m2", "m3", "m5"): P |= {f + k: v["p"] for k, v in json.load(open(AQUI / f"{f}.json")).items() if isinstance(v, dict) and isinstance(v.get("p"), float) and "sharpe" in v}
P["fut1830"] = O["futuros_1830"]["p"]; q = dict(zip(P, bh_fdr(list(P.values()))[1])); O["bh_global"] = dict(n=len(P), regla=q["m5REGLA"], futuros=q["fut1830"], pasan_10=sum(v <= .1 for v in q.values()))
json.dump(O, open(AQUI / "m6.json", "w"), indent=1, default=float); print(json.dumps(O, indent=1, default=float))
