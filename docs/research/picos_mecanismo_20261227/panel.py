"""Panel crudo: cada mercado × sesión × hora en punto, con techos y pisos por lado, antigüedad y distancia. Uso: panel.py <matrices> <divisas> <salida>. Sólo DESC."""
# K68: ajusta — matrices con el salto de contrato quitado; no se usa la sesión del empalme ni la siguiente.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "metales_noche_picos_20261226"), str(AQ.parents[2])]
import noche as N
from edgelab.holdout import a5_bloque
B, M0, m = N.B, N.M0, N.m
FUT = ("ES", "NQ", "YM", "RTY", "EMD", "NKD", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J"); DIV = ("eurusd", "gbpusd", "usdjpy", "audusd", "nzdusd", "usdcad", "usdchf", "eurjpy", "eurgbp")
HOR = np.array([m(f"{h:02d}:00") - M0 for h in (*range(19, 24), *range(0, 15))]); FIN = m("16:30") - M0; K = 4
EDAD = ("hoy", "1a5", "6a15", "16a40"); COL = [f"{t}_{l}_{e}_{d}" for t in ("techo", "piso") for l in ("arr", "aba") for e in EDAD for d in ("cerca", "lejos")]
EXT = ["dias_arr", "dias_aba", "tiempo_arr", "tiempo_aba", "tiempo2_arr", "tiempo2_aba", "max5", "min5", "max15", "min15", "max40", "min40"]


@njit(cache=True)
def planos(h, l):
    """Velas de 15 min con datos, en fila; y qué velas son techo o piso (4 a cada lado)."""
    n = 0; S = np.empty(h.size, np.int64); Z = np.empty(h.size, np.int64)
    for i in range(h.shape[0]):
        for z in range(h.shape[1]):
            if np.isfinite(h[i, z]) and np.isfinite(l[i, z]): S[n] = i; Z[n] = z; n += 1
    S, Z = S[:n], Z[:n]; T = np.zeros((2, n), np.bool_)
    for x in range(4, n - 4):
        a = b = True
        for y in range(1, 5):
            if h[S[x - y], Z[x - y]] >= h[S[x], Z[x]] or h[S[x + y], Z[x + y]] > h[S[x], Z[x]]: a = False
            if l[S[x - y], Z[x - y]] <= l[S[x], Z[x]] or l[S[x + y], Z[x + y]] < l[S[x], Z[x]]: b = False
        T[0, x] = a; T[1, x] = b
    return S, Z, T


@njit(cache=True)
def medir(h, l, c, S, Z, T, ini, u, cadena, fila, hor, px):
    """32 cuentas de giros, días distintos con techo arriba o piso abajo (1 a 15 sesiones), tiempo a ese precio y distancia a extremos."""
    R = np.full((len(fila), len(hor), 44), np.nan)
    for t in range(len(fila)):
        i = fila[t]; atras = min(40, cadena[i])
        for q in range(len(hor)):
            p = px[t, q]; b = hor[q] // 15; r = np.zeros(44)
            if not np.isfinite(p): continue
            lim = ini[i]
            while lim < len(S) and S[lim] == i and Z[lim] < b: lim += 1
            r[38:44] = -9.; dA = dB = -1
            for x in range(ini[i - atras], lim):
                e = i - S[x]; ed = 0 if e == 0 else 1 if e <= 5 else 2 if e <= 15 else 3; H = (h[S[x], Z[x]] - p) / u[i]; L = (l[S[x], Z[x]] - p) / u[i]
                if e <= 5: r[38] = max(r[38], H); r[39] = max(r[39], -L)
                if e <= 15: r[40] = max(r[40], H); r[41] = max(r[41], -L)
                r[42] = max(r[42], H); r[43] = max(r[43], -L)
                if e <= 15:
                    v = (c[S[x], Z[x]] - p) / u[i]
                    if 0 <= v <= .25: r[34] += 1
                    elif -.25 <= v < 0: r[35] += 1
                    elif .25 < v <= .75: r[36] += 1
                    elif -.75 <= v < -.25: r[37] += 1
                if x + 4 >= lim: continue                      # el giro tiene que estar confirmado con velas cerradas
                for y in range(2):
                    if not T[y, x]: continue
                    d = H if y == 0 else L; ad = abs(d)
                    if ad > .75: continue
                    r[y * 16 + (0 if d > 0 else 8) + ed * 2 + (0 if ad <= .25 else 1)] += 1
                    if ad <= .25 and 1 <= e <= 15:
                        if y == 0 and d > 0 and S[x] != dA: dA = S[x]; r[32] += 1
                        if y == 1 and d < 0 and S[x] != dB: dB = S[x]; r[33] += 1
            R[t, q] = r
    return R


def divisa(par, d):
    x = pd.concat([pd.read_parquet(f) for f in sorted(Path(d).glob(f"{par}_*.parquet"))]).drop_duplicates("t").sort_values("t"); loc = pd.to_datetime(x.t.to_numpy("i8") * 60 - 5 * 3600, unit="s"); dia = (loc + pd.Timedelta(hours=6)).normalize(); j = ((loc - dia) / pd.Timedelta(minutes=1)).to_numpy().astype(int) + 360; s = dia.strftime("%Y%m%d").to_numpy().astype(int); ok = {v: a5_bloque(int(v)) == "DESC" and pd.Timestamp(str(v)).weekday() < 5 for v in np.unique(s)}; k = (j >= 0) & (j < 1380) & pd.Series(s).map(ok).to_numpy()
    o = pd.Series(x.o.to_numpy(float)[k]); me = o.rolling(5, center=True, min_periods=1).median(); o = o.where((o / me - 1).abs() < .01).to_numpy(); ses, i = np.unique(s[k], return_inverse=True); P = np.full((len(ses), 1380), np.nan); P[i, j[k]] = o; b = np.isfinite(P).sum(1) > 600; ses, P = ses[b], P[b]; C = P.copy(); C[:, :-1] = np.where(np.isfinite(P[:, 1:]) & np.isfinite(P[:, :-1]), P[:, 1:], P[:, :-1]); H, L = np.fmax(P, C), np.fmin(P, C)
    ct = np.r_[False, np.diff(pd.to_datetime(ses.astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) <= 5]; rg = pd.Series(np.nanmax(H, 1) - np.nanmin(L, 1)); u = rg.groupby(np.cumsum(~ct)).transform(lambda y: y.rolling(20, min_periods=15).mean().shift(1)).to_numpy(); return ses, P, H, L, C, u, np.isfinite(u), ct


def uno(a):
    s, d, dv = a
    if s in FUT: M = B.Mkt(s, Path(d)); ses, O, H, L, C, u, ok, ct = M.ses, *(np.asarray(z, float) for z in (M.O, M.H, M.L, M.C)), M.u, M.ok & np.isfinite(M.u), M.cont
    else: ses, O, H, L, C, u, ok, ct = divisa(s, dv)
    n = len(ses); F = pd.DataFrame(C).ffill(axis=1).to_numpy(); w = O.shape[1] // 15 * 15; r = lambda x: x[:, :w].reshape(n, -1, 15)
    with np.errstate(all="ignore"): h, l, dh, dl = np.nanmax(r(H), 2), np.nanmin(r(L), 2), np.nanmax(H, 1), np.nanmin(L, 1)
    c = r(F)[:, :, -1].copy(); cad = np.zeros(n, np.int64)
    for i in range(1, n): cad[i] = cad[i - 1] + 1 if ct[i] else 0
    f = np.flatnonzero(ok & (cad >= 15)); S, Z, T = planos(h, l); ini = np.searchsorted(S, np.arange(n + 1)); px = F[f][:, HOR - 1]; X = medir(h, l, c, S, Z, T, ini, u, cad, f, HOR, px)
    e = np.full((len(f), len(HOR)), np.nan)
    for q, b in enumerate(HOR): e[:, q] = pd.DataFrame(O[f, b:b + 6]).bfill(axis=1).iloc[:, 0]
    sal = pd.DataFrame(O[f, FIN:FIN + 11]).bfill(axis=1).iloc[:, 0].to_numpy().copy(); corto = np.isnan(sal) & np.isfinite(F[f, FIN - 31]) & (np.isfinite(O[f, FIN - 60:FIN]).any(1)); sal[corto] = F[f[corto], FIN - 1]; U = u[f][:, None]
    mv = lambda b: (px - np.where(HOR - b > 0, F[f][:, np.maximum(HOR - b, 1) - 1], F[f][:, [1]])) / U; ayer = (F[f - 1, -1] - F[f - 2, -1]) / u[f]; rg = lambda k: np.array([(dh[i - k:i].max() - dl[i - k:i].min()) / u[i] for i in f])
    D = dict(dia=np.repeat(ses[f], len(HOR)), hora=np.tile(np.arange(len(HOR)), len(f)), pe=e.ravel(), u=np.repeat(u[f], len(HOR)), y=((sal[:, None] - e) / U).ravel(), noche=((px - F[f][:, [1]]) / U).ravel(), h1=mv(60).ravel(), h3=mv(180).ravel(), ayer=np.repeat(ayer, len(HOR)), r1=np.repeat(rg(1), len(HOR)), r5=np.repeat(rg(5), len(HOR)), r15=np.repeat(rg(15), len(HOR)))
    for z, k in enumerate([*COL, *EXT]): D[k] = X[:, :, z].ravel()
    q = pd.DataFrame(D); q = q[q.y.notna() & q.noche.notna() & q[COL[0]].notna()]; assert all(a5_bloque(int(v)) == "DESC" for v in q.dia.unique()); q["fila"] = np.searchsorted(ses, q.dia); fl = q.select_dtypes("float64").columns.difference(["pe", "u"]); q[fl] = q[fl].astype("float32"); q["sym"] = s; return q


if __name__ == "__main__":
    with Pool(4) as p: T = pd.concat(p.imap_unordered(uno, [(s, *sys.argv[1:3]) for s in (*FUT, *DIV)]), ignore_index=True)
    T["sym"] = T.sym.astype("category"); T.to_parquet(sys.argv[3]); print(len(T), T.groupby("sym", observed=True).dia.agg(["nunique", "min", "max"]).T.to_string()); print(T[["y", "noche", "h1", *COL[2:6], *EXT]].describe().round(2).T.to_string())
