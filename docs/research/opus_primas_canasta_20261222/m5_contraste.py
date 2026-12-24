"""M5: contraste de lo que quedó. (a) retroceso en tendencia sin acciones, swing: vecinos, demora, costo doble, por activo, contra «siempre en tendencia» y contra la canasta;
(b) la misma regla en futuros con costo real; (c) FOMC en activos sin acciones cortado antes del anuncio."""
import json, itertools
import numpy as np, pandas as pd
from comun import *
from edgelab import costos, noticias
C = etf(); C = C[C.SHY.notna()]; idx = C.index; R = retornos(C); v20 = R.rolling(20, min_periods=10).std().clip(lower=1e-4); Rz = R.fillna(0); U = ["GLD", "TLT", "IEF", "LQD", "DBC"]; O, T = {}, {}; rng = np.random.default_rng(5)
B = pd.read_parquet(AQUI / "m2_mensual.parquet"); B.index = pd.PeriodIndex(B.index, freq="M")
def libro(L=126, n=5, z=1., h=10, u=U, siempre=False, demora=0):
    t = score(C, L)[u] > 0; zz = R[u].rolling(n, min_periods=n).sum() / (v20[u].shift(n) * n ** .5); on = t if siempre else ((zz < -z) & t).astype(float).rolling(h, min_periods=1).max() > 0
    return (on.astype(float) * (.0025 / v20[u].clip(lower=.001)).clip(upper=1) / len(u)).shift(1 + demora).fillna(0)
def m_(p, k=1., por=False):
    g = p * Rz[p.columns] - p.diff().abs().fillna(0) * .00015 * k; x = mensual(g.sum(axis=1)); x = x[x.index >= "2008-01"]; return (x, {c: round(float(mensual(g[c]).pipe(lambda y: y.mean() / y.std() * 12 ** .5)), 2) for c in g}) if por else x
S_ = lambda a: a.mean(-1) / a.std(-1, ddof=1) * 12 ** .5
def par(a, b): a, b = a.align(b, join="inner"); a, b = a.to_numpy(), b.to_numpy(); i = rng.integers(0, len(a), (4000, len(a))); return round(float(S_(a) - S_(b)), 3), round(float((S_(a[i]) <= S_(b[i])).mean()), 3)
def fila(k, x, **e): y = x[x.index >= "2022-01"]; O[k] = dict(resumen(x), sh22=round(float(S_(y.to_numpy())), 2), anual=round(float(x.mean() * 1200), 2), **e); T[k] = x
sie = m_(libro(siempre=True)); base, por = m_(libro(), por=True); fila("SIEMPRE_EN_TENDENCIA", sie); fila("REGLA", base, por=por, contra_siempre=par(base, sie), contra_canasta=par(base, B.BASE_5_FAMILIAS), corr_canasta=round(float(base.corr(B.BASE_5_FAMILIAS)), 2), corr_ibs10=round(float(base.corr(B.IBS10)), 2))
O["REGLA"]["anios"] = {str(k): round(float(v) * 100, 2) for k, v in base.groupby(base.index.year).sum().items()}; O["REGLA"]["tramos"] = {a: round(float(S_(base[(base.index >= a) & (base.index <= b)].to_numpy())), 2) for a, b in (("2008-01", "2013-12"), ("2014-01", "2019-12"), ("2020-01", "2026-09"))}
fila("DEMORA_1", m_(libro(demora=1))); fila("COSTO_X2", m_(libro(), 2)); fila("COSTO_X4", m_(libro(), 4))
for L, n, z, h in itertools.product((63, 126, 252), (3, 5, 10), (.75, 1., 1.25), (5, 10, 15)):
    if (L, n, z, h) != (126, 5, 1., 10): fila(f"V|L{L}|n{n}|z{z}|h{h}", m_(libro(L, n, z, h)))
mix = (B.BASE_5_FAMILIAS / B.BASE_5_FAMILIAS.std() + base / base.std()) / 2; fila("CANASTA+REGLA", mix, contra_canasta=par(mix, B.BASE_5_FAMILIAS))
# (b) futuros: decide con el cierre del ETF y compra ZN ZB GC HG CL de 18:30 de la noche siguiente; tenencia por sesiones contiguas, cambio de contrato excluido
S = pd.read_parquet(AQUI / "sesiones_desc.parquet"); S["t"] = pd.to_datetime(S.fecha.astype(str)); par_ = dict(ZN="IEF", ZB="TLT", GC="GLD", CL="DBC", HG="DBC")
def futuros(z=1., h=10, siempre=False):
    tot = []; ops = 0
    for s, e in par_.items():
        x = S[S.mercado == s].set_index("t"); w = libro(z=z, h=h, siempre=siempre, u=[e])[e] > 0; on = w.shift(-1).fillna(False).astype(bool); k = idx.searchsorted(x.index, "left") - 1; d = (x.index - idx[np.maximum(k, 0)]).days; a = np.where((k >= 0) & (d <= 4), on.to_numpy()[np.maximum(k, 0)], False).astype(bool)
        off = x.c_adj - x.c_adj.shift(1); r = off.where(x.contigua) / x.atr; c = costos.friccion_rt_puntos(s, "base") / x.atr; ent = a & ~np.r_[False, a[:-1]]; ops += ent.sum(); ro = a & x.empalme.to_numpy()
        tot.append(((r.fillna(0) * a) - c.fillna(0) * (ent | ro)) / len(par_))
    y = pd.concat(tot, axis=1).fillna(0).sum(axis=1); y = mensual(y); y = y[y.index >= "2010-01"]; return y, ops / len(y)
for k, a in dict(FUT_REGLA={}, FUT_z125=dict(z=1.25), FUT_h15=dict(h=15), FUT_h5=dict(h=5), FUT_SIEMPRE=dict(siempre=True)).items(): y, o = futuros(**a); fila(k, y, ops_mes=round(float(o), 2)); O[k]["R_mes"] = round(float(y.mean()), 3)
# (c) FOMC sin acciones
S = S[S.contigua & ~S.empalme & S.atr.gt(0)].copy(); n = noticias.cargar(); f = set(n[n.evento.eq("FOMC_DECISION")].ts_utc.dt.tz_convert("America/New_York").dt.strftime("%Y%m%d").astype(int))
for (cn, cl), (vn, (a, b)) in itertools.product(dict(METALES=["GC", "SI", "HG"], ENERGIA=["CL"], BONOS=["ZN", "ZB"], SIN_ACCIONES=["GC", "SI", "HG", "CL", "ZN", "ZB"], INDUSTRIALES=["SI", "HG", "CL"]).items(), dict(HASTA_1355=("1830", "1355"), DIA_1355=("0820", "1355"), DESPUES=("1355", "1555")).items()):
    x = S[S.mercado.isin(cl)].copy(); x["g"] = (x["p" + b] - x["p" + a]) / x.atr; x["c"] = x.mercado.map({s: costos.friccion_rt_puntos("MGC" if s == "GC" else s, "base") for s in cl}) / x.atr; x = x[x.g.notna()]; e = x.fecha.isin(f); D = x.groupby("fecha").g.mean(); de = D[D.index.isin(f)]; pl = [D.sample(len(de), random_state=i).mean() for i in range(400)]
    q = x[e]; m = ((q.g - q.c) / len(cl)).groupby(q.fecha // 100).sum().reindex(np.unique(x.fecha // 100), fill_value=0); m.index = pd.PeriodIndex(m.index.astype(str), freq="M"); fila(f"FOMC|{cn}|{vn}", m, ops=len(q), dias_mes=round(q.fecha.nunique() / len(m), 2), bruto=round(q.g.mean(), 3), neto=round((q.g - q.c).mean(), 3), p_placebo=round((1 + sum(v >= de.mean() for v in pl)) / 401, 3), por_={s: round(float((y.g - y.c).mean()), 3) for s, y in q.groupby("mercado")})
json.dump(O, open(AQUI / "m5.json", "w"), indent=0, default=float); d = pd.DataFrame(O).T; pd.set_option("display.width", 250, "display.max_colwidth", 90)
v = d[d.index.str.startswith("V|")]; print("vecinos", len(v), v[["sharpe", "sh22", "no3"]].astype(float).describe().round(2).to_string()); print(json.dumps(O["REGLA"], default=float)); print(d[~d.index.str.startswith("V|")][["meses", "sharpe", "p", "no3", "sh22", "anual", "ops", "dias_mes", "bruto", "neto", "p_placebo", "por_", "ops_mes", "R_mes", "contra_canasta"]].to_string())
