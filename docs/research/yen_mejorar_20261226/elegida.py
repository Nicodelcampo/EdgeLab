"""Compara la regla publicada de YEN_PAGO con la mejorada (calendario bancario japonés y stop), sólo DESC, operación por operación. K68: excluye — motor de fichas."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT), str(Path(__file__).parent)]
from edgelab.sdk import calendario_japon as J  # noqa: E402
from edgelab.sdk import fichas as F, senales as S  # noqa: E402
from mejorar import FICHA  # noqa: E402

M = S.cargar_con_pasado("6J"); P = J.dias_de_pago(2006, 2026); g = np.random.default_rng(1)
B = F.operar(M, FICHA, detalle=True); pub = B[B.clase == "EVENTO"].set_index("fecha").R; jp = B[B.fecha.isin(P)].set_index("fecha")
print("publicada", len(pub), round(pub.mean(), 4), "desvío", round(pub.std(), 3), "peor", round(pub.min(), 2))
for st in (.25, .35, .5, .75):
    x = F.operar(M, {**FICHA, "stop_atr": st}, detalle=True).set_index("fecha"); x = x[x.index.isin(P)]; r = x.R * st; d = (r - jp.R.reindex(r.index)).to_numpy(); b = d[g.integers(0, len(d), (4000, len(d)))].mean(1); y = r.index.to_numpy() // 10000
    print(f"stop {st}: neto {r.mean():+.4f} t {r.mean() / r.std() * len(r) ** .5:.2f} desvío {r.std():.3f} peor {r.min():.2f} | contra sin stop {d.mean():+.4f} [{np.percentile(b, 5):+.4f}, {np.percentile(b, 95):+.4f}] | tocados {np.mean(np.abs(d) > 1e-9):.0%} | ≤2012 {r[y <= 2012].mean():+.3f} 13-19 {r[(y > 2012) & (y < 2020)].mean():+.3f} 2020+ {r[y >= 2020].mean():+.3f} | sin 10 mejores {np.sort(r)[:-10].mean():+.3f}")
