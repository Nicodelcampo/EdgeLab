"""M3: comprar sólo tras un retroceso de 5 ruedas dentro de una tendencia sana (swing en ETF e intradía en futuros). M4: todos los activos en CPI/NFP/FOMC."""
import json, itertools
import numpy as np, pandas as pd
from comun import *
from edgelab import costos, noticias
from edgelab.sdk.senales import MICRO
C = etf(); C = C[C.SHY.notna()]; idx = C.index; con = pd.Series(contigua(idx), idx); R = retornos(C); v20 = R.rolling(20, min_periods=10).std().clip(lower=1e-4)
z5 = R.rolling(5, min_periods=5).sum() / (v20.shift(5) * 5 ** .5); mom = .5 * score(C, 21) + .5 * score(C, 63); m126 = score(C, 126); Rz = R.fillna(0)
UNI = dict(TODO=["SPY", "QQQ", "EFA", "EEM", "GLD", "TLT", "IEF", "HYG", "LQD", "DBC"], SIN_ACCIONES=["GLD", "TLT", "IEF", "LQD", "DBC"], ACCIONES=["SPY", "QQQ", "EFA", "EEM", "HYG"])
TEN = dict(R126=m126 > 0, SIN_FILTRO=m126.notna(), BAJISTA=(m126 <= 0) & m126.notna()); T, O = {}, {}
rng = np.random.default_rng(11); giros = rng.integers(60, len(idx) - 60, 200)
def libro(on, u): return on[u].astype(float) * (.0025 / v20[u].clip(lower=.001)).clip(upper=1) / len(u)       # riesgo igual por activo: 0,25 % diario
def medir(w, u):
    p = w.shift(1).fillna(0); g = (p * Rz[u]).sum(axis=1); c = p.diff().abs().fillna(0).sum(axis=1) * .00015; m = mensual(g - c); m = m[m.index >= "2008-01"]; d = float((p.sum(axis=1) > 0).mean())
    G = p.to_numpy(); RR = Rz[u].to_numpy(); s = g.mean() / max(p.sum(axis=1).mean(), 1e-9); pl = [(np.roll(G, z, 0) * RR).sum() / G.sum() for z in giros]
    m22 = m[m.index >= "2022-01"]; en = ((p > 0) & (p.shift(1) == 0)).sum().sum(); return m, dict(resumen(m), sh22=round(float(m22.mean() / m22.std() * 12 ** .5), 2), dias_act=round(d, 2), ops_mes=round(en / len(m), 1), bruto_pb_dia=round(s * 1e4, 2), costo_pb_dia=round(float(c.sum() / p.sum().sum() * 1e4), 2), pasivo_pb_dia=round(float(np.mean(pl)) * 1e4, 2), p_placebo=round((1 + sum(x >= s for x in pl)) / 201, 3))
for (un, u), (tn, t), thr, h in itertools.product(UNI.items(), TEN.items(), (.5, 1., 1.5), (1, 3, 5, 10)):
    ev = (z5[u] < -thr) & t[u]; on = ev.astype(float).rolling(h, min_periods=1).max() > 0; k = f"SWING|{un}|{tn}|z{thr}|h{h}"; T[k], O[k] = medir(libro(on, u), u)
for un, u in UNI.items():
    k = f"SWING|{un}|R126|SIEMPRE|"; T[k], O[k] = medir(libro(TEN["R126"], u), u); on = ((z5[u] > 1) & TEN["R126"][u]).astype(float).rolling(5, min_periods=1).max() > 0; k = f"SWING|{un}|R126|ESPEJO_z1|h5"; T[k], O[k] = medir(libro(on, u), u)
# intradía en futuros con el estado de la víspera
S = pd.read_parquet(AQUI / "sesiones_desc.parquet"); S = S[S.contigua & ~S.empalme & ~S.groupby("mercado").empalme.shift(1).fillna(False).astype(bool) & S.atr.gt(0)].reset_index(drop=True)
ETFm = dict(ZN="IEF", ZB="TLT", GC="GLD", SI="GLD", HG="DBC", CL="DBC", ES="SPY", NQ="QQQ", RTY="SPY", YM="SPY"); t = pd.to_datetime(S.fecha.astype(str)).to_numpy(); k = idx.searchsorted(t, "left") - 1; fresco = (k >= 0) & ((t - idx.to_numpy()[np.maximum(k, 0)]) / np.timedelta64(1, "D") <= 4)
col = S.mercado.map(ETFm).map({s: i for i, s in enumerate(C.columns)}).to_numpy(); zz = np.where(fresco, z5.to_numpy()[k, col], np.nan); mm = np.where(fresco, m126.to_numpy()[k, col], np.nan)
cost = S.mercado.map({s: costos.friccion_rt_puntos(MICRO.get(s, s), "base") for s in ETFm}).to_numpy(); ex = np.where(S.mercado.eq("GC"), .06, 0)
CL = dict(BONOS=["ZN", "ZB"], METALES=["GC", "SI", "HG"], ENERGIA=["CL"], ACCIONES=["ES", "NQ", "RTY", "YM"], SIN_ACCIONES=["ZN", "ZB", "GC", "SI", "HG", "CL"], TODO=list(ETFm)); VENT = dict(SESION=("1830", "1555"), NOCHE=("1830", "0820"), DIA=("0820", "1555"))
def intr(e, base, cl, vent, stop=None):
    a, b = VENT[vent]; pa, pb = S["p" + a].to_numpy(), S["p" + b].to_numpy(); u = S.atr.to_numpy() * (stop or 1); g = (pb - pa) / u
    if stop and vent != "NOCHE": lo = S["lo" + a].to_numpy(); g = np.where(lo <= pa - u, -1.0, g)
    ok = np.isfinite(g) & S.mercado.isin(CL[cl]).to_numpy(); co = (cost + (ex if a == "1830" else 0)) / u; e = e & ok; q = base & ok & ~e
    if e.sum() < 50: return None
    fe = S.fecha.to_numpy(); me = np.unique(fe[ok] // 100); m = pd.Series((g - co)[e] / len(CL[cl])).groupby(fe[e] // 100).sum().reindex(me, fill_value=0); m.index = pd.PeriodIndex(m.index.astype(str), freq="M"); dias = np.unique(fe[ok]); D = pd.DataFrame(dict(g=g[ok], e=e[ok], b=(base & ok)[ok], f=np.searchsorted(dias, fe[ok]), s=pd.factorize(S.mercado[ok])[0]))
    M_ = np.zeros((len(dias), D.s.max() + 1), bool); M_[D.f, D.s] = D.e; obs = D.g[D.e].mean(); pl = [np.nanmean(D.g.to_numpy()[np.roll(M_, z, 0)[D.f, D.s]]) for z in rng.integers(5, len(dias) - 5, 200)]; m22 = m[m.index >= "2022-01"]
    return m, dict(ops=int(e.sum()), dias_mes=round(len(np.unique(fe[e])) / len(me), 2), bruto=round(float(g[e].mean()), 4), costo=round(float(co[e].mean()), 4), neto=round(float((g - co)[e].mean()), 4), sin_senal=round(float(g[q].mean()), 4), **resumen(m), sh22=round(float(m22.mean() / m22.std() * 12 ** .5), 2), p_placebo=round((1 + sum(x >= obs for x in pl)) / 201, 3), por={s: round(float((g - co)[e & (S.mercado == s).to_numpy()].mean()), 3) for s in CL[cl] if (e & (S.mercado == s).to_numpy()).any()})
for cl, v, thr in itertools.product(CL, VENT, (.5, 1., 1.5)):
    x = intr((zz < -thr) & (mm > 0), np.isfinite(zz) & (mm > 0), cl, v)
    if x: T[f"RETRO|{cl}|{v}|z{thr}"], O[f"RETRO|{cl}|{v}|z{thr}"] = x
n = noticias.cargar(); n["f"] = n.ts_utc.dt.tz_convert("America/New_York").dt.strftime("%Y%m%d").astype(int); EV = {e: set(n[n.evento.eq(e)].f) for e in ("CPI", "NFP_EMPLOYMENT_SITUATION", "FOMC_DECISION")}; EV["LOS_3"] = set().union(*EV.values())
todos = np.ones(len(S), bool)
for cl, v, (en, f), st in itertools.product(CL, VENT, EV.items(), (None, 1.5)):
    if st and v == "NOCHE": continue
    x = intr(S.fecha.isin(f).to_numpy(), todos, cl, v, st)
    if x: j = f"DATO|{cl}|{v}|{en}" + ("|S15" if st else ""); T[j], O[j] = x
q = bh_fdr([r["p"] for r in O.values()])[1]
for r, x in zip(O.values(), q): r["q"] = round(x, 3)
json.dump(O, open(AQUI / "m3.json", "w"), indent=0, default=float); pd.DataFrame(T).pipe(lambda d: d.set_axis(d.index.astype(str))).to_parquet(AQUI / "m3_mensual.parquet"); pd.set_option("display.width", 260, "display.max_colwidth", 110)
d = pd.DataFrame(O).T; print(len(d), "q<=.1:", (d.q <= .1).sum())
for a, cols, by in (("SWING", ["meses", "sharpe", "p", "q", "no3", "sh22", "dias_act", "ops_mes", "bruto_pb_dia", "costo_pb_dia", "pasivo_pb_dia", "p_placebo"], None), ("RETRO", ["ops", "dias_mes", "bruto", "costo", "neto", "sin_senal", "sharpe", "sh22", "p", "q", "p_placebo"], None), ("DATO", ["ops", "dias_mes", "bruto", "costo", "neto", "sin_senal", "sharpe", "no3", "sh22", "p", "q", "p_placebo", "por"], 22)):
    x = d[d.index.str.startswith(a)][cols]; x = x.sort_values("sharpe", ascending=False) if a != "SWING" else x; print(x.head(by or 200).to_string())
