"""Corre el banco de señales plantadas (handoff 2026-12-11, puntos 2 y 12). Ver docs/research/BANCO_PLANTADO_RESULTADOS_20261211.md.

  python tools/banco_plantado.py banco edgelab.research.reversion_extremos_mc salida.csv [--r0 200 --r1 100]
  python tools/banco_plantado.py sin_mde edgelab.research.reversion_extremos_mc salida.csv
  python tools/banco_plantado.py candidatas edgelab.research.reversion_extremos_mc salida.csv [--reps 2000]
  python tools/banco_plantado.py primas mensual_apertura_cierre.csv salida.csv
  python tools/banco_plantado.py metamodelo candidatas.csv

`primas` lee un CSV propio (índice = mes, columnas = activos, valores = rendimiento apertura→cierre del mes; se bajó de Twelve Data
y NO se versiona: precios crudos fuera del repo). Sólo usa sus meses DESC (`banco_primas.meses_desc`).
"""
from __future__ import annotations

import argparse
import sys
import time
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
warnings.filterwarnings("ignore")

import pandas as pd  # noqa: E402

from edgelab.discovery import banco_plantado as BP  # noqa: E402
from edgelab.discovery import banco_primas as BQ  # noqa: E402
from edgelab.discovery import metamodelo as MM  # noqa: E402

EFECTOS = (0.03, 0.05, 0.07, 0.10, 0.15, 0.25)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["banco", "sin_mde", "candidatas", "primas", "metamodelo"])
    ap.add_argument("entrada")
    ap.add_argument("salida", nargs="?")
    ap.add_argument("--r0", type=int, default=200)
    ap.add_argument("--r1", type=int, default=100)
    ap.add_argument("--reps", type=int, default=2000)
    a = ap.parse_args(argv)
    t0 = time.time()
    if a.modo in ("banco", "sin_mde"):
        P = BP.panel_desde_tabla(a.entrada)
        pr = None if a.modo == "banco" else ["cadena_tablas_sin_mde"]
        if pr is None:
            pr = [p for p in BP.PROTOCOLOS if p != "cadena_tablas_sin_mde"]
        partes = [BP.correr(P, [0.0], a.r0, pr, mundo="neto_cero"), BP.correr(P, [0.0], a.r1 if pr == ["cadena_tablas_sin_mde"] else a.r0, pr)]
        for ef in EFECTOS:
            partes.append(BP.correr(P, [ef], a.r1, pr))
            pd.concat(partes).to_csv(a.salida, index=False)
            print(ef, round(time.time() - t0), flush=True)
        print(BP.resumir(pd.concat(partes)).round(3).to_string())
    elif a.modo == "candidatas":
        BP.candidatas(BP.panel_desde_tabla(a.entrada), a.reps).to_csv(a.salida, index=False)
    elif a.modo == "primas":
        R = BQ.meses_desc(pd.read_csv(a.entrada, index_col=0, parse_dates=True))
        out = []
        for nombre, anios, nv in (("10a_2v", 10, 2), ("todo_2v", None, 2), ("10a_1v", 10, 1)):
            S = BQ.resumir_primas(BQ.correr_primas(R, anios=anios, n_verdaderas=nv))
            S.insert(0, "escenario", nombre)
            out.append(S)
        pd.concat(out).to_csv(a.salida, index=False)
        print(pd.concat(out).round(3).to_string())
    else:
        C = pd.read_csv(a.entrada)
        print(MM.validar_por_familia(C).round(3).to_string())
        print(MM.validar_por_familia(C[C.rango == 1]).round(3).to_string())
        print(MM.coeficientes(C).round(3).to_string())


if __name__ == "__main__":
    main()
