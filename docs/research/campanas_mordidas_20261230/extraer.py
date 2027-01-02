"""K68: delega en `edgelab.sdk.ticks`, que saca la sesión de roll y la siguiente. Volumen por minuto y precio, de ticks reales. Uso: extraer.py CARPETA_TICKS SALIDA MERCADO... La salida es dato privado: nunca al repo."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk.ticks import leer


def minuto_cero(t): x = pd.Timestamp(int(t[len(t) // 2]), unit="ns", tz="UTC").tz_convert("America/New_York"); return ((x + pd.Timedelta("6h")).normalize().tz_localize(None) - pd.Timedelta("6h")).tz_localize("America/New_York").value


def una(X):
    """(minuto desde 18:00, precio, volumen, volumen comprador) sin repetir, y el último precio de cada minuto."""
    mi = np.clip((X["t"] - minuto_cero(X["t"])) // 60_000_000_000, 0, 1439).astype(np.int64); p = X["p"]; k = mi * 1_000_000 + (p - p.min()); u, i = np.unique(k, return_inverse=True); f = np.r_[mi[1:] != mi[:-1], True]
    return u // 1_000_000, u % 1_000_000 + p.min(), np.bincount(i, X["v"]), np.bincount(i, X["v"] * (X["g"] > 0)), mi[f], p[f]


def main(carpeta, salida, mercados):
    for m in mercados:
        L = [(s, *una(X)) for s, X, _ in leer(m, carpeta=Path(carpeta))]; n = [len(x[1]) for x in L]; c = [len(x[5]) for x in L]; j = lambda i, t: np.concatenate([x[i] for x in L]).astype(t)
        np.savez_compressed(Path(salida) / f"{m}_pv.npz", ses=[x[0] for x in L], n=n, nc=c, mi=j(1, np.int16), p=j(2, np.int32), v=j(3, np.int32), c=j(4, np.int32), cm=j(5, np.int16), cp=j(6, np.int32)); print(m, len(L), sum(n), flush=True)


if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.argv[3:])
