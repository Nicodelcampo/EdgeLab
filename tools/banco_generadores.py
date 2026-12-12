"""Mini-Builder y SQX sobre el banco de señales plantadas (complemento de tools/banco_plantado.py, PR 210).

  python tools/banco_generadores.py edgelab.research.reversion_extremos_mc salida.csv [--r0 200 --r1 100]
  python tools/banco_generadores.py --resumir salida1.csv salida2.csv ...

Mismos mundos que el banco de PR 210 (misma semilla, mismos efectos, misma partición pseudo-DESC/pseudo-REP): las cifras se comparan
de a pares con docs/research/banco_plantado_20261211/resumen_banco.csv. Diseño fijado antes de correr en
docs/research/BANCO_GENERADORES_PREREGISTRO_20261211.md.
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
from edgelab.discovery import banco_generadores as BG  # noqa: E402

EFECTOS = (0.03, 0.05, 0.07, 0.10, 0.15, 0.25)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada", nargs="+")
    ap.add_argument("--salida")
    ap.add_argument("--r0", type=int, default=200)
    ap.add_argument("--r1", type=int, default=100)
    ap.add_argument("--resumir", action="store_true")
    ap.add_argument("--tramos", default=None, help="índices de tramos a correr, p. ej. 2,3,4 (0 nulo neto_cero, 1 nulo realista, 2-7 efectos)")
    a = ap.parse_args(argv)
    if a.resumir:
        print(BP.resumir(pd.concat([pd.read_csv(f) for f in a.entrada])).round(3).to_string())
        return
    t0 = time.time()
    P = BP.panel_desde_tabla(a.entrada[0])
    pr = list(BG.PROTOCOLOS)
    partes = []
    tramos = [(0.0, "neto_cero", a.r0), (0.0, "realista", a.r0)] + [(e, "realista", a.r1) for e in EFECTOS]
    if a.tramos:  # mismas semillas por (efecto, rep, mundo): partir en tramos da filas idénticas a la corrida entera
        tramos = [tramos[int(i)] for i in a.tramos.split(",")]
    for ef, mundo, reps in tramos:
        partes.append(BP.correr(P, [ef], reps, pr, mundo=mundo))
        pd.concat(partes).to_csv(a.salida, index=False)
        print(P.familia, mundo, ef, round(time.time() - t0), flush=True)
    print(BP.resumir(pd.concat(partes)).round(3).to_string())


if __name__ == "__main__":
    main()
