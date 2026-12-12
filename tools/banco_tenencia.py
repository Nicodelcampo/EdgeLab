#!/usr/bin/env python3
"""Banco de señales plantadas de tenencia overnight y multi-día (2026-12-12): corre las réplicas y escribe los agregados.

Calibración del PROCESO, 0 pruebas en el registro global (plan: docs/research/banco_tenencia_20261212/PLAN.md). La entrada es el
CSV de momentos por sesión DESC que saca el notebook privado de Kaggle armado por tools/kaggle_banco_tenencia_20261212.py.

  python tools/banco_tenencia.py --entrada momentos_desc.csv.gz [--rapido]
"""
from __future__ import annotations

import argparse
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import costos  # noqa: E402
from edgelab.discovery import banco_tenencia as B  # noqa: E402

PLAN = "docs/research/banco_tenencia_20261212/PLAN.md"
SALIDA = ROOT / "docs/research/banco_tenencia_20261212"
EFECTOS = (0.05, 0.10, 0.20, 0.30)
_P = None


def _init(P):
    global _P
    _P = P


def _correr(a):
    return B.replica(_P, *a[:5], n_placebo=a[5])


def costos_pts() -> dict:
    with costos.estimados_permitidos(PLAN):
        return {m: costos.friccion_rt_puntos(m, "base") for m in B.MERCADOS}


def control_costo(P: B.Panel) -> pd.DataFrame:
    """Costo medio en desvíos del horizonte por mercado: un día de cierre a cierre, overnight (16:00 → 09:30) y cinco días."""
    cum = B._acum(P, np.ones(P.n_dias), None)
    filas = []
    for k, m in enumerate(P.mercados):
        d = np.arange(1, P.n_dias - 5)
        for nombre, b0, b1 in (("dia", 4 * (d - 1) + 3, 4 * d + 3), ("overnight", 4 * (d - 1) + 2, 4 * d + 0),
                               ("cinco_dias", 4 * (d - 1) + 3, 4 * (d + 4) + 3)):
            o = B.Ops(b0, b1, np.full(len(d), k), np.ones(len(d)), d)
            _, c, ok = B.rendimiento(P, o, cum)
            filas.append(dict(mercado=m, clase=B.CLASE_DE[m], tenencia=nombre, costo_desvios=float(np.median(c[ok]))))
    return pd.DataFrame(filas)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--entrada", required=True)
    ap.add_argument("--rapido", action="store_true", help="pocas réplicas, para probar")
    ap.add_argument("--procesos", type=int, default=4)
    a = ap.parse_args(argv)
    T = pd.read_csv(a.entrada)
    P = B.armar_panel(T, costos_pts())
    n_nulo, n_ef, n_pl = (10, 5, 20) if a.rapido else (200, 100, 200)
    tareas = []
    for fam in B.FAMILIAS:
        for mundo in ("neto_cero", "realista"):
            for alc in ("mercado", "clase"):
                tareas += [(fam, mundo, 0.0, alc, 10_000 * len(tareas) + i, n_pl) for i in range(n_nulo // 2)]
        for e in EFECTOS:
            for alc in ("mercado", "clase"):
                base = len(tareas)
                tareas += [(fam, "realista", e, alc, 7_000_000 + 1_000 * base + i, n_pl) for i in range(n_ef)]
    print(f"{P.n_dias} sesiones DESC, {P.n_meses} meses, {len(tareas)} réplicas", flush=True)
    with Pool(a.procesos, initializer=_init, initargs=(P,)) as pool:
        R = pd.DataFrame(pool.map(_correr, tareas, chunksize=8))
    SALIDA.mkdir(parents=True, exist_ok=True)
    suf = "_rapido" if a.rapido else ""
    R.to_csv(SALIDA / f"replicas{suf}.csv.gz", index=False)
    cols = ["efecto_medido", "cadena_r2_detecta", "cadena_r2_algun_falso", "cadena_r2_congela_plantada", "cadena_r2_cortadas_potencia",
            "cadena_sin_puertas_detecta", "cadena_sin_puertas_algun_falso", "cadena_sin_puertas_congela_plantada",
            "e0_exacto", "e0_exacto_info", "e0_corrido", "e0_corrido_info", "n_ops_plantada", "costo_plantada"]
    res = R.groupby(["familia", "mundo", "alcance", "efecto"])[cols].mean().reset_index()
    res["n"] = R.groupby(["familia", "mundo", "alcance", "efecto"]).size().to_numpy()
    res.round(4).to_csv(SALIDA / f"resumen{suf}.csv", index=False)
    control_costo(P).round(4).to_csv(SALIDA / f"control_costo{suf}.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(res.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
