"""Cambios de diseño sobre la base: salida, reentrada, retroceso y corte. Y azar de las cuatro condiciones. Uso: diseno.py <sis.parquet> <con.parquet> <matrices>."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from factores import AQ, G, SIGNO
from elegir import corte, fila, primera
import tablero as TB
from juntar import GRU, ts
m = G.m; M0 = G.M0


def uno(a):
    s, q, d = a; q = q.reset_index(drop=True); M = G.B.Mkt(s, Path(d)); f = np.searchsorted(M.ses, q.dia); g = q.g.to_numpy().astype(np.int64); P = [np.asarray(z, float) for z in (M.O, M.H, M.L, M.C)]; F = np.asarray(M.F, float); u = M.u; b = G.HOR[q.hora]; na = np.full(len(q), np.nan); st = np.full(len(q), .5)
    def neto(r, k=None): c = np.full(len(q), np.nan); j = np.isfinite(r[:, 0]); c[j] = G.B.costo(s, r[j, 1] + M0, r[j, 2] + M0)[0]; return r[:, 0] - c / u[f]
    base = G.N.salir(*P, u, f, b, g, G.FIN, st, na, 0., 0); nb = neto(base)
    for h in ("10:00", "11:00", "12:00", "13:30", "15:00", "16:30"): q["sale " + h] = neto(G.N.salir(*P, u, f, b, g, m(h) - M0, st, na, 0., 0))
    paro = np.isfinite(base[:, 0]) & (base[:, 2] < G.FIN - 1) & (base[:, 0] <= -.49)
    for w in (15, 30, 60, 120): b2 = np.where(paro & (base[:, 2] + w < G.FIN - 120), base[:, 2] + w, 10 ** 6).astype(np.int64); k = b2 < 10 ** 6; r = np.full((len(q), 4), np.nan); r[k] = G.N.salir(*P, u, f[k], b2[k], g[k], G.FIN, st[k], na[k], 0., 0); q[f"reentra {w} min"] = nb + np.nan_to_num(neto(r)); q[f"sólo la reentrada {w} min"] = neto(r)
    for x in (.05, .1, .15):
        z = np.full(len(q), np.nan)
        for t in range(len(q)):
            i = f[t]; e = int(base[t, 1]) if np.isfinite(base[t, 1]) else -1
            if e < 0: continue
            lim = base[t, 3] - g[t] * x * u[i]; w = slice(e + 1, e + 61); to = np.flatnonzero((P[2][i, w] < lim) if g[t] > 0 else (P[1][i, w] > lim))
            if len(to): j = e + 1 + to[0]; y = G.N.salir(*P, u, f[t:t + 1], np.array([j + 1]), g[t:t + 1], G.FIN, st[:1], na[:1], 0., 0); z[t] = (y[0, 0] - (G.B.costo(s, y[:1, 1] + M0, y[:1, 2] + M0)[0] / u[i])[0]) if np.isfinite(y[0, 0]) else np.nan
        q[f"espera retroceso {x}"] = z
    for h in ("08:25", "09:35", "10:30"): c = m(h) - M0; k = base[:, 2] > c; pi = g * (F[f, c - 1] - base[:, 3]) / u[f]; r = G.N.salir(*P, u, f, b, g, c, st, na, 0., 0); q[f"corta {h} si pierde"] = np.where(k & (pi < 0), neto(r), nb)
    return q


if __name__ == "__main__":
    pd.set_option("display.width", 230); pd.set_option("display.max_rows", 100); T = pd.read_parquet(sys.argv[1]).dropna(subset=["n0.5"]); T = T[~T.sym.isin(("NKD", "ZN", "ZB")) & T.h.between(0, 8)].sort_values(["sym", "dia", "h"]); me = (T.dia // 100).nunique(); X = primera(corte(T, .25, .5, .33))
    with Pool(4) as p: Y = pd.concat(p.map(uno, [(s, q, sys.argv[3]) for s, q in X.groupby("sym")]), ignore_index=True)
    c = [k for k in Y if k.split()[0] in ("sale", "reentra", "sólo", "espera", "corta")]; R = pd.DataFrame([dict(caso=k, **fila(Y.dropna(subset=[k]), k, me)) for k in c]); R.round(4).to_csv(AQ / "DISENO.csv", index=False); print(R.drop(columns=["dias_mes"]).round(3).to_string(index=False))
    for nom, f in (("base", sys.argv[2]), ("amplia", sys.argv[2] + ".amplia")):
        q = pd.read_parquet(f); q = q[q.n.notna()].reset_index(drop=True); v = q["n0.5"].to_numpy(); W = q[list(GRU)].to_numpy(); sy = q.sym.to_numpy(); rg = np.random.default_rng(5); dif = lambda n: v[n >= 3].mean() - v[n <= 2].mean(); r = dif(q.n.to_numpy()); A = np.array([dif(TB.correr(W, sy, rg.uniform(.04, .96)).sum(1)) for _ in range(2000)]); fr = [x["n0.5"].mean() for _, x in q[q.n >= 3].groupby("sym")]; print(f"{nom}: 3 o 4 menos 0 a 2 {r:+.3f}; corridas en el tiempo p {np.mean(A >= r):.4f} (sin descontar que se eligieron); activos a favor con 3 o 4: {np.sum(np.array(fr) > 0)} de {len(fr)}"); print(q[q.n >= 3].groupby("fam")["n0.5"].agg(["size", "mean"]).join(q[q.n <= 2].groupby("fam")["n0.5"].mean().rename("0 a 2")).round(3).to_string())
