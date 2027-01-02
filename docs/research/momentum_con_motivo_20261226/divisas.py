"""ASIA_ATRAPADA sólo en divisas (corte visto después de medir) y las trampas juntas por época. Uso: divisas.py MATRICES NUEVAS TERCERA.pkl"""
# K68: ajusta — matrices de base.py; las divisas al contado no tienen cambio de contrato.
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); import fondo as Fo
from fondo import B, R, T3, SPREAD, f

if __name__ == "__main__":
    pd.set_option("display.width", 220); K = dict(float_format="%.3f"); L = []; H = []
    for s in ("6E", "6B", "6J", "AUDUSD", "USDCHF"):                 # GBPUSD queda afuera: es la misma libra que 6B
        B.costo = Fo.REAL if s not in SPREAD else (lambda y, a, b: (np.zeros(np.shape(a)), True)); M = R.Mkt(s, Path(Fo.FB if s in SPREAD else Fo.FA)); g = np.random.default_rng(4)
        for q in (0.1, 0.15, 0.2, 0.25, 0.3, 0.4): T = T3.asia(M, minimo=q); L.append(T.assign(q=q, costo=SPREAD[s] if s in SPREAD else T.costo))
        T = L[-2]; T = T[T.clase == 1]; i = np.searchsorted(M.ses, T.fecha.to_numpy()); bueno = np.flatnonzero(M.ok); k = np.searchsorted(bueno, i); H.append([(z.bruto.sum(), len(z)) for _ in range(300) for z in (B.operar(M, bueno[np.clip(k + g.integers(-125, 126, len(i)), 0, len(bueno) - 1)], T.ent.to_numpy(int), B.m("11:00"), T.lado.to_numpy(), .5),)])
    X = pd.concat(L, ignore_index=True); X["hoy"] = X.sym.map(X[X.fecha >= 20230101].groupby("sym").costo.median()); E = X[X.clase == 1]; r = E.groupby("q").apply(f); r["neto_hoy"] = (E.bruto - E.hoy).groupby(E.q).mean(); r["control"] = X[X.clase == 0].groupby("q").bruto.mean(); print(r.to_string(**K))
    V = E[E.q == 0.3]; print(V.groupby("sym").apply(f).to_string(**K)); n = V.bruto - V.hoy; print("0,3: años netos positivos a costo de hoy", (n.groupby(V.fecha // 10000).sum() > 0).sum(), "de", V.fecha.floordiv(10000).nunique(), "impar", round(n[V.fecha // 10000 % 2 == 1].mean(), 3), "par", round(n[V.fecha // 10000 % 2 == 0].mean(), 3)); d = n.groupby(V.fecha).sum().sort_values(); print("sin 10 mejores", round(d.iloc[:-10].sum() / len(V), 4), "t hoy", round(B.t_dia(n, V.fecha), 2))
    q = np.array(H).sum(0); q = q[:, 0] / q[:, 1]; print("placebo 0,3: media", round(q.mean(), 4), "p", (q >= V.bruto.mean()).mean()); print(n.groupby(V.fecha // 10000).agg(["mean", "size"]).T.to_string(float_format="%.2f"))
