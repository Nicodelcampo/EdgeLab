"""Lo único a favor: energía. Por mercado, mitades, hora, umbral y contra el azar. Uso: energia.py <matrices>. Mirado después de `prediccion.py`."""
# K68: ajusta — matrices con el salto de contrato quitado.
import sys
import numpy as np, pandas as pd
import prediccion as X
T = pd.concat([X.uno((s, sys.argv[1])) for s in ("CL", "NG")], ignore_index=True); T["neto"] = T.bruto - T.costo; ra = lambda c: T.groupby(["sym", "hora"])[c].rank(pct=True); T["comp"] = ra("picos") + ra("extremo") + ra("ayer"); T["k"] = T.groupby(["sym", "hora"]).comp.rank(pct=True); y = T.dia // 10000; L = []; t = X.t
for h in ("08:20", "09:30", "todas"):
    b = (T.hora == h) if h != "todas" else T.hora.notna()
    for s in ("CL", "NG", "las dos"):
        q = b & ((T.sym == s) if s != "las dos" else True); f = lambda w: T.neto[q & w].groupby(T.dia[q & w]).mean(); a, z = f(T.k > .5), f(T.k <= .5); L.append(dict(hora=h, sym=s, ops=int((q & (T.k > .5)).sum()), con=a.mean(), t=t(a), sin=z.mean(), impar=f((T.k > .5) & (y % 2 == 1)).mean(), par=f((T.k > .5) & (y % 2 == 0)).mean(), antes2016=f((T.k > .5) & (y < 2016)).mean(), desde2016=f((T.k > .5) & (y >= 2016)).mean(), terc_bajo=f(T.k <= 1 / 3).mean(), medio=f((T.k > 1 / 3) & (T.k <= 2 / 3)).mean(), alto=f(T.k > 2 / 3).mean(), sin10=np.sort(a)[:-10].mean()))
print(pd.DataFrame(L).round(3).to_string(index=False))
