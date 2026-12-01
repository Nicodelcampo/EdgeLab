#!/usr/bin/env python3
"""Tanda 4 de la fábrica SQX (ADENDA_V4): corre en lote, por símbolo, las 48 estrategias de PLAN_T4.csv (o sus placebos NULO_).
Índices sobre FUTUROS reales de NT8 (FUT_*_EST7, 2006+); petróleo, gas, plata y cobre sobre sus clones EST+07; oro y FX sobre los
símbolos EST+07 de Dukascopy. Toda la historia de cada símbolo (SQX_DESDE=2003.6.1) hasta el tope del holdout terminal.

  python tools/sqx_tanda_t4.py <corrida> [familias=todas] [instrumentos=todos]
"""
from __future__ import annotations

import csv
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sqx_correr_familia import SQX_DIR  # noqa: E402
import sqx_lote as LOTE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CLAVE = {"NQ": "FUT_NQ", "ES": "FUT_ES", "YM": "FUT_YM", "RTY": "FUT_RTY", "GC": "GC", "SI": "SI_EST7", "CL": "CL_EST7", "HG": "HG_EST7",
         "NG": "NG_EST7", "EURUSD": "EURUSD", "GBPUSD": "GBPUSD", "USDJPY": "USDJPY"}


def main(corrida, familias="", instrumentos="", pre=""):
    os.environ["SQX_DESDE"] = "2003.6.1"
    filas = list(csv.DictReader(open(ROOT / "docs/research/fabrica_sqx_20261130/PLAN_T4.csv", encoding="utf-8")))
    if familias: filas = [r for r in filas if r["familia"] in familias.split(",")]
    for inst in sorted({r["instrumento"] for r in filas}):
        if instrumentos and inst not in instrumentos.split(","): continue
        lote = SQX_DIR / f"user/mcp-work/lote_t4_{inst}"
        if lote.exists(): shutil.rmtree(lote)
        lote.mkdir(parents=True)
        for r in filas:
            p = SQX_DIR / "user/mcp-work/fabrica" / r["familia"] / f"{pre}{r['estrategia']}.sqx"
            if r["instrumento"] == inst: shutil.copy(p, lote / p.name)
        sys.argv = ["sqx_lote.py"]
        LOTE.main(CLAVE[inst], f"user/mcp-work/lote_t4_{inst}", str(ROOT / "sqx/fabrica" / f"{corrida}_{inst}"))
        print("listo", inst, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
