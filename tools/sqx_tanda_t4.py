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
PLAN = os.environ.get("SQX_PLAN", "PLAN_T4.csv")            # tanda 5: SQX_PLAN=PLAN_T5.csv y SQX_PREFIJO=T5
PREF = os.environ.get("SQX_PREFIJO", "T4")
CLAVE = {"NQ": "FUT_NQ", "ES": "FUT_ES", "YM": "FUT_YM", "RTY": "FUT_RTY", "GC": "GC", "SI": "SI_EST7", "CL": "CL_EST7", "HG": "HG_EST7",
         "NG": "NG_EST7", "EURUSD": "EURUSD", "GBPUSD": "GBPUSD", "USDJPY": "USDJPY"}


def main(corrida, familias="", instrumentos="", pre=""):
    os.environ["SQX_DESDE"] = "2003.6.1"
    filas = list(csv.DictReader(open(ROOT / ("docs/research/fabrica_sqx_20261130/" + PLAN), encoding="utf-8")))
    if familias: filas = [r for r in filas if r["familia"] in familias.split(",")]
    for inst in sorted({r["instrumento"] for r in filas}):
        if instrumentos and inst not in instrumentos.split(","): continue
        lote = SQX_DIR / f"user/mcp-work/lote_{PREF.lower()}_{inst}"
        if lote.exists(): shutil.rmtree(lote)
        lote.mkdir(parents=True)
        for r in filas:
            p = SQX_DIR / "user/mcp-work/fabrica" / r["familia"] / f"{pre}{r['estrategia']}.sqx"
            if r["instrumento"] == inst: shutil.copy(p, lote / p.name)
        sys.argv = ["sqx_lote.py"]
        LOTE.main(CLAVE[inst], f"user/mcp-work/lote_{PREF.lower()}_{inst}", str(ROOT / "sqx/fabrica" / f"{corrida}_{inst}"))
        print("listo", inst, flush=True)
        import sqx_vivo; sqx_vivo.main()                 # resultados en vivo tras cada lote
    return 0




INSTRUMENTO = {"GC": "XAUUSD_dukascopy", "EURUSD": "EURUSD_dukascopy", "GBPUSD": "GBPUSD_dukascopy", "USDJPY": "USDJPY_dukascopy"}


def placebos(desde, hasta, instrumentos=""):
    """Placebo de la tanda 4: por instrumento y semilla sintetiza el placebo `barras` del símbolo real (export de SQX → sqx_placebo_local),
    lo importa y corre en lote los NULO_ de las 48. Salida: sqx/fabrica/T4_<INST>_nulo_s<k> (la ingesta toma la semilla del nombre)."""
    import sqx_placebo_local as PL
    from sqx_placebo_semillas import _existe, esperar_import
    from sqx_plantillas import SIMBOLO
    from sqx_correr_familia import llamar
    os.environ["SQX_DESDE"] = "2003.6.1"
    filas = list(csv.DictReader(open(ROOT / ("docs/research/fabrica_sqx_20261130/" + PLAN), encoding="utf-8")))
    for inst in sorted({r["instrumento"] for r in filas}):
        if instrumentos and inst not in instrumentos.split(","): continue
        sym = SIMBOLO[CLAVE[inst]]
        csvp = SQX_DIR / "user/mcp-work/csv" / f"{sym}-M1-.csv"
        lote = SQX_DIR / f"user/mcp-work/lote_{PREF.lower()}n_{inst}"
        if lote.exists(): shutil.rmtree(lote)
        lote.mkdir(parents=True)
        for r in filas:
            if r["instrumento"] == inst: shutil.copy(SQX_DIR / "user/mcp-work/fabrica" / r["familia"] / f"NULO_{r['estrategia']}.sqx", lote)
        for s in range(int(desde), int(hasta) + 1):
            salida_s = ROOT / "sqx/fabrica" / f"{PREF}_{inst}_nulo_s{s}"
            if (salida_s / "resumen_lote.json").exists():
                print("ya listo (skip)", inst, "semilla", s, flush=True)
                continue
            from sqx_reiniciar import asegurar_memoria
            asegurar_memoria()
            nom = f"NULO_{sym}_M1_b{s}"
            if not _existe(nom):
                if not csvp.exists(): llamar("export_data_csv", {"symbols": sym, "timeframe": "M1", "waitSeconds": 300})
                PL.main(str(csvp), sym, INSTRUMENTO.get(inst, "USATECH.IDX_dukascopy"), s, "barras")
                esperar_import(nom, SQX_DIR / "user/mcp-work/nulos" / f"{nom}.csv", tope_s=3600)   # 1200 s no alcanzó con SQX cargado (CL s3, 2026-12-01)
            sys.argv = ["sqx_lote.py"]
            LOTE.main(CLAVE[inst], f"user/mcp-work/lote_{PREF.lower()}n_{inst}", str(salida_s), "--nulo", f"b{s}")
            print("listo", inst, "semilla", s, flush=True)
        import sqx_vivo; sqx_vivo.main()
        if csvp.exists(): csvp.unlink()                    # el export intermedio pesa cientos de MB
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    raise SystemExit(placebos(*a[1:]) if a and a[0] == "placebos" else main(*a))
