"""K68: no aplica — usa operaciones ya armadas. Qué pasa con T y ORB_NQ juntas al operar menos cuando van del mismo lado que los fondos, y qué chance tendría una lectura afuera. Uso: juntas.py TRES.pkl -> JUNTAS.csv.
La acción (achicar cuando acompaña) se eligió DESPUÉS de ver los tercios: es una pista, no una prueba."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from medir import lugar


def main():
    X = pd.read_pickle(sys.argv[1]); L = []
    for k in ("T", "ORB_NQ"): x = X[k].reset_index(drop=True); w = lugar(x.fecha); w = np.where(x.lado > 0, w, 1 - w); L.append(pd.DataFrame(dict(fecha=x.fecha, y=x.fecha // 10000, r=(x.b - x.costo) * x.a * 2, w=w, k=k)).dropna())      # USD por MNQ
    A = pd.concat(L); F = []; meses = lambda q: q.fecha.floordiv(100).nunique()
    for n, m in (("igual", 1.), ("mitad si acompaña", .5), ("afuera si acompaña", 0.)):
        for c, q in (("todo DESC", A.y > 0), ("antes de 2020", A.y < 2020), ("2020-2022", A.y.between(2020, 2022)), ("2023-2026", A.y >= 2023)):
            z = A[q]; r = z.r * np.where(z.w >= 2 / 3, m, 1); d = r.groupby(z.fecha).sum(); e = d.sort_index().cumsum(); F.append(dict(tamano=n, corte=c, ops_mes=len(r[r != 0]) / meses(z), usd_mes=r.sum() / meses(z), caida_usd=float((e.cummax() - e).max()), sharpe=float(d.sum() / d.std() / len(d) ** .5 * (12 / meses(z)) ** .5)))
    T = pd.DataFrame(F).round(2); T.to_csv(Path(__file__).resolve().parent / "JUNTAS.csv", index=False); print(T.to_string())
    d = A.assign(c=(A.w >= 2 / 3)).groupby("fecha").agg(r=("r", "sum"), c=("c", "mean"), y=("y", "first")); d = d[d.c.isin((0, 1))]; a, b = d.r[d.c == 0], d.r[d.c == 1]; s = np.hypot(a.std() / len(a) ** .5, b.std() / len(b) ** .5); D = a.mean() - b.mean(); print("diferencia por día USD", round(D, 2), "t", round(D / s, 2), "días", len(a), len(b))
    az = np.random.default_rng(29); afuera = 101 / A.fecha.floordiv(100).nunique()
    for g in (1, .5, .3): print(f"si afuera queda {g:.0%} de la diferencia, chance de p<=0,05 con 101 meses:", round(float((az.normal(D * g, s / afuera ** .5, 200000) > 1.645 * s / afuera ** .5).mean()), 2))


if __name__ == "__main__": main()
