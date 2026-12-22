"""M1: la prima concentrada en pocas sesiones. Largo intradía cuando la familia está activa Y pasa algo (caída previa, dato, volatilidad)."""
import json, itertools
import numpy as np, pandas as pd
from comun import *
from edgelab import costos, noticias
from edgelab.sdk.senales import MICRO
S = pd.read_parquet(AQUI / "sesiones_desc.parquet"); S = S[S.mercado.ne("YM")].copy()
C = etf().dropna(subset=["SHY"]); e21, e63, e126 = (score(C, n) for n in (21, 63, 126)); sc = .5 * e21 + .5 * e63
ratio = C.HYG / C.LQD; on = (ratio > ratio.rolling(63, min_periods=30).mean()).where(ratio.notna().rolling(63, min_periods=30).sum() >= 30)
dm = e126[["SPY", "QQQ", "EFA", "EEM", "GLD", "TLT"]]; rk = dm.rank(axis=1, ascending=False); held = ((rk <= 2) & (dm > 0)).astype(float).where(dm.notna())
def vispera(x, f):
    t = pd.to_datetime(f.astype(str), format="%Y%m%d").to_numpy(); k = np.searchsorted(x.index.to_numpy(), t, "left") - 1; ok = k >= 0; k = np.maximum(k, 0)
    d = (t - x.index.to_numpy()[k]) / np.timedelta64(1, "D"); return np.where(ok & (d <= 4), x.to_numpy(float)[k], np.nan)
MES = {"GC": (8, 12, 1), "SI": (8, 12, 1), "CL": (2, 3, 4, 5)}
FAM = {"BMOM": {m: (sc[e] > 0).astype(float).where(sc[e].notna()) for m, e in dict(ZN="IEF", ZB="TLT", GC="GLD", SI="GLD", HG="DBC", CL="DBC").items()},
       "DUAL": {m: held[e] for m, e in dict(ES="SPY", NQ="QQQ", GC="GLD", ZB="TLT").items()},
       "CRED": {"ES": on.astype(float).where(on.notna()), "RTY": on.astype(float).where(on.notna()), "ZN": 1 - on.astype(float).where(on.notna()), "ZB": 1 - on.astype(float).where(on.notna())}, "ESTAC": MES}
n = noticias.cargar(); n["f"] = n.ts_utc.dt.tz_convert("America/New_York").dt.strftime("%Y%m%d").astype(int)
FUERTE = set(n[n.evento.isin(["CPI", "NFP_EMPLOYMENT_SITUATION", "FOMC_DECISION"])].f); DATO = FUERTE | set(n[n.evento.isin(["PPI", "RETAIL_SALES", "PCE_PERSONAL_INCOME_OUTLAYS", "GDP_RELEASE", "GDP_ADVANCE", "ISM_MANUFACTURING_PMI", "ISM_SERVICES_PMI"])].f)
P = []
for s, x in S.groupby("mercado", sort=False):
    x = x.reset_index(drop=True); c = x.c_adj; con = x.contigua; limpia = con & ~x.empalme & ~x.empalme.shift(1, fill_value=False)
    r = (c - c.shift(1)).where(con) / x.atr; r1 = r.shift(1).where(con); r2 = r.shift(2).where(con & con.shift(1, fill_value=False))
    v = (x.atr / c); q = v.rolling(250, min_periods=100).rank(pct=True)
    cond = dict(TODAS=limpia, CAIDA05=r1 <= -.5, CAIDA10=r1 <= -1, DOS_BAJAS=(r1 < 0) & (r2 < 0), SUBE05=r1 >= .5, DATO=x.fecha.isin(DATO), FUERTE=x.fecha.isin(FUERTE), SIN_DATO=~x.fecha.isin(DATO), VOL_ALTA=q >= .67)
    x = pd.concat([x, pd.DataFrame({"k_" + k: a.fillna(False).astype(bool) for k, a in cond.items()})], axis=1)
    for f, m in FAM.items():
        if s in m: x["f_" + f] = np.isin(x.fecha // 100 % 100, m[s]).astype(float) if f == "ESTAC" else vispera(m[s], x.fecha.to_numpy())
    P.append(x[limpia & x.atr.gt(0)])
X = pd.concat(P, ignore_index=True); COND = [k for k in X if k.startswith("k_")]
VENT = dict(SESION=("1830", "1555"), NOCHE=("1830", "0820"), LON_NY=("0300", "1555"), DIA=("0820", "1555"), RTH=("0930", "1555"), TARDE=("1200", "1555"))
cost = {s: costos.friccion_rt_puntos(MICRO.get(s, s), "base") for s in X.mercado.unique()}
extra = X.mercado.eq("GC") * .06          # media horquilla extra de MGC a las 18:30 (costo_1805_multiactivo)
R = {}; T = {}; rng = np.random.default_rng(7)
for f in FAM:
    A = X[X["f_" + f].notna()]; fechas = np.sort(A.fecha.unique()); nm = A.mercado.nunique(); meses = np.unique(fechas // 100); ns = A.groupby("fecha").mercado.nunique()
    corr = rng.integers(20, len(fechas) - 20, 200); pos = np.searchsorted(fechas, A.fecha.to_numpy()); cod = pd.factorize(A.mercado)[0]
    G = np.full((len(fechas), nm), np.nan); G[pos, cod] = A["f_" + f]
    for k, (w, (a, b)) in itertools.product(COND, VENT.items()):
        g = ((A["p" + b] - A["p" + a]) / A.atr).to_numpy(); co = ((A.mercado.map(cost) + (extra.loc[A.index] if a == "1830" else 0)) / A.atr).to_numpy(); ok = np.isfinite(g) & A[k].to_numpy(); s1 = A["f_" + f].to_numpy() > 0; e = ok & s1
        if e.sum() < 60: continue
        net = g - co; m = pd.Series(net[e] / nm).groupby(A.fecha.to_numpy()[e] // 100).sum().reindex(meses, fill_value=0); m.index = pd.PeriodIndex(m.index.astype(str), freq="M")
        pl = [np.mean(g[ok & (np.roll(G, z, 0)[pos, cod] > 0)]) for z in corr]; m22 = m[m.index >= "2022-01"]
        id_ = f"{f}|{k[2:]}|{w}"; T[id_] = m
        R[id_] = dict(ops=int(e.sum()), dias_mes=round(len(np.unique(A.fecha.to_numpy()[e])) / len(meses), 2), bruto=round(float(g[e].mean()), 4), costo=round(float(co[e].mean()), 4), neto=round(float(net[e].mean()), 4),
            sin_senal=round(float(g[ok & ~s1].mean()), 4) if (ok & ~s1).any() else None, **resumen(m), sh22=round(float(m22.mean() / m22.std() * 12 ** .5), 2), p_placebo=round((1 + sum(v >= g[e].mean() for v in pl)) / 201, 3),
            por={s: round(float(net[e & (A.mercado == s).to_numpy()].mean()), 3) for s in A.mercado.unique() if (e & (A.mercado == s).to_numpy()).any()})
q = bh_fdr([r["p"] for r in R.values()])[1]
for r, v in zip(R.values(), q): r["q"] = round(v, 3)
json.dump(R, open(AQUI / "m1.json", "w"), indent=0); pd.DataFrame(T).to_parquet(AQUI / "m1_mensual.parquet")
d = pd.DataFrame(R).T; pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 70)
print(len(d), "netos>0:", (d.neto > 0).sum(), "p<.05:", (d.p < .05).sum(), "q min", d.q.min())
d[["fam", "cond", "vent"]] = [i.split("|") for i in d.index]
print(d.pivot_table(index=["fam", "cond"], columns="vent", values="bruto", aggfunc="first").astype(float).round(3)); print(d.pivot_table(index=["fam", "cond"], columns="vent", values="neto", aggfunc="first").astype(float).round(3))
print(d.sort_values("sharpe", ascending=False)[["ops", "dias_mes", "bruto", "costo", "neto", "sin_senal", "sharpe", "no3", "sh22", "p", "q", "p_placebo", "por"]].head(22).to_string())
