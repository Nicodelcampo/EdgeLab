"""¿Cuántas de las fichas intradía ya medidas son una apuesta que ya gastó su lectura? Uso: medir.py REPASO_OPS.parquet (de `python -m edgelab en-cuenta --ops`).
K68: excluye — sólo lee operaciones ya armadas por las fichas. Sólo DESC."""
import sys
from collections import Counter

import numpy as np
import pandas as pd

from edgelab.sdk import ya_leidas as Y

o = pd.read_parquet(sys.argv[1]); o = o[o.clase == "EVENTO"]; g = np.random.default_rng(5); q = {}; azar = []
for i, (k, d) in enumerate(o.groupby("ficha")):
    s = Y.por_dia(d, "bruto")
    if len(s) < Y.MIN_DIAS: continue
    q[k] = Y.comparar(s, k=1)[0]
    if i % 12 == 0:
        fechas = np.arange(len(s)); azar.append(Y.comparar(pd.Series(g.permutation(s.to_numpy()), index=s.index[fechas]), k=1)[0][1])
c = pd.Series({k: v[1] for k, v in q.items()}); de = pd.Series({k: v[0].split("|")[-1] for k, v in q.items()})
print(f"{o.ficha.nunique()} fichas, {len(c)} con {Y.MIN_DIAS} días o más; se parece a una leída {(c >= Y.PARECIDA).mean():.0%}; la misma apuesta {(c >= Y.MISMA).mean():.0%}")
print(f"azar (mismos días, ganancias mezcladas), {len(azar)} fichas: mediana {np.median(azar):.2f}, 95 % {np.quantile(azar, .95):.2f}, máximo {max(azar):.2f}")
print("la misma apuesta que:", Counter(de[c >= Y.MISMA]).most_common(12)); print("lotes de las que no se parecen a nada:", Counter(k.split("|")[0] for k in c.index[c < Y.PARECIDA]).most_common(12))
