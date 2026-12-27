"""1) Ningún factor de precio cambia si se ensucia todo lo posterior a la entrada. 2) La cuenta, dos por día, con cada filtro. Uso: verificar.py <fac.parquet> <con.parquet> <panel> <diario> <matrices>."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import sys
from multiprocessing import Pool
import numpy as np, pandas as pd
import factores as K
from factores import G, SIGNO
from juntar import GRU, ts


def sucio(a):
    s, q, pan, d = a; q = q.sample(min(6, len(q)), random_state=3); M = G.B.Mkt(s, K.Path(d)); [setattr(M, k, np.array(getattr(M, k), float)) for k in "OHLCVF"]; real = G.B.Mkt; mal = n = 0; vivos = 0
    try:
        G.B.Mkt = lambda *_: M
        for i in range(len(q)):
            x = q.iloc[i:i + 1]; r0 = K.mercado((s, x, pan, d))[0]; f = int(np.searchsorted(M.ses, x.dia.iloc[0])); b = G.HOR[int(x.hora.iloc[0])]; g = {}
            for k in "OHLCVF": A = getattr(M, k); g[k] = A[f:].copy(); A[f, b:] = g[k][0, b:] * 1.07 + 3; A[f + 1:] = g[k][1:] * 1.07 + 3
            r1 = K.mercado((s, x, pan, d))[0]
            for k in "OHLCVF": getattr(M, k)[f:] = g[k]
            c = [z for z in r0 if z in SIGNO]; mal += int((~np.isclose(r0[c].to_numpy(float), r1[c].to_numpy(float), equal_nan=True)).sum()); n += len(c)
            getattr(M, "F")[f - 1] += 1.; r2 = K.mercado((s, x, pan, d))[0]; getattr(M, "F")[f - 1] = M.F[f - 1] - 1.; vivos += int((~np.isclose(r0[c].to_numpy(float), r2[c].to_numpy(float), equal_nan=True)).sum())
    finally: G.B.Mkt = real
    return s, mal, n, vivos


def cuenta(q, me):
    q = q.assign(pr=q.trabp - q.mov - q.amp).sort_values(["dia", "hora", "pr"]).groupby("dia").head(2); r = q["n0.5"] / .5; d = r.groupby(q.dia).sum(); m = r.groupby(q.dia // 100).sum(); cu = d.cumsum(); im = q.dia // 10000 % 2 == 1; return dict(por_mes=len(q) / me, R=r.mean(), t=ts(q.assign(v=r)), impar=r[im].mean(), par=r[~im].mean(), desde2020=r[q.dia > 20200101].mean(), R_mes=r.sum() / me, peor_mes=m.min(), caida=(cu - cu.cummax()).min())


if __name__ == "__main__":
    F = pd.read_parquet(sys.argv[1]); ba = ["sym", "dia", "h", "hora", "g", "zona", "costo"]
    with Pool(3) as p: V = pd.DataFrame(p.map(sucio, [(s, q[ba], sys.argv[3], sys.argv[5]) for s, q in F.groupby("sym")]), columns=["activo", "cambian", "miradas", "cambian al tocar ayer"]); print(V.to_string(index=False)); print("total que cambia:", V.cambian.sum(), "de", V.miradas.sum())
    q = pd.read_parquet(sys.argv[2]); q = q[q.n.notna()]; me = (q.dia // 100).nunique(); L = [dict(filtro="ninguno", **cuenta(q, me)), *[dict(filtro=g, **cuenta(q[q[g] == 1], me)) for g in GRU], dict(filtro="2 o más", **cuenta(q[q.n >= 2], me)), dict(filtro="3 o 4", **cuenta(q[q.n >= 3], me))]; T = pd.DataFrame(L).round(3); T.to_csv(K.AQ / "CUENTA.csv", index=False); print(T.to_string(index=False))
