"""E6: vecinos de lo único que asomó en E5 (Australia de día local; Europa-NQ), canasta madre 2006-2015 y BH de todo lo que tiene p."""
import json, re, numpy as np, pandas as pd, pyarrow.parquet as pq
from comun import *
from edgelab.sdk.stats import bh_fdr
out = {}; M = Mk("AUSIDXAUD", 1)
for a in (600, 630, 660):
    for b in (900, 960, 990, 1020):
        for st in (None, 1.5):
            g, c = M.ret(a, b, st); n = g - c; w = M.temp; r = resumen(M.ses[w], n[w], M.ses, g[w]); out[f"AUS_local_{a}_{b}_{st}"] = {**r, "fuera": round(float(np.nanmean(n[~w])), 4), "t_dif": round(float((np.nanmean(n[w]) - np.nanmean(n[~w])) / np.sqrt(np.nanvar(n[w]) / np.isfinite(n[w]).sum() + np.nanvar(n[~w]) / np.isfinite(n[~w]).sum())), 2)}
N = Mk("NQ"); E_ = [Mk(s) for s in ("DEUIDXEUR", "FRAIDXEUR")]
for a in (540, 570, 600):
    for b in (690, 900, 960):
        e = pd.concat([pd.DataFrame(dict(zip("gc", m.ret(a, b))), index=m.ses) for m in E_]).groupby(level=0).mean().dropna(); q = pd.DataFrame(dict(zip("gc", N.ret(a, b))), index=N.ses).dropna(); j = e.index.intersection(q.index); g = (e.g[j] - q.g[j]).to_numpy(); n = g - (e.c[j] + q.c[j]).to_numpy(); ses = j.to_numpy(); dq = dias_q(ses); w = (dq >= 10) & (dq <= 45); out[f"EU2-NQ_{a}_{b}"] = {**resumen(ses[w], n[w], ses, g[w]), "fuera": round(float(n[~w].mean()), 4)}
def sem(s):
    d = pq.read_table(f"E:/DatosNT8/intl_moderno_diario/{s}.parquet").to_pandas(); d = d[d.fecha < 20160101]; d = d[[holdout.a5_bloque(int(f)) == "DESC" for f in d.fecha]].reset_index(drop=True); t = pd.to_datetime(d.fecha.astype(str)); cp = d.c.shift(1).where(t.diff().dt.days <= 5); d["atr"] = (np.fmax(d.h, cp.fillna(d.h)) - np.fmin(d.l, cp.fillna(d.l))).rolling(20, min_periods=15).mean().shift(1); d["lu"] = t - pd.to_timedelta(t.dt.weekday, unit="D"); d["wd"] = t.dt.weekday; d = d.dropna(); g = d.groupby("lu"); r = (g.c.last() - g.o.first() - 2e-4 * g.o.first()) / g.atr.first(); return r[(g.wd.first() <= 1) & (g.wd.last() >= 3)]
for nom, ss in (("INTL4", ("DAX", "CAC40", "Nikkei225", "ASX200")), ("US3", ("US_SP500", "US_NDX", "US_RUT"))):
    B = pd.concat([sem(s) for s in ss], axis=1).mean(axis=1).dropna(); ses = B.index.strftime("%Y%m%d").astype(int).to_numpy(); q = dias_q(ses)
    for a, b in ((10, 45), (10, 24), (25, 45)): w = (q >= a) & (q <= b); out[f"{nom}_semana_2006_15_{a}_{b}"] = {**resumen(ses[w], B.to_numpy()[w], ses), "fuera": round(float(B[~w].mean()), 3)}
json.dump(out, open(D.parent / "E6.json", "w"), indent=1, default=float); [print(k, {a: (float(b) if isinstance(b, np.floating) else b) for a, b in v.items()}) for k, v in out.items()]
P = {}; nn = {}
for i in (1, 2, 3, 4, 5, 6):
    J = json.load(open(D.parent / f"E{i}.json")); nn[i] = len(J)
    for k, v in J.items():
        for z in ("p", "revierte_p", "p_mejor_corregida"):
            if z in v: P[f"E{i}:{k}:{z}"] = v[z]
ok, q = bh_fdr(list(P.values())); L = sorted(zip(q, P.values(), P)); print(nn, "con p:", len(P), "pasan:", sum(ok)); [print(x) for x in L[:8]]
json.dump(dict(filas_por_corrida=nn, con_p=len(P), pasan=int(sum(ok)), mejores=L[:15]), open(D.parent / "BH.json", "w"), indent=1, default=float)
