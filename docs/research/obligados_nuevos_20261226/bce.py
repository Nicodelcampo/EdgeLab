"""BCE_SIGUE por dentro: detalle de la prueba afuera, años, vecinas y fechas al azar. Uso: bce.py MATRICES"""
# K68: ajusta — usa las matrices de base.py, sin escalones de contrato ni sesiones de empalme.
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import afuera as A
from afuera import B, S, BCE, E
D = Path(sys.argv[1]); L = pd.read_pickle(D.parent / "w/afuera.pkl"); K = ("n", "dias", "bruto", "t_b", "neto", "t_n", "ctrl", "t_dif", "de20")
print("AFUERA"); print(pd.DataFrame({n: dict(n=int((T.clase == 1).sum()), bruto=T.bruto[T.clase == 1].mean(), gana=(T.bruto[T.clase == 1] > 0).mean(), control=T.bruto[T.clase == 0].mean()) for n, T in L.items()}).T.round(3).to_string())
MM = {s: B.Mkt(s, D) for s in ("6E", "6B", "ZN", "GC", "ES", "6J")}; F = []
def J(par=("6E", "6B"), **k): return pd.concat([A.regla(MM[s], *BCE, E["BCE"], **k) for s in par])
def fila(n, T): r = B.medir(T); F.append(dict(celda=n, **{k: r.get(k) for k in K}))
T = J(); fila("base con hora de Fráncfort", T); fila("base con hora fija de NY", pd.concat([S.bce(MM[s]) for s in ("6E", "6B")]))
for s in MM: fila(s, J((s,)))
for x in (0.1, 0.15, 0.2, 0.3, 0.35, 0.45): fila(f"golpe {x}", J(x=x))
for e in (46, 61, 76, 91, 121, 151): fila(f"entra {e} min después", J(espera=e, dura=384 + 106 - e))
for d in (60, 120, 180, 240, 384): fila(f"dura {d} min", J(dura=d))
for s in (0.25, 0.35, 0.75, 1.0): fila(f"stop {s}", J(stop=s))
for a in (0, 15, 60, 340): fila(f"desde {a} min antes", J(antes=a))
fila("demora 5 min", J(espera=111, dura=379)); print("\nVECINAS"); print(B.tabla(F))
X = T[T.clase == 1].assign(neto=lambda z: z.bruto - z.costo, y=lambda z: z.fecha // 10000); print("\nPOR AÑO"); print(X.groupby("y").neto.agg(["size", "mean", "sum"]).T.round(2).to_string()); print(X.groupby("lado").neto.agg(["size", "mean"]).round(3).to_string())
d = X.groupby("fecha").neto.mean().sort_values(); print("días", len(d), "media", round(d.mean(), 3), "mediana", round(d.median(), 3), "sin 5 mejores", round(d[:-5].mean(), 3), "sin 3 mejores", round(d[:-3].mean(), 3))
g = np.random.default_rng(3); C = T.groupby("fecha").agg(b=("bruto", "mean"), c=("clase", "max")); q = C.c.to_numpy() == 1; b = C.b.to_numpy(); w = pd.to_datetime(C.index.astype(str)).dayofweek.to_numpy()
az = np.array([g.permutation(b)[:q.sum()].mean() for _ in range(5000)]); j = b[~q & (w == 3)]; az2 = np.array([g.choice(j, q.sum()).mean() for _ in range(5000)]); print("fechas al azar con el mismo golpe: obs", round(b[q].mean(), 3), "p", round((az >= b[q].mean()).mean(), 4), "| otros jueves", len(j), round(j.mean(), 3), "p", round((az2 >= b[q].mean()).mean(), 4), "| p por 17 reglas", round(1 - (1 - (az >= b[q].mean()).mean()) ** 17, 3))
