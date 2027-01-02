"""K68: ajusta — matrices de base.py. LAS TRES JUNTAS contra el resultado corrido 100 veces con la receta entera, y contra LA FIJA día por día. Sin stop en el azar, igual para las dos. Uso: azar_estable.py MATRICES. Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("estable", AQ / "estable.py"); E = module_from_spec(_s); sys.modules["estable"] = E; _s.loader.exec_module(E)
A, Z = E.A, E.Z


def main(X):
    az = np.random.default_rng(30); giro = az.uniform(.05, .95, 100); D = {h: A.cargar(h) for h in A.HORAS}; P, Y = {}, {}
    for h in A.HORAS: y = D[h][1]; Y[h] = np.column_stack([y, *(np.roll(y, int(g * len(y))) for g in giro)]); P[h] = Z.R.adelante(D[h][2], Y[h], D[h][0] // 10000, aprende_min=800)
    S = np.zeros((2, 101, len(A.HORAS)))
    for i, h in enumerate(A.HORAS):
        ses = D[h][0]; q = ses >= 20200101
        for c in range(101):
            p = P[h][:, c]; acu = pd.concat([E.desvios(pd.Series(P[x][:, c], D[x][0])) for x in A.HORAS[max(0, i - 4):i + 1]], axis=1).reindex(ses).mean(axis=1, skipna=False).to_numpy()
            for j, w in enumerate((Z.lados(p), Z.lados(acu) * E.fuerza(acu))): g = w * Y[h][:, c] - np.abs(w) * .025; S[j, c, i] = g[q].mean() / g[q].std() * 252 ** .5
    v = np.delete(S, 4, 2).mean(2); T = pd.DataFrame([dict(variante=n, sharpe_vecinas=v[j, 0], azar_medio=v[j, 1:].mean(), azar_95=np.quantile(v[j, 1:], .95), p_vecinas=(1 + (v[j, 1:] >= v[j, 0]).sum()) / 101, sharpe_0301=S[j, 0, 4], p_0301=(1 + (S[j, 1:, 4] >= S[j, 0, 4]).sum()) / 101) for j, n in enumerate(("LA FIJA", "LAS TRES JUNTAS"))]); m = v[1] - v[0]; T["mejora"] = [np.nan, m[0]]; T["p_mejora"] = [np.nan, (1 + (m[1:] >= m[0]).sum()) / 101]; T = T.round(4); T.to_csv(AQ / "ESTABLE_AZAR.csv", index=False); print(T.T.to_string())


if __name__ == "__main__": A.exigir_subido(AQ); main(None)
