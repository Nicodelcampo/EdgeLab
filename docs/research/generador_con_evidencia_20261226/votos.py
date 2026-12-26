"""La familia «comprar la caída en índices» como una sola regla: tamaño según cuántas de las 12 formas avisan. DESC 2006-2026 y ETF 1993-2005. Uso: votos.py <carpeta de Yahoo>.
K68: excluye — una operación no se abre si dentro del tope cae un cambio de contrato."""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import generar as G


def formas(t): return sum(np.mean([fn(t, p).to_numpy(float) for p in ps], axis=0) for fn, ps in G.FORMAS.values())      # 0 a 12


def caida_max(x): c = x.cumsum(); return float((c.cummax().clip(lower=0) - c).max())


def resumen(n, d, o, mer):
    d = d.dropna(); y = d.index.to_numpy() // 10000; j = pd.concat([d, mer], axis=1).dropna(); q = np.unique(d.index // 100).size
    return dict(regla=n, ops_mes=len(o) / q, neto=(o[:, 1] - o[:, 2]).mean(), por_mes=d.groupby(d.index // 100).sum().mean(), sharpe=G.sh(d), sin_mercado=G._alfa(j.iloc[:, 0].to_numpy(), np.c_[j.iloc[:, 1], np.ones(len(j))]), pares=G.sh(d[y % 2 == 0]), impares=G.sh(d[y % 2 == 1]), desde2020=G.sh(d[y >= 2020]) if y.max() >= 2020 else np.nan, caida_max=caida_max(d), peor_dia=d.min())


def main():
    pd.set_option("display.width", 230, "display.max_rows", 200, "display.max_columns", 30); C = sys.argv[1]
    with ProcessPoolExecutor(3) as ex: T = G.preparar(dict(ex.map(G.futuro, G.US4)))
    V = G.preparar({s: G.etf(C, s) for s in G.ETF}); L = []
    for epoca, X in (("2006-2026", T), ("1993-2005 ETF", V)):
        v = {s: formas(t) for s, (t, _) in X.items()}; mer, _ = G.siempre(X); print(epoca, "neto de comprar según cuántas formas avisan (sin quitar superpuestas)")
        P = pd.concat([pd.DataFrame(dict(v=v[s], r=g.sum(1), ok=(t.ok & t.cabe).to_numpy(), f=t.index)) for s, (t, g) in X.items()]); P = P[P.ok]; b = pd.cut(P.v, [-1, .01, 1, 2, 3, 4, 6, 12]); print(P.groupby(b, observed=True).agg(n=("r", "size"), neto=("r", "mean")).round(3).T.to_string())
        for m in (1, 2, 3, 4, 5, 6): d, o = G.correr(X, {s: v[s] >= m for s in X}); L.append(dict(epoca=epoca, **resumen(f"{m} formas o más", d, o, mer)))
        for m in (2, 3, 4): d, o = G.correr(X, {s: (v[s] >= m) & (t.vix >= 1).to_numpy() for s, (t, _) in X.items()}); L.append(dict(epoca=epoca, **resumen(f"{m} o más con VIX sobre su media", d, o, mer)))
        R, O = G.reglas(X); d = R.mean(axis=1); L.append(dict(epoca=epoca, **resumen("promedio de las 36", d, np.concatenate(list(O.values())), mer))); L[-1]["ops_mes"] = np.nan
    Z = pd.DataFrame(L); print(Z.round(2).to_string(index=False)); Z.round(4).to_csv(Path(__file__).parent / "VOTOS.csv", index=False, lineterminator="\n")


if __name__ == "__main__": main()
