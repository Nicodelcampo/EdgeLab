"""Vuelta 4: una entrada por activo y día. Uso: sistema.py <tabla> <matrices> <salida>. Guarda todas las entradas posibles con cuatro stops."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
import panel as G, regla as RG
STOPS = (.3, .5, .75, 9.); PARES = ["trabp", "mov", "amp"]; HORAS_NOCHE = (0, 8)


def candidatas(a):
    """Todas las horas en punto de un activo, con cortes causales y resultado con cada stop, a favor y en contra."""
    s, tab, d = a; q = pd.read_parquet(tab, filters=[("sym", "==", s)]); q = q.sort_values(["dia", "hora"]).reset_index(drop=True); M = G.B.Mkt(s, Path(d)); u = q.groupby("dia").trab.first(); q["trabp"] = q.dia.map(pd.Series(RG.previo(u), u.index)); q["amp"] = np.nan
    for h, i in q.groupby("h").groups.items(): q.loc[i, "amp"] = RG.previo(q.ampl[i])
    q = q[q[PARES].notna().all(axis=1)].reset_index(drop=True); f = np.searchsorted(M.ses, q.dia); assert (M.ses[f] == q.dia).all(); e = G.HOR[q.hora]; g = q.g.to_numpy().astype(np.int64); O, H, L, C = (np.asarray(z, float) for z in (M.O, M.H, M.L, M.C)); na = np.full(len(q), np.nan); sal = lambda b, lado, st: G.N.salir(O, H, L, C, M.u, f, b, lado, G.FIN, np.full(len(q), st), na, 0., 0)
    for k in STOPS:
        r = sal(e, g, k); j = np.isfinite(r[:, 0]); c = np.full(len(q), np.nan); c[j] = G.B.costo(s, r[j, 1] + G.M0, r[j, 2] + G.M0)[0]; q[f"n{k}"] = r[:, 0] - c / M.u[f]; q[f"b{k}"] = r[:, 0]
    q["costo"] = q["b0.5"] - q["n0.5"]; q["tarde"] = sal(e + 5, g, .5)[:, 0] - q.costo; q["contra"] = sal(e, -g, .5)[:, 0] - q.costo; return q


if __name__ == "__main__":
    with Pool(4) as p: Q = pd.concat(p.map(candidatas, [(s, *sys.argv[1:3]) for s in G.FUT]), ignore_index=True)
    Q.to_parquet(sys.argv[3]); print(len(Q)); print("costo medio en ATR", Q.groupby("sym").costo.mean().round(3).sort_values().to_dict()); print("nulos", Q[[f"n{k}" for k in STOPS]].isna().mean().round(4).to_dict())
