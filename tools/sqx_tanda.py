"""Corre en lote las estrategias REALES de varias familias de la fábrica SQX, un lote por instrumento (proyecto FABRICA_SQX_<INST>).

Junta los `.sqx` ya generados (`tools/sqx_plantillas.py <FAM> user/mcp-work/fabrica/<FAM>`) en `user/mcp-work/lote_<INST>` y deja las
operaciones en `sqx/fabrica/<corrida>_<INST>/trades` (la ingesta las toma por nombre de estrategia).

  python tools/sqx_tanda.py <corrida> <familias separadas por coma> [instrumentos separados por coma]
"""
from __future__ import annotations

import csv
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sqx_correr_familia import SQX_DIR  # noqa: E402
import sqx_lote as LOTE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def main(corrida, familias, instrumentos=None):
    fams = familias.split(",")
    solo = set(instrumentos.split(",")) if instrumentos else None
    filas = [r for r in csv.DictReader(open(ROOT / "docs/research/fabrica_sqx_20261130/PLAN_CORRIDAS.csv", encoding="utf-8")) if r["familia"] in fams]
    for inst in sorted({r["instrumento"] for r in filas}):
        if solo and inst not in solo: continue
        lote = SQX_DIR / f"user/mcp-work/lote_{inst}"
        if lote.exists(): shutil.rmtree(lote)
        lote.mkdir(parents=True)
        n = 0
        for r in filas:
            p = SQX_DIR / "user/mcp-work/fabrica" / r["familia"] / f"{r['estrategia']}.sqx"
            if r["instrumento"] == inst and p.exists(): shutil.copy(p, lote / p.name); n += 1
        if not n: print(inst, "sin .sqx"); continue
        sys.argv = ["sqx_lote.py"]
        LOTE.main(inst, f"user/mcp-work/lote_{inst}", str(ROOT / "sqx/fabrica" / f"{corrida}_{inst}"))
        print("listo", inst, n, "estrategias", flush=True)
        import sqx_vivo; sqx_vivo.main()                 # resultados en vivo tras cada lote
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
