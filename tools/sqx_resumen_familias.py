"""Resumen por celda de las familias de la fábrica SQX: real contra placebo, SÓLO meses DESC de A5 (nunca REP, HOLDOUT ni EMBARGO).

Lee `docs/research/fabrica_sqx_20261130/OPS.csv.gz` (salida de `tools/fabrica_sqx.py ingerir`). Por estrategia: operaciones, neto medio
por operación en puntos (después de la fricción canónica) y t de la media. No elige nada: la selección formal es `fabrica_sqx.py
seleccionar` (la nube), que mira meseta y topes sobre la canasta.

  python tools/sqx_resumen_familias.py F02 G01 F05
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pandas as pd

OPS = Path(__file__).resolve().parents[1] / "docs/research/fabrica_sqx_20261130/OPS.csv.gz"


def resumen(familias):
    o = pd.read_csv(OPS)
    o = o[(o.bloque == "DESC") & o.familia.isin(familias)]
    def t(x):
        return round(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))), 2) if len(x) > 2 and x.std() > 0 else float("nan")
    g = o.groupby(["familia", "estrategia", "nulo"]).neto.agg(ops="size", neto_medio="mean", t=t).round(2).reset_index()
    r = g[~g.nulo].drop(columns="nulo").merge(g[g.nulo].drop(columns="nulo"), on=["familia", "estrategia"], how="left", suffixes=("", "_placebo"))
    return r


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(resumen(sys.argv[1:]).to_string(index=False))
