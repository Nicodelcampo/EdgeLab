"""Por dentro de la variante que empata el costo: 20 días, vacío con pared hacia el POC, al cierre. Sin tocar umbrales. Uso: mirar.py <carpeta de eventos grandes>."""
# K68: ajusta — eventos armados con matrices sin el salto de contrato.
import sys
from pathlib import Path
import numpy as np, pandas as pd
import medir as E
GR = {"índices": ("ES", "NQ", "YM", "RTY", "EMD"), "metales": ("GC", "SI", "HG"), "energía": ("CL", "NG"), "bonos": ("ZN", "ZB"), "divisas": ("6E", "6B", "6J")}; g = {s: k for k, v in GR.items() for s in v}


def linea(nm, X):
    if len(X) < 15: print(f"{nm:34s} n {len(X)}"); return
    a = X.assign(neto=X.b4 - X.c4, n=1.).groupby("fecha")[["n", "b4", "neto"]].sum(); b, tb = E.t_dia(a.n, a.b4); m, tn = E.t_dia(a.n, a.neto); o = a.neto.sort_values(); s5 = o[:-5].sum() / a.n[o.index[:-5]].sum(); print(f"{nm:34s} n {len(X):5d} días {len(a):4d} bruto {b:+.3f} (t {tb:+.1f}) costo {X.c4.mean():.3f} neto {m:+.3f} (t {tn:+.1f}) sin 5 mejores días {s5:+.3f}")


L = []
for f in sorted(Path(sys.argv[1]).glob("*.parquet")):
    T = pd.read_parquet(f); T = T[T.perfil == "20 días"]
    for med in E.MED:
        q = E.reglas(T, med); L.append(T[q["PARED_SIEMPRE"]].assign(med=med, tramo=q["PARED"][q["PARED_SIEMPRE"]]))
X = pd.concat(L); X["g"] = X.sym.map(g); X["y"] = X.fecha // 10000; V = X[X.med == "volumen"]
print("== volumen contra controles, toda la historia y desde 2020")
for m in E.MED: linea(m, X[X.med == m]); linea(m + ", desde 2020", X[(X.med == m) & (X.y >= 2020)])
for nm, c in (("grupo", "g"), ("mercado", "sym")):
    print("==", nm); [linea(f"{k}", z) for k, z in V.groupby(c)]; [linea(f"{k}, desde 2020", z) for k, z in V[V.y >= 2020].groupby(c)]
print("== año"); [linea(str(k), z) for k, z in V.groupby("y")]
print("== lado y hora"); [linea(f"lado {k:+.0f}", z) for k, z in V.groupby("lado")]; [linea(str(k), z) for k, z in V.groupby(pd.cut(V["min"], [-361, 119, 479, 569, 719, 945]), observed=True)]
print("== primera señal por mercado y día"); P = V.sort_values("min").drop_duplicates(["sym", "fecha"]); linea("primera", P); linea("primera, desde 2020", P[P.y >= 2020]); N = X[(X.med == "normal")].sort_values("min").drop_duplicates(["sym", "fecha"]); linea("primera, zona normal, desde 2020", N[N.y >= 2020])
print("== distancia al POC en zonas"); [linea(str(k), z) for k, z in V.groupby(pd.cut(V.poc, [0, 1, 3, 20]), observed=True)]
print("episodios separados (racha del mismo mercado sin hueco de 10 días):", int(sum((pd.to_datetime(z.fecha.drop_duplicates().astype(str)).sort_values().diff().dt.days.fillna(99) > 10).sum() for _, z in V.groupby("sym"))))
