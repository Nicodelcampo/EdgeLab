"""Seguir el movimiento que el propio mercado ya trae: ¿se cobra? Se elige en unos años y se mide en los otros. 15 futuros, sólo DESC. Uso: impulso.py
K68: excluye — hereda las sesiones limpias de `cruces.uno`."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import cruces as C
from edgelab.sinapsis import neuronas as NE

UMBRALES = (.7, 1.3)


def t(x): x = pd.Series(x).dropna(); return f"{x.mean():+.3f} (t {x.mean() / x.std() * len(x) ** .5:+.1f}, n {len(x)})" if len(x) > 5 else "pocas"


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: B = {r[0]: r[1:] for r in ex.map(C.uno, C.MK)}
    G = {}
    for s, (ses, S, R) in B.items():
        for (h, w), z in S.items():
            for (h2, o), (x, k) in R.items():
                if h2 != h: continue
                for u in UMBRALES: G[s, h, w, o, u] = pd.Series(np.where(np.abs(z) > u, np.sign(z) * x - k, np.nan), ses)
    N = pd.DataFrame(G).sort_index(); N = N[N.notna().any(axis=1)]; y = N.index // 10000; K = pd.DataFrame({k: pd.Series(B[k[0]][2][k[1], k[3]][1], B[k[0]][0]) for k in N}).reindex(N.index)
    print("celdas", N.shape[1], "| neto medio", round(N.stack(list(range(5)), future_stack=True).mean(), 4), "| bruto medio", round((N + K).stack(list(range(5)), future_stack=True).mean(), 4))
    b = (N + K).mean(); print("bruto medio por mercado", b.groupby(level=0).mean().round(3).to_dict()); print("por hora", b.groupby(level=1).mean().round(3).to_dict()); print("por ventana", b.groupby(level=2).mean().round(3).to_dict(), "por salida", b.groupby(level=3).mean().round(3).to_dict(), "por umbral", b.groupby(level=4).mean().round(3).to_dict())
    def tt(X): n = X.notna().sum(); return (X.mean() / X.std() * np.sqrt(n)).where(n >= 80)
    M = {"pares": y % 2 == 0, "impares": y % 2 == 1, "hasta 2016": y <= 2016, "desde 2017": y > 2016}
    for a, c in (("pares", "impares"), ("impares", "pares"), ("hasta 2016", "desde 2017")):
        e, f = tt(N[M[a]]), N[M[c]]; print(f"elige en {a}, mide en {c}: correlación entre celdas", round(e.corr(tt(f)), 2), "en bruto", round(tt((N + K)[M[a]]).corr(tt((N + K)[M[c]])), 2))
        for n in (1, 5, 15): m = e.dropna().groupby(level=0).idxmax(); q = m[e[m.to_list()].to_numpy() > 0].to_list(); q = sorted(q, key=lambda k: -e[k])[:n]; print("   mejor celda de cada mercado, los", n, "mejores:", t(f[q].mean(axis=1)), q[:5])
    Z, _ = NE.cargar(Path(C.__file__).resolve().parents[3]); v = [k for k in Z if "vix" in k.lower()]; print("estados de miedo:", v)
    base = {"NQ 10:00 desde la apertura": ("NQ", 600, 9999, 9999, .7), "yen 09:30": ("6J", 570, 9999, 9999, .7), "oro 03:00": ("GC", 180, 9999, 9999, .7), "plata 03:00": ("SI", 180, 9999, 9999, .7), "petróleo 10:30 (3 h)": ("CL", 630, 180, 9999, .7)}
    for nom, k in base.items():
        x = N[k]; print(nom, "| neto", t(x), "| 2020+", t(x[y >= 2020]), "| 2025+", t(x[y >= 2025]), "|", {w: t(x[Z[w].reindex(x.index) > 0]) for w in v[:4]})
    c = N[list(base.values())].mean(axis=1); print("las cinco juntas", t(c), "2020+", t(c[y >= 2020]), "sin 10 mejores", t(c.sort_values()[:c.notna().sum() - 10]), "\n", c.groupby(y).agg(["count", "mean", "sum"]).round(3).T.to_string())
