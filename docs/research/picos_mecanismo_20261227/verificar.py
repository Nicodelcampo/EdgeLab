"""Rehace la señal y el resultado con otro código, desde las matrices, con lo conocido a cada hora. Uso: verificar.py <salida de sistema.py> <matrices> [tabla de regla.py: usa los mismos días disponibles]."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from elegir import corte, primera
D16 = ("ES", "NQ", "YM", "RTY", "EMD", "NKD", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J"); FUERA = ("NKD", "ZN", "ZB")


def lugar(x, k=120): s = pd.Series(x).dropna(); return (s.expanding(1).apply(lambda v: ((v[:-1] < v[-1]).sum() + (v[:-1] <= v[-1]).sum()) / 2 / (len(v) - 1) if len(v) > k else np.nan, raw=True)).reindex(range(len(x))).to_numpy()


def uno(a):
    s, d, tab = a; hay = None if tab is None else pd.read_parquet(tab, columns=['dia', 'h'], filters=[('sym', '==', s)]); z = np.load(Path(d) / f"{s}_s.npz"); A = {k: np.load(Path(d) / f"{s}_{k}.npy").astype(float) for k in "OHLC"}; ses, u, ok, ct = z["ses"], z["u"], z["ok"], z["cont"]; n = len(ses); g = np.cumsum(~ct); F = pd.DataFrame(A["C"]).ffill(axis=1).to_numpy(); hi, lo, c = np.nanmax(A["H"], 1), np.nanmin(A["L"], 1), F[:, -1]; seis = np.full((n, 6), np.nan)
    for i in range(n):
        for q, w in enumerate((10, 15, 20)):
            if i > w and g[i - w - 1] == g[i]: seis[i, q] = (hi[i - w:i].max() - lo[i - w:i].min()) / u[i]; y = c[i - w - 1:i]; seis[i, q + 3] = abs(y[-1] - y[0]) / np.abs(np.diff(y)).sum()
    val = ok & np.isfinite(u); tr = np.full(n, np.nan); e0 = np.flatnonzero(np.isfinite(seis).all(1)); tr[e0] = np.mean([lugar(seis[e0, q]) for q in range(6)], axis=0); v = np.flatnonzero(val & np.isfinite(tr) & (True if hay is None else np.isin(ses, hay.dia))); tp = np.full(n, np.nan); tp[v] = lugar(tr[v]); R = []
    for h in range(9):
        b = (h + 6) * 60; nv = (F[:, b - 1] - F[:, 1]) / u; k = np.flatnonzero(val & np.isfinite(nv) & (nv != 0) & (True if hay is None else np.isin(ses, hay.dia[hay.h == h]))); m = lugar(np.abs(nv[k])); R.append(pd.DataFrame(dict(sym=s, dia=ses[k], h=h, g2=np.sign(nv[k]), tr2=tp[k], mov2=m, fila=k)))
    return pd.concat(R)


def precio(a):
    s, x, d = a; A = {k: np.load(Path(d) / f"{s}_{k}.npy").astype(float) for k in "OHLC"}; u = np.load(Path(d) / f"{s}_s.npz")["u"]; r = []
    for i, h, g in zip(x.fila, x.h, x.g2):
        o = A["O"][i]; b = next((j for j in range((h + 6) * 60, (h + 6) * 60 + 5) if np.isfinite(o[j])), None)
        if b is None: r.append(np.nan); continue
        pe = o[b]; st = pe - g * .5 * u[i]; fin = 22 * 60 + 30; out = None
        for j in range(b, fin):
            if not np.isfinite(o[j]): continue
            if j > b and g * (o[j] - st) <= 0: out = o[j]; break
            if (A["L"][i, j] <= st) if g > 0 else (A["H"][i, j] >= st): out = st; break
        if out is None: w = o[fin:fin + 5]; w = w[np.isfinite(w)]; y = A["C"][i, :fin]; out = w[0] if len(w) else y[np.isfinite(y)][-1]
        r.append(g * (out - pe) / u[i])
    return x.assign(b2=r)


if __name__ == "__main__":
    Q = pd.read_parquet(sys.argv[1]); X = primera(corte(Q[Q.h.between(0, 8) & ~Q.sym.isin(FUERA) & Q["n0.5"].notna()].sort_values(["sym", "dia", "h"]), .25, .5, .33))
    with Pool(4) as p:
        T = pd.concat(p.map(uno, [(s, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None) for s in D16]), ignore_index=True); v = T[T.mov2.notna()].groupby(["dia", "h"]).mov2.agg(["sum", "count"]).reset_index(); T = T.merge(v, on=["dia", "h"], how="left"); w = T.mov2.notna().astype(int); T["am"] = np.where(T["count"] - w >= 5, (T["sum"] - T.mov2.fillna(0)) / (T["count"] - w), np.nan); T = T.sort_values(["sym", "h", "dia"]).reset_index(drop=True); T["amp2"] = np.concatenate([lugar(x.am.to_numpy()) for _, x in T.groupby(["sym", "h"], sort=False)]); Y = T[~T.sym.isin(FUERA) & (T.tr2 <= .25) & (T.mov2 >= .5) & (T.amp2 >= .67)].sort_values(["sym", "dia", "h"]).drop_duplicates(["sym", "dia"]); Y = pd.concat(p.map(precio, [(s, x, sys.argv[2]) for s, x in Y.groupby("sym")]))
    J = X[["sym", "dia", "h", "g", "b0.5"]].merge(Y[["sym", "dia", "h", "g2", "b2"]], on=["sym", "dia"], how="outer", suffixes=("", "_2")); a = J.dropna(subset=["h", "h_2"]); print(f"motor {len(X)}, a mano {len(Y)}, en común {len(a)}; misma hora {(a.h == a.h_2).mean():.4f}, mismo lado {(a.g == a.g2).mean():.4f}; con la misma hora, mayor diferencia de resultado {(a['b0.5'] - a.b2)[a.h == a.h_2].abs().max():.6f}; bruto medio motor {X['b0.5'].mean():+.4f}, a mano {Y.b2.mean():+.4f}")
