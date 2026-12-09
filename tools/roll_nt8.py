#!/usr/bin/env python3
"""Cambio de contrato del M1 continuo de NT8 (`MergeNonBackAdjusted`): fechas detectadas y cuánto aporta el salto a operaciones ya medidas.
Módulo: edgelab/metasimu/roll_nt8.py (detector por la hora de reapertura del empalme; K68).
  python tools/roll_nt8.py rolls ES [--datos data/m1nt8]          # fechas, salto y firma; deriva falsa de un comprado por año
  python tools/roll_nt8.py cruces OPS.csv.gz [--datos data/m1nt8]  # R con y sin el salto de roll, por definición e instrumento

`cruces` sólo resta el salto (lado × salto / riesgo inicial) a las operaciones cuya tenencia contiene la sesión de un roll: es
contabilidad sobre operaciones ya registradas; no lee precios fuera de las fechas de esas operaciones. Columnas: fecha, fecha_salida
(YYYYMMDD de sesión), lado, entrada, stop0, R, inst y, opcionales, definicion y bloque.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from edgelab.metasimu.roll_nt8 import CALENDARIO, detectar_rolls  # noqa: E402
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402


def rolls(sym: str, datos: Path) -> pd.DataFrame:
    D = leer_m1nt8(datos / f"{sym}_M1_nonadj_utc.parquet")
    R = detectar_rolls(D, sym)
    R["sesion"] = np.asarray((R.index + pd.Timedelta(hours=6)).normalize().strftime("%Y%m%d"), dtype=int)
    R["salto_rel"] = R["salto"].to_numpy() / D["c"].to_numpy()[R["i"].to_numpy(int) - 1]
    return R


def cruces(ops: pd.DataFrame, datos: Path) -> pd.DataFrame:
    ops = ops.copy()
    ops["salto_R"] = 0.0
    ops["cruza_roll"] = False
    for sym, g in ops.groupby("inst"):
        if sym not in CALENDARIO or not (datos / f"{sym}_M1_nonadj_utc.parquet").exists():
            continue
        R = rolls(sym, datos)
        ses, sal = R["sesion"].to_numpy(), R["salto"].to_numpy()
        for i, row in g.iterrows():
            m = (ses > row["fecha"]) & (ses <= row["fecha_salida"])
            if m.any():
                ops.loc[i, "salto_R"] = row["lado"] * sal[m].sum() / abs(row["entrada"] - row["stop0"])
                ops.loc[i, "cruza_roll"] = True
    ops["R_sin_roll"] = ops["R"] - ops["salto_R"]
    return ops


def _t(x: pd.Series) -> float:
    return float(x.mean() / x.std(ddof=1) * np.sqrt(len(x))) if len(x) > 2 and x.std(ddof=1) > 0 else float("nan")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["rolls", "cruces"])
    ap.add_argument("arg")
    ap.add_argument("--datos", default=str(ROOT / "data/m1nt8"))
    a = ap.parse_args()
    datos = Path(a.datos)
    if a.accion == "rolls":
        R = rolls(a.arg.upper(), datos)
        print(R.to_string())
        y = R.groupby(R.index.year)["salto_rel"].sum()
        print(f"rolls/año {R.groupby(R.index.year).size().median():.0f}; deriva de un comprado sin ajustar {y.mean() * 100:+.2f} %/año")
        return
    o = cruces(pd.read_csv(a.arg), datos)
    claves = [c for c in ("definicion", "inst") if c in o]
    t = o.groupby(claves).apply(lambda g: pd.Series(dict(n=len(g), pct_cruza=100 * g["cruza_roll"].mean(), R=g["R"].mean(),
                                                         R_sin_roll=g["R_sin_roll"].mean(), t=_t(g["R"]), t_sin_roll=_t(g["R_sin_roll"]))))
    print(t.round(4).to_string())
    if "bloque" in o:
        for b, g in o.groupby("bloque"):
            print(f"bloque {b}: R {g['R'].mean():+.4f} → {g['R_sin_roll'].mean():+.4f}; t {_t(g['R']):.2f} → {_t(g['R_sin_roll']):.2f}")


if __name__ == "__main__":
    main()
# K68: ajusta — CLI del detector/ajustador edgelab.metasimu.roll_nt8
