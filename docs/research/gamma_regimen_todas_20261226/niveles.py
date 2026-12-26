"""Gamma neta, gamma cero y paredes por día desde las cadenas de opciones. Uso: niveles.py CARPETA (SPY.parquet y QQQ.parquet; sale niveles_*.csv ahí mismo)."""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
from numba import njit
D = Path(sys.argv[1]); COL = ["date", "expiration", "strike", "type", "mark", "bid", "ask", "open_interest", "implied_volatility"]; REJ = np.arange(-.12, .1201, .0025)


@njit(cache=True)
def perfil(S, K, T, v, w, R):
    """Gamma neta en dólares por 1 % si el precio fuera S(1 + r); volatilidad fija por contrato, sin tasa."""
    o = np.zeros(len(R))
    for i in range(len(R)):
        s = S * (1 + R[i])
        for j in range(len(K)):
            q = v[j] * np.sqrt(T[j]); d = (np.log(s / K[j]) + .5 * v[j] ** 2 * T[j]) / q; o[i] += w[j] * np.exp(-.5 * d * d) / (2.5066282746 * q) * s
    return o


def dia(d, g):
    te = (g.expiration - d).dt.days.to_numpy(); g = g[te >= 1]; te = te[te >= 1]; c = (g.type == "call").to_numpy(); m = np.where((g.bid > 0) & (g.ask > 0), (g.bid + g.ask) / 2, g.mark).astype(float); K = g.strike.to_numpy(float)
    x = pd.DataFrame(dict(e=te, K=K, c=c, m=m)); x = x[(x.e <= 45) & (x.m > 0)]; p = x.pivot_table(index=["e", "K"], columns="c", values="m").dropna()
    if len(p) < 5: return None
    f = (p.index.get_level_values(1) + p[True] - p[False]).to_numpy(); k = p.index.get_level_values(1).to_numpy(); S = float(np.median(f)); c1 = np.abs(k / S - 1) < .05; S = float(np.median(f[c1])) if c1.sum() >= 5 else S          # paridad: mediana de la cadena
    v = g.implied_volatility.to_numpy(float); oi = g.open_interest.fillna(0).to_numpy(float); u = (v > .03) & (v < 3) & (oi > 0) & (K > S * .5) & (K < S * 1.6)
    if u.sum() < 20: return None
    K, T, v, w = K[u], te[u] / 365., v[u], oi[u] * np.where(c[u], 1., -1.) * 100 * .01; N = perfil(S, K, T, v, w, REJ); A = perfil(S, K, T, v, np.abs(w), np.zeros(1))[0]; z = np.flatnonzero(np.sign(N[1:]) != np.sign(N[:-1]))
    fl = REJ[z] - N[z] * (REJ[z + 1] - REJ[z]) / (N[z + 1] - N[z]) if len(z) else np.array([np.nan]); fl = fl[np.argmin(np.abs(fl))] if len(z) else np.nan
    f = v * np.sqrt(T); G = np.exp(-.5 * ((np.log(S / K) + .5 * f * f) / f) ** 2) / (2.5066 * f) * np.abs(w); b = lambda s, h: K[s & h][0] if (s & h).sum() == 1 else pd.Series(G[s & h]).groupby(K[s & h]).sum().idxmax() if (s & h).any() else np.nan; cu = c[u]
    return dict(fecha=int(d.strftime("%Y%m%d")), spot=S, neta=float(N[len(REJ) // 2]), bruta=A, flip=S * (1 + fl), call=b(cu, K > S), put=b(~cu, K < S), absoluta=b(np.ones(len(K), bool), np.ones(len(K), bool)), n=int(u.sum()))


def grupo(x):
    s, k = x; f = pq.ParquetFile(D / f"{s}.parquet"); d = f.read_row_group(k, columns=COL).to_pandas(); i = f.schema_arrow.get_field_index("date"); t = lambda j: f.metadata.row_group(j).column(i).statistics
    if k and t(k - 1).max == t(k).min: d = d[d.date > d.date.min()]          # esa fecha la completa el grupo anterior
    j = k
    while j + 1 < f.num_row_groups and t(j + 1).min == t(k).max: j += 1; e = f.read_row_group(j, columns=COL).to_pandas(); d = pd.concat([d, e[e.date == t(k).max]])
    return s, [r for a, g in d.groupby("date") for r in (dia(a, g),) if r]


if __name__ == "__main__":
    with Pool(4) as p: R = p.map(grupo, [(s, k) for s in ("SPY", "QQQ") for k in range(pq.ParquetFile(D / f"{s}.parquet").num_row_groups)], chunksize=1)
    for s in ("SPY", "QQQ"): t = pd.DataFrame([r for a, L in R if a == s for r in L]).sort_values("fecha"); assert t.fecha.is_unique; t.to_csv(D / f"niveles_{s}.csv", index=False); print(s, len(t), t.fecha.min(), t.fecha.max(), "arriba de gamma cero", round((t.spot > t.flip).mean(), 3), "neta>0", round((t.neta > 0).mean(), 3), "sin cruce", round(t.flip.isna().mean(), 3)); print(t.tail(3).to_string(index=False))
