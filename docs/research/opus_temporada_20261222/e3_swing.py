"""E3: la semana swing. Regla madre contra calendario propio, relativo a EE.UU., estado previo; réplica interna 2006-2015 con diarios Yahoo (sólo DESC) y días de la semana en futuros US 2006-2015."""
import json, numpy as np, pandas as pd, pyarrow.parquet as pq
from comun import *
out = {}; LOC = dict(DEUIDXEUR=(540, 1050), FRAIDXEUR=(540, 1050), JPNIDXJPY=(540, 900), AUSIDXAUD=(600, 960), GBRIDXGBP=(480, 990), HKGIDXHKD=(570, 960), USA30IDXUSD=(570, 960))
def t2(a, b): a, b = a[np.isfinite(a)], b[np.isfinite(b)]; return round(float((a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b))), 2) if min(len(a), len(b)) > 5 else None
def semanas(ses, o, c, atr, sp):
    """Primera sesión lun/mar -> última jue/vie de la misma semana DESC; o = entrada, c = salida."""
    t = pd.to_datetime(ses.astype(str)); X = pd.DataFrame(dict(ses=ses, wd=t.weekday, lu=t - pd.to_timedelta(t.weekday, unit="D"), o=o, c=c, atr=atr, sp=sp)).dropna(subset=["o", "c", "atr"]); X["mom"] = (X.c.shift(1) - X.c.shift(11)) / X.atr; X["ant"] = X.ses.shift(11); X.loc[(pd.to_datetime(X.ses.astype(str)) - pd.to_datetime(X.ant.fillna(20000101).astype(int).astype(str))).dt.days > 20, "mom"] = np.nan
    g = X.groupby("lu"); r = pd.DataFrame(dict(ses=g.ses.first(), a=g.wd.first(), b=g.wd.last(), n=g.ses.size(), bruto=(g.c.last() - g.o.first()) / g.atr.first(), costo=(g.sp.first() / g.atr.first()), pct=np.log(g.c.last() / g.o.first()), mom=g.mom.first())); r = r[(r.a <= 1) & (r.b >= 3) & (r.n >= 3)]; r["neto"] = r.bruto - r.costo; r["dq"] = dias_q(r.ses); return r
W = {}
for s, (a, b) in LOC.items():
    M = Mk(s, 1); W[s] = semanas(M.ses, M.P["o"][a].to_numpy(), M.P["c"][b - 30].to_numpy(), M.atr, M.P["sp"][a].to_numpy())
def fila(r, w, col="neto"): a, b = r[col][w].to_numpy(), r[col][~w].to_numpy(); return dict(n=int(w.sum()), dentro=round(a.mean(), 3), fuera=round(b.mean(), 3), t_nivel=round(t_(a), 2), t_dif=t2(a, b))
for s, r in W.items():
    q = r.dq; mes = r.ses // 100 % 100; us = (q >= 10) & (q <= 45); V = dict(madre_10_45=us, sem_10_24=(q >= 10) & (q <= 24), sem_25_45=(q >= 25) & (q <= 45), post_46_80=(q >= 46) & (q <= 80)); V["propio_AUS_feb_ago"] = mes.isin([2, 8]); V["banqueros_AUS_may_nov"] = mes.isin([5, 11]) & (q <= 45); V["anual_EU_15feb_mar"] = ((r.ses // 100 % 100 == 3) | ((mes == 2) & (r.ses % 100 >= 15))) & (q >= 45) & (q <= 80); V["trim1"] = us & mes.isin([1, 2]); V["trim2"] = us & mes.isin([4, 5]); V["trim3"] = us & mes.isin([7, 8]); V["trim4"] = us & mes.isin([10, 11])
    for k, w in V.items(): out[f"{s[:3]}_{k}"] = fila(r, w)
    for k, w in dict(cae10d=r.mom < 0, sube10d=r.mom >= 0).items(): x = r[w.to_numpy()]; out[f"{s[:3]}_madre_si_{k}"] = fila(x, (x.dq >= 10) & (x.dq <= 45))
    if s != "USA30IDXUSD":
        x = r.join(W["USA30IDXUSD"][["pct"]].rename(columns=dict(pct="us"))).dropna(subset=["us"]); be = x.pct.cov(x.us) / x.us.var(); x["rel"] = (x.pct - x.us) * 100; x["relb"] = (x.pct - be * x.us) * 100; w = (x.dq >= 10) & (x.dq <= 45); out[f"{s[:3]}_relativo_US30_pct"] = fila(x, w, "rel"); out[f"{s[:3]}_relativo_beta_pct"] = fila(x, w, "relb")
I4 = ["DEUIDXEUR", "FRAIDXEUR", "JPNIDXJPY", "AUSIDXAUD"]
B = pd.concat([W[s].neto for s in I4], axis=1).mean(axis=1); ses = B.index.strftime("%Y%m%d").astype(int).to_numpy(); q = dias_q(ses)
for a, b in ((10, 45), (3, 38), (17, 52), (24, 59), (10, 31), (24, 45), (17, 45), (52, 87)): w = (q >= a) & (q <= b); out[f"INTL4_sem_{a}_{b}"] = {**resumen(ses[w], B.to_numpy()[w], ses), "fuera": round(B[~w].mean(), 3)}
# 2006-2015, diarios: sólo filas DESC
Y = {}
for s in ("DAX", "CAC40", "FTSE100", "Nikkei225", "ASX200", "HangSeng", "US_SP500", "US_NDX"):
    d = pq.read_table(f"E:/DatosNT8/intl_moderno_diario/{s}.parquet").to_pandas(); d = d[d.fecha < 20160101]; d = d[[holdout.a5_bloque(int(f)) == "DESC" for f in d.fecha]].reset_index(drop=True); t = pd.to_datetime(d.fecha.astype(str)); cp = d.c.shift(1).where(t.diff().dt.days <= 5); tr = np.fmax(d.h, cp.fillna(d.h)) - np.fmin(d.l, cp.fillna(d.l)); atr = tr.rolling(20, min_periods=15).mean().shift(1)
    r = semanas(d.fecha.to_numpy(np.int64), d.c.to_numpy(float) * np.nan if s == "x" else d.o.to_numpy(float), d.c.to_numpy(float), atr.to_numpy(), d.c.to_numpy() * 0.0002); Y[s] = r
    for k, (a, b) in dict(madre=(10, 45), s10_24=(10, 24), s25_45=(25, 45), post=(46, 80)).items(): out[f"06_15_{s}_{k}"] = fila(r, (r.dq >= a) & (r.dq <= b))
    if s == "ASX200": out["06_15_ASX_propio"] = fila(r, (r.ses // 100 % 100).isin([2, 8]))
# Día de la semana en temporada, horas US (09:30-16:00), futuros: 2006-2015 contra 2016+
for s in ("ES", "YM", "NQ"):
    M = Mk(s); g, c = M.ret(570, 960, 1.5); n = g - c
    for ep, y in (("06_15", M.ses < 20160101), ("16_26", M.ses >= 20160101)):
        for k, dd in (("mar", [1]), ("marvie", [1, 4]), ("lumarvie", [0, 1, 4]), ("miejue", [2, 3])): w = np.isin(M.dow, dd) & y; out[f"DOW_{s}_{ep}_{k}"] = dict(temp=round(np.nanmean(n[w & M.temp]), 4), fuera=round(np.nanmean(n[w & ~M.temp]), 4), t_dif=t2(n[w & M.temp], n[w & ~M.temp]))
json.dump(out, open(D.parent / "E3.json", "w"), indent=1, default=float)
for k, v in out.items(): print(k, {a: (float(b) if isinstance(b, np.floating) else b) for a, b in v.items()})
