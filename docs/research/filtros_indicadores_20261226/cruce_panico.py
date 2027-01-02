"""Paso 8: cuánto de la «caída limpia» es PÁNICO, y si sumar el camino libre mejora a PÁNICO. Uso: cruce_panico.py <carpeta del paso 1>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

A = Path(__file__).resolve().parent; a = pd.read_csv(A / "caida_limpia_ops.csv.gz"); a["neto"] = a["s15:55"] - a.costo; c = Path(sys.argv[1])
T, X = (pd.concat([pd.read_parquet(c / f"{p}_{s}.parquet") for s in ("NQ", "ES", "YM", "RTY", "EMD")], ignore_index=True) for p in "TX"); T["neto"] = T.bruto - T.costo; m = T.regla.eq("PANICO"); s = set(T.ses[m]); limpia = (X["PIVOTES_M15:libre"] >= 0.5) & (X["PERFIL:poc_de_ayer"] < 0)


def f(n, q): g = q.groupby("ses").neto.sum(); print(f"{n:45s} ops {len(q):4d} noches {q.ses.nunique():4d} neto {q.neto.mean():+.3f} t {g.sum() / np.sqrt((g ** 2).sum()):+.2f}")


e = a.ses.isin(s); print("noches de PÁNICO", len(s), "| de caída limpia", a.ses.nunique(), "| en común", len(s & set(a.ses))); f("caída limpia, en PÁNICO", a[e]); f("caída limpia, fuera de PÁNICO", a[~e]); f("PÁNICO con caída limpia", T[m & limpia]); f("PÁNICO sin caída limpia", T[m & ~limpia])
for x, y in ((2006, 2013), (2014, 2019), (2020, 2021), (2022, 2026)): f(f"caída limpia fuera de PÁNICO {x}-{y}", a[~e & (a.ses // 10000).between(x, y)])
f("caída limpia 2022-2026", a[a.ses > 20220000]); f("caída limpia 2020-2026", a[a.ses > 20200000]); f("PÁNICO 2022-2026", T[m & (T.ses > 20220000)])
