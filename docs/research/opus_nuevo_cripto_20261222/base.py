"""Base común: rejilla de 15 min (vacía fuera de DESC), operaciones, costo y medidas. Entrada y salida al open de la vela siguiente a la señal."""
from pathlib import Path
import json, math
import numpy as np, pandas as pd
CA = Path(__file__).parent / "_cache"; DIR = Path(__file__).parent
G = pd.date_range("2020-01-01", "2026-09-30 23:45", freq="15min"); NY = G.tz_localize("UTC").tz_convert("America/New_York")
MN = (NY.hour * 60 + NY.minute).to_numpy(); DN = NY.dayofweek.to_numpy(); MU = (G.hour * 60 + G.minute).to_numpy()
def lee(s):
    x = pd.read_parquet(CA / f"{s}_15m.parquet").reindex(G); return {k: x[c].to_numpy() for k, c in zip("OHLCQT", x.columns)}
X = {s: lee(s) for s in ("BTCUSDT", "ETHUSDT")}; OKD = np.isfinite(X["BTCUSDT"]["O"]); DIAS = pd.DatetimeIndex(sorted(set(G[OKD].normalize()))); COSTO = 12e-4   # 5,5 pb por lado taker Bybit + spread
def lag(x, n):
    y = np.full(len(x), np.nan); y[n:] = x[:-n]; return y
def px(s, i):
    i = np.asarray(i); o = np.full(len(i), np.nan); ok = i < len(G); o[ok] = X[s]["O"][i[ok]]; return o
def oper(i, j, lado, s, costo=COSTO):
    """i/j: índice de vela de entrada y salida (open). Cobra funding de 1 pb por corte de 8 h a los largos (y nada a favor de los cortos)."""
    i, j = np.asarray(i, int), np.asarray(j, int); lado = np.broadcast_to(lado, i.shape).astype(float); g = lado * (px(s, j) / px(s, i) - 1)
    entero = np.cumsum(~OKD); ok = np.isfinite(g) & (j < len(G)); ok[ok] &= entero[j[ok]] == entero[i[ok]]     # todo el tramo dentro de DESC
    cortes = (G.asi8 // 10**9 // 28800 if G.unit == "ns" else G.astype("datetime64[s]").asi8 // 28800); f = np.zeros(len(i)); f[ok] = (cortes[j[ok]] - cortes[i[ok]]) * 1e-4 * (lado[ok] > 0)
    return pd.DataFrame(dict(t=G[i[ok]], sal=G[j[ok]], s=s, lado=lado[ok], bruto=g[ok], neto=(g - costo - f)[ok]))
def sin_solape(o):
    o = o.sort_values("t"); fin = {}; q = []
    for t, x, s in zip(o.t, o.sal, o.s):
        ok = t >= fin.get(s, pd.Timestamp(0)); q.append(ok)
        if ok: fin[s] = x
    return o[np.array(q, bool)] if len(o) else o
def medir(o, n_act=2, dias=DIAS, extra=None):
    if len(o) < 20: return dict(n=len(o))
    p = o.groupby(o.sal.dt.normalize()).neto.sum().reindex(dias, fill_value=0.0) / n_act; m = p.groupby(p.index.to_period("M")).sum(); sh = lambda z: float(z.mean() / z.std() * 365**.5) if z.std() > 0 else np.nan
    t = p.mean() / p.std() * len(p)**.5; top = m.sort_values().index[-3:]; q = p[~p.index.to_period("M").isin(top)]; y = p.groupby(p.index.year).sum()
    return dict(n=len(o), ops_mes=round(o.t.nunique() / (len(dias) / 30.4), 1), bruto_pb=round(o.bruto.mean() * 1e4, 1), neto_pb=round(o.neto.mean() * 1e4, 1), sh=round(sh(p), 2), t=round(float(t), 2), p=round(.5 * math.erfc(t / 2**.5), 4),
        sh22=round(sh(p[p.index.year >= 2022]), 2), sh24=round(sh(p[p.index.year >= 2024]), 2), sin3=round(sh(q), 2), anios=f"{int((y > 0).sum())}/{len(y)}", **(extra or {}))
def bh(ps):
    ps = np.asarray(ps, float); n = len(ps); o = np.argsort(ps); q = np.empty(n); q[o] = np.minimum.accumulate((ps[o] * n / np.arange(1, n + 1))[::-1])[::-1]; return np.minimum(q, 1)
def guarda(nombre, R):
    d = pd.DataFrame(R); ok = d.p.notna(); d.loc[ok, "q"] = bh(d.p[ok]); d.to_json(DIR / nombre, orient="records", indent=0, force_ascii=False); return d
