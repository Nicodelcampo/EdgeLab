"""Neto de las reglas en los días de DESC que no se habían visto por falta de historial, y qué parte de los días sirve según cuánto dura la operación o la memoria.
K68: excluye — hereda las sesiones de medir.py. Sólo DESC."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque

DIR = Path(__file__).resolve().parent; T = pd.read_pickle(sys.argv[1]); R = {}
T = T[(T.clase == "EVENTO") & ~T.id.str.startswith("L:")]; k = ["id", "fecha", "mercado", "lado"]; a, b = (T[T.historia == h] for h in ("solo_desc", "completa"))
x = b.merge(a[k].assign(v=1), on=k, how="left"); n = x[x.v.isna()]
f = lambda g: dict(ops=len(g), dias=g.fecha.nunique(), neto=round(float(g.R.mean()), 4), t=round(float((d := g.groupby("fecha").R.mean()).mean() / d.std() * len(d) ** .5), 2))
R["dias_perdidos"] = {i: dict(vistos=f(x[(x.id == i) & x.v.notna()]), perdidos=f(g)) for i, g in n.groupby("id") if len(g) > 10}
t = pd.DataFrame({i: dict(n_vistos=v["vistos"]["ops"], neto_vistos=v["vistos"]["neto"], n_perdidos=v["perdidos"]["ops"], neto_perdidos=v["perdidos"]["neto"], t_perdidos=v["perdidos"]["t"]) for i, v in R["dias_perdidos"].items()}).T; print(t.round(3).to_string())
v = t[t.index.str.startswith("V:")]; print("vivas: vistos", v.n_vistos.sum(), "perdidos", v.n_perdidos.sum(), "medias", v.neto_vistos.mean().round(3), v.neto_perdidos.mean().round(3), "positivas en perdidos", int((v.neto_perdidos > 0).sum()), "de", len(v))
s = pd.bdate_range("2006-01-02", "2026-09-30"); q = np.array([a5_bloque(int(z.strftime("%Y%m%d"))) == "DESC" for z in s]); i = np.flatnonzero(q); sig = np.array([np.argmin(np.r_[q[j:], False]) for j in i]); ant = np.array([np.argmin(np.r_[q[:j + 1][::-1], False]) for j in i])
R["cobertura"] = dict(dias=len(i), sale_dentro={str(h): round(float((sig > h).mean()), 3) for h in (1, 5, 10, 20, 60, 120, 250)}, memoria_dentro={str(h): round(float((ant > h).mean()), 3) for h in (1, 10, 20, 50, 60, 100, 200, 250)}); print(R["cobertura"])
(DIR / "DIAS_PERDIDOS.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
