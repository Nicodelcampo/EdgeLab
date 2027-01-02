"""Picos y filtros sobre ORO_MADRUGADA completa (15:05 de Shanghái a 16:30 NY, stop 0,75 ATR). Uso: madrugada.py <matrices>. Elegir en impares, leer en pares."""
# K68: ajusta — mismas matrices que `noche.py`.
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import noche as N

d = Path(sys.argv[1]); P = N.futuro("GC", d); pd.set_option("display.width", 220); f, j, l = N.madrugada(P); FIN = N.m("16:30") - N.M0; T = N.ops(P, f, j, l, FIN, .75); S = [N.res(T, "base", "salida"), N.res(N.ops(P, f, j, l, FIN, .75, tarde=1), "1 min tarde", "salida")]
q = N.picos(P.h15, P.l15, P.u, P.cad, f, np.nan_to_num(T.ent.to_numpy()), T.pe.to_numpy(), l, 4, .5)
for n, k in {"estirón 0,1": dict(estira=.1), "estirón 0,2": dict(estira=.2), "estirón 0,3": dict(estira=.3), "sigue picos k2": dict(sigue=2), "sigue picos k4": dict(sigue=4), "sigue picos k8": dict(sigue=8), "stop 0,5": dict(st=.5), "sin stop": dict(st=np.nan), "objetivo 0,6": dict(ob=.6), "objetivo 1": dict(ob=1.), "cobra en el pico previo": dict(ob=np.where(q[:, 9] >= .15, q[:, 9], np.nan)), "stop detrás del pico": dict(st=np.where((q[:, 4] > .15) & (q[:, 4] < 1), q[:, 4] + .03, .75))}.items(): S.append(N.res(N.ops(P, f, j, l, FIN, **{"st": .75, **k}), n, "salida"))
print(pd.DataFrame(S)[["var", "ops", "bruto", "neto", "t_n", "impar", "t_i", "par", "t_p", "de20"]].round(3).to_string(index=False)); M = {n: (N.Panel(s, *(lambda M: (M.O, M.H, M.L, M.C, M.V, M.u, M.ses, M.ok, M.cont))(N.B.Mkt(s, d)), None), 1) for n, s in (("euro", "6E"), ("bolsa", "ES"), ("bonos", "ZN"))}
C = N.filtros([P], T, M, ""); im = (T.fecha // 10000 % 2 == 1).to_numpy(); r = np.random.default_rng(3); z, md, p95 = N.azar(T, C, r); zi = N.azar(T[im].reset_index(drop=True), {k: v[im] for k, v in C.items()}, r, 1)[0]; zp = N.azar(T[~im].reset_index(drop=True), {k: v[~im] for k, v in C.items()}, r, 1)[0]
X = pd.DataFrame([dict(**N.res(T[C[k]], k, "filtro"), z=z[k], z_i=zi.get(k, np.nan), z_p=zp.get(k, np.nan)) for k in z]); pd.concat([pd.DataFrame(S), X]).round(4).to_csv(AQ / "MADRUGADA.csv", index=False); print(len(X), "filtros; azar mediana", round(md, 2), "95%", round(p95, 2)); print(X.reindex(X.z.abs().sort_values(ascending=False).index)[["var", "ops", "bruto", "neto", "t_n", "impar", "par", "de20", "z", "z_i", "z_p"]].head(16).round(3).to_string(index=False)); w = X.dropna(subset=["z_i", "z_p"]); print("impar contra par:", round(np.corrcoef(w.z_i, w.z_p)[0, 1], 2)); print(X[X["var"].str.contains("k4 0.5")][["var", "ops", "neto", "impar", "par", "z"]].round(3).to_string(index=False))
