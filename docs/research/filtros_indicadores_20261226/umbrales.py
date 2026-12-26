"""Paso 5: las pistas con umbrales fijos y redondos (nada elegido con la muestra), por estrategia y por época. Uso: umbrales.py <carpeta del paso 1>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

c = Path(sys.argv[1]); s = sorted(f.stem[2:] for f in c.glob("T_*.parquet")); T, X = (pd.concat([pd.read_parquet(c / f"{p}_{q}.parquet") for q in s], ignore_index=True) for p in "TX"); pd.set_option("display.width", 230, "display.max_columns", 40)
T["neto"] = T.bruto - T.costo; T["año"] = T.ses // 10000; meses = T.ses.floordiv(100).nunique()
F = {}
for q in (0, 1, 2): F[f"hasta {q} máximos M15 encima"] = X["PIVOTES_M15:cuantas_adelante"] <= q
for q in (0.25, 0.5, 1.0): F[f"camino libre M15 {q}"] = X["PIVOTES_M15:libre"] >= q
for q in (0.0, -0.25, -0.5): F[f"bajo el precio más operado de ayer {q}"] = X["PERFIL:poc_de_ayer"] < q
for q in (0.0, 0.25, 0.5, 1.0): F[f"falta al borde del área {q}"] = X["PERFIL:falta_al_borde_del_area"] > q
F["camino libre 0.5 y bajo el precio más operado"] = F["camino libre M15 0.5"] & F["bajo el precio más operado de ayer 0.0"]; F["camino libre 0.5 y arriba del precio más operado"] = F["camino libre M15 0.5"] & ~F["bajo el precio más operado de ayer 0.0"]; F["hasta 1 máximo y bajo el precio más operado"] = F["hasta 1 máximos M15 encima"] & F["bajo el precio más operado de ayer 0.0"]
for q in (0.0, 0.2): F[f"volumen 30 min sobre lo habitual {q}"] = X["VOLUMEN:relativo_30"] > q
for q in (0.6, 0.8, 1.0): F[f"rango gastado {q}"] = X["PRECIO:rango_gastado"] > q


def t_dias(a, b):
    """t de la diferencia entre lo que pasa el filtro (a) y lo que no (b), agrupando por día."""
    y = pd.concat([a.neto - a.neto.mean(), -(b.neto - b.neto.mean()) * len(a) / max(len(b), 1)]).groupby(pd.concat([a.ses, b.ses])).sum(); return (a.neto.mean() - b.neto.mean()) / (np.sqrt((y ** 2).sum()) / len(a))


out = []
for fam in ("noche o varios días", "reversión", "ruptura"):
    m = (T.tipo == "auditada") & (T.familia == fam); t = T[m]; t = t.sort_values("m_ent").drop_duplicates(["ses", "mercado", "lado"])
    for k, f in F.items():
        f = f[t.index]; a, b = t[f], t[~f]
        if min(len(a), len(b)) < 40: continue
        e = {f"{x}-{y}": (a.neto[a["año"].between(x, y)].mean(), b.neto[b["año"].between(x, y)].mean()) for x, y in ((2006, 2013), (2014, 2019), (2020, 2026))}; por = []
        for g, h in T[m].groupby("regla"):
            z = F[k][h.index]
            if z.sum() >= 20 and (~z).sum() >= 20: por.append(h.neto[z].mean() > h.neto[~z].mean())
        out.append(dict(familia=fam, filtro=k, pasan=len(a), queda=len(a) / len(t), neto_pasan=a.neto.mean(), neto_no=b.neto.mean(), neto_todas=t.neto.mean(), t=t_dias(a, b), total_pasan=a.neto.sum(), total_todas=t.neto.sum(), a_favor=f"{sum(por)}/{len(por)}", **{q: f"{v[0]:+.2f} / {v[1]:+.2f}" for q, v in e.items()}))
R = pd.DataFrame(out); print(R.round(3).to_string(index=False)); R.to_csv(Path(__file__).with_name("umbrales.csv"), index=False, float_format="%.4f")
