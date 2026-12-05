#!/usr/bin/env python3
"""Tanda ORB-V2 de la fábrica SQX (2026-12-01): genera y corre en lote las 48 estrategias de PLAN_ORB_V2.csv (y sus NULO_).

Uso para Claude en entorno SQX local:
  python tools/sqx_tanda_orb_v2.py generar                  # genera reales + NULO_ en SQX_DIR/user/mcp-work/fabrica/<FAM>
  python tools/sqx_tanda_orb_v2.py ORB2 [familias] [inst]   # corre backtests históricos (< 2026-10-01)
  python tools/sqx_tanda_orb_v2.py placebos 1 10 [inst]     # corre placebos permutados (barras) 1..10
"""
from __future__ import annotations

import csv
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sqx_plantillas_orb_v2 as GEN  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/research/fabrica_sqx_20261130/PLAN_ORB_V2.csv"

CLAVE = {
    "NQ": "FUT_NQ",
    "ES": "FUT_ES",
    "YM": "FUT_YM",
    "RTY": "FUT_RTY",
    "GC": "GC",
    "SI": "SI_EST7",
    "CL": "CL_EST7",
    "HG": "HG_EST7",
    "NG": "NG_EST7",
    "EURUSD": "EURUSD",
    "GBPUSD": "GBPUSD",
    "USDJPY": "USDJPY",
}
INSTRUMENTO = {
    "GC": "XAUUSD_dukascopy",
    "EURUSD": "EURUSD_dukascopy",
    "GBPUSD": "GBPUSD_dukascopy",
    "USDJPY": "USDJPY_dukascopy",
}


def generar() -> int:
    from sqx_correr_familia import SQX_DIR

    fab = SQX_DIR / "user/mcp-work/fabrica"
    rc = GEN.main(["TODAS", str(fab)])
    if rc:
        return rc
    return GEN.main(["TODAS", str(fab), "NULO_"])


def main(corrida, familias="", instrumentos="", pre=""):
    from sqx_correr_familia import SQX_DIR
    import sqx_lote as LOTE

    os.environ["SQX_DESDE"] = "2003.6.1"
    filas = list(csv.DictReader(open(PLAN, encoding="utf-8")))
    if familias:
        filas = [r for r in filas if r["familia"] in familias.split(",")]
    for inst in sorted({r["instrumento"] for r in filas}):
        if instrumentos and inst not in instrumentos.split(","):
            continue
        lote = SQX_DIR / f"user/mcp-work/lote_orb2_{inst}"
        if lote.exists():
            shutil.rmtree(lote)
        lote.mkdir(parents=True)
        for r in filas:
            p = SQX_DIR / "user/mcp-work/fabrica" / r["familia"] / f"{pre}{r['estrategia']}.sqx"
            if r["instrumento"] == inst:
                shutil.copy(p, lote / p.name)
        sys.argv = ["sqx_lote.py"]
        LOTE.main(CLAVE[inst], f"user/mcp-work/lote_orb2_{inst}", str(ROOT / "sqx/fabrica" / f"{corrida}_{inst}"))
        print("listo", inst, flush=True)
        import sqx_vivo

        sqx_vivo.main()
    return 0


def placebos(desde, hasta, instrumentos=""):
    from sqx_correr_familia import SQX_DIR, llamar
    import sqx_lote as LOTE
    import sqx_placebo_local as PL
    from sqx_placebo_semillas import _existe, esperar_import
    from sqx_plantillas import SIMBOLO

    os.environ["SQX_DESDE"] = "2003.6.1"
    filas = list(csv.DictReader(open(PLAN, encoding="utf-8")))
    for inst in sorted({r["instrumento"] for r in filas}):
        if instrumentos and inst not in instrumentos.split(","):
            continue
        sym = SIMBOLO[CLAVE[inst]]
        csvp = SQX_DIR / "user/mcp-work/csv" / f"{sym}-M1-.csv"
        lote = SQX_DIR / f"user/mcp-work/lote_orb2n_{inst}"
        if lote.exists():
            shutil.rmtree(lote)
        lote.mkdir(parents=True)
        for r in filas:
            if r["instrumento"] == inst:
                shutil.copy(SQX_DIR / "user/mcp-work/fabrica" / r["familia"] / f"NULO_{r['estrategia']}.sqx", lote)
        for s in range(int(desde), int(hasta) + 1):
            nom = f"NULO_{sym}_M1_b{s}"
            if not _existe(nom):
                if not csvp.exists():
                    llamar("export_data_csv", {"symbols": sym, "timeframe": "M1", "waitSeconds": 300})
                PL.main(str(csvp), sym, INSTRUMENTO.get(inst, "USATECH.IDX_dukascopy"), s, "barras")
                esperar_import(nom, SQX_DIR / "user/mcp-work/nulos" / f"{nom}.csv")
            sys.argv = ["sqx_lote.py"]
            LOTE.main(CLAVE[inst], f"user/mcp-work/lote_orb2n_{inst}", str(ROOT / "sqx/fabrica" / f"ORB2_{inst}_nulo_s{s}"), "--nulo", f"b{s}")
            print("listo", inst, "semilla", s, flush=True)
            import sqx_vivo

            sqx_vivo.main()
        if csvp.exists():
            csvp.unlink()
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "generar":
        raise SystemExit(generar())
    if a and a[0] == "placebos":
        raise SystemExit(placebos(*a[1:]))
    raise SystemExit(main(*a))
