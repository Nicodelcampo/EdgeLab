"""FC84 con el panel recortado (`desc`) y con la historia entera (`todo`), mirando siempre los mismos días DESC. K68: no aplica, es cripto.
Uso: python fc84_completa.py desc|todo <carpeta temporal>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT), str(ROOT / "docs/research/opus_cripto_20261222")]
import motor as M  # noqa: E402
import panel as P  # noqa: E402

P.D = ROOT / "data"; P.CA = M.CA = Path(sys.argv[2]) / sys.argv[1]; P.CA.mkdir(parents=True, exist_ok=True); D0 = P.DESC.copy()
if sys.argv[1] == "todo": P.idx = P.G; P.DESC = np.ones(len(P.G), bool)      # los precios de otros bloques entran sólo como pasado del indicador
P.main(); d = M.cargar(); G = d["G"]; r = d["r"].to_numpy(); f = (d["F"] / 6).to_numpy()
E, IV = M.elegibles(d, True); R = M.rasgos(d, E, 84); s = M.triple(R) + .5 * R["FNEG"]; di = pd.DatetimeIndex(sorted(set(G[D0].normalize()))); di = di[di >= "2022-01-01"]
ad = di[pd.Series(np.isfinite(s).sum(1) >= 10, index=G).groupby(G.normalize()).min().reindex(di).astype(bool).to_numpy()]; X = [0, 0, 0]
for ph in range(6):
    W, reb = M.pesos(s, E, IV, 6, 12, 6, ph, 0., False, False); q = M.libro(W, reb, r, f, 1); X = [X[i] + q[i] / 6 for i in range(3)]
print(sys.argv[1], "días", len(ad), "de", len(di), M.resumen(M.diario(G, X[0] + X[1] - X[2] * .001, ad)))
