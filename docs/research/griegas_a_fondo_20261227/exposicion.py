"""Cobertura del creador de mercado por día, precio y hora desde cadenas de opciones. Uso: exposicion.py CARPETA [viejo] (SPY, QQQ e IWM.parquet; deja expo_*.npz ahí). Con `viejo` usa el interés abierto de la víspera, como los estudios anteriores, y deja viejo_*.npz.

Interés abierto del día D (arranque de D) con la volatilidad de la foto previa. K68: no aplica — no usa precios de futuros."""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
from numba import njit

D = Path(sys.argv[1]); VIEJO = sys.argv[2:] == ["viejo"]; COL = ["date", "expiration", "strike", "type", "bid", "ask", "open_interest", "implied_volatility", "gamma", "delta"]
REJ = np.round(np.arange(-.05, .0501, .001), 4)          # precio contra el cierre previo
HORAS = np.array([570, 630, 840, 870, 900, 930, 955, 960]); INTRA = .75          # parte de la varianza del día que corre con el contado abierto


@njit(cache=True)
def ncdf(x):
    t = 1 / (1 + .2316419 * abs(x)); p = np.exp(-x * x / 2) * .3989422804 * t * (.31938153 + t * (-.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429)))); return p if x < 0 else 1 - p


@njit(cache=True)
def mapa(S0, K, W, V, n, ca, pu, R, F):
    """Delta (A y B), gamma A y |gamma| (por 1 %) y vanna A (por punto de volatilidad) en dólares; W varianza total al cierre previo, n sesiones que faltan, F varianza de hoy que queda por hora."""
    o = np.zeros((5, 2, len(F), len(R)))
    for j in range(len(K)):
        h = 0 if n[j] == 1 else 1
        for t in range(len(F)):
            w = W[j] / n[j] * (n[j] - 1 + F[t]); q = np.sqrt(max(w, 1e-12))
            for i in range(len(R)):
                s = S0 * (1 + R[i]); d = (np.log(s / K[j]) + w / 2) / q; c = ncdf(d); f = .3989422804 * np.exp(-d * d / 2); g = f / q * .01 * 100
                o[0, h, t, i] += 100 * s * (ca[j] * c - pu[j] * (c - 1)); o[1, h, t, i] += 100 * s * (ca[j] * c + pu[j] * (c - 1)); o[2, h, t, i] += g * s * (ca[j] - pu[j]); o[3, h, t, i] += g * s * (ca[j] + pu[j])
                o[4, h, t, i] += 100 * s * (ca[j] - pu[j]) * -f * (d - q) / V[j] * .01
    return o


def leer(x):
    s, k = x; d = pq.ParquetFile(D / f"{s}.parquet").read_row_group(k, columns=COL).to_pandas(); d["te"] = (d.expiration - d.date).dt.days.astype(np.int16); d = d[d.te.between(0, 120)]; d["c"] = d.type.str[0].eq("c"); d["m"] = np.where((d.bid > 0) & (d.ask >= d.bid), (d.bid + d.ask) / 2, np.nan)
    return s, d[["date", "expiration", "strike", "c", "m", "open_interest", "implied_volatility", "te", "gamma", "delta"]]


def contado(p):
    x = p[(p.te >= 1) & (p.te <= 45)].pivot_table(index=["te", "strike"], columns="c", values="m").dropna()
    if len(x) < 5 or x.shape[1] < 2: return np.nan
    k = x.index.get_level_values(1).to_numpy(); f = k + (x[True] - x[False]).to_numpy(); S = np.median(f); q = np.abs(k / S - 1) < .03; return float(np.median(f[q])) if q.sum() >= 5 else float(S)


def dia(x):
    f, a, h, ses = x; S = contado(a)
    if not S > 0: return None
    v = a[a.implied_volatility.between(.03, 3)]; v = v.assign(o=np.where(v.c, v.strike >= S, v.strike < S)).sort_values("o", ascending=False).drop_duplicates(["expiration", "strike"]).set_index(["expiration", "strike"]).implied_volatility
    def suma(t): return t.pivot_table(index=["expiration", "strike"], columns="c", values="open_interest", aggfunc="sum").reindex(columns=[True, False]).fillna(0)
    g = suma(a[a.expiration >= f] if VIEJO else h).join(v.rename("iv"), how="inner"); viejo = suma(a[a.expiration >= f]); viejo = float(viejo[viejo.index.get_level_values(0) == f].to_numpy().sum()); vence = float(h[h.te == 0].open_interest.sum()); g = g[(g[True] + g[False] > 0)]
    e = g.index.get_level_values(0); K = g.index.get_level_values(1).to_numpy(float); u = np.abs(K / S - 1) < .25; g, e, K = g[u], e[u], K[u]
    if len(g) < 20: return None
    fa = a.date.iloc[0]; T = (e - fa).days.to_numpy() / 365.; n = np.maximum(np.searchsorted(ses, e.to_numpy(), "right") - np.searchsorted(ses, np.datetime64(f), "left"), 1); fut = e.to_numpy() > ses[-1]; n = np.where(fut, np.maximum(np.round(T * 252), 1), n); iv = g.iv.to_numpy(float)
    F = INTRA * np.clip(960 - HORAS, 0, 390) / 390.; o = mapa(S, K, iv ** 2 * T, iv, n.astype(float), g[True].to_numpy(float), g[False].to_numpy(float), REJ, F)
    at = g.assign(d=np.abs(K / S - 1), n=n).query("d<.01").groupby("n").iv.mean(); vt = a[(a.expiration == fa)]; ayer = float(vt.open_interest.sum()); tot = float(a.open_interest.sum())
    j = a[a.te >= 1].merge(h[["expiration", "strike", "c", "open_interest"]], on=["expiration", "strike", "c"], suffixes=("", "_h")); sg = np.where(j.c, 1., -1.); pg = j.gamma * j.open_interest_h; prov = float((sg * pg).sum() / max(pg.sum(), 1e-9)); nueva = float(((j.open_interest_h - j.open_interest) * j.delta).sum() * 100 * S)
    cierre = mapa(S, K, iv ** 2 * T, iv, n.astype(float), g[True].to_numpy(float), g[False].to_numpy(float), np.zeros(1), np.ones(1))[0, :, 0, 0].sum(); noche = -float(o[0, :, 0, 50].sum() - cierre)          # cobertura A que se deshace entre el cierre y la apertura
    return int(f.strftime("%Y%m%d")), S, o.astype(np.float32), vence, viejo, ayer / max(tot, 1), at.iloc[0] if len(at) else np.nan, at.iloc[1:4].mean() if len(at) > 1 else np.nan, int(at.index[0]) if len(at) else -1, prov, nueva, noche


if __name__ == "__main__":
    for s in ("SPY", "QQQ", "IWM"):
        with Pool(4) as p: T = pd.concat([d for a, d in p.imap(leer, [(s, k) for k in range(pq.ParquetFile(D / f"{s}.parquet").num_row_groups)])], ignore_index=True)
        G = dict(list(T.groupby("date"))); F = sorted(G); ses = np.array(F, "datetime64[ns]"); del T
        with Pool(4) as p: R = [r for r in p.imap(dia, ((F[i], G[F[i - 1]], G[F[i]], ses) for i in range(1, len(F)) if (F[i] - F[i - 1]).days <= 5), chunksize=20) if r]
        np.savez(D / f"{'viejo' if VIEJO else 'expo'}_{s}.npz", fecha=np.array([r[0] for r in R]), S=np.array([r[1] for r in R]), M=np.stack([r[2] for r in R]), otros=np.array([r[3:] for r in R], float)); o = np.array([r[3:] for r in R], float); a = np.array([r[0] for r in R]) // 10000
        print(s, len(R), "interés que vence hoy: el del día / el de la víspera por año", {int(y): round(o[a == y, 0].sum() / max(o[a == y, 1].sum(), 1), 2) for y in np.unique(a)})
