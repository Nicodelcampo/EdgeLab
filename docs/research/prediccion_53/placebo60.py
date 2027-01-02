"""Referencia combinatoria descriptiva, sin presuponer independencia de los eventos."""

from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent


def reference(x):
    sums = np.zeros(1)
    wins = np.zeros(1, dtype=int)
    for _, g in x.groupby([x.fecha.str[:4], x.signal > 0]):
        k = int(g.filtro.sum())
        vals = np.array(list(combinations(g.inverso, k)))
        sums = np.add.outer(sums, vals.sum(axis=1)).ravel()
        wins = np.add.outer(wins, (vals > 0).sum(axis=1)).ravel()
    y = x[x.filtro].inverso
    return {
        "combinaciones": len(sums),
        "alcanza_media": int((sums >= y.sum() - 1e-8).sum()),
        "alcanza_aciertos": int((wins >= (y > 0).sum()).sum()),
        "sin_dos_mejores": y.sort_values().iloc[:-2].mean(),
    }


if __name__ == "__main__":
    x = pd.read_csv(ROOT / "eventos60.csv").query("regla=='extremo_giro'")
    pd.DataFrame([reference(x)]).to_csv(ROOT / "placebo60.csv", index=False)
