#!/usr/bin/env python3
"""Tanda 5 (ADENDA_V5): el lanzador de la tanda 4 con PLAN_T5.csv y carpetas T5_*.
  python tools/sqx_tanda_t5.py T5 [familias] [instrumentos]        # reales
  python tools/sqx_tanda_t5.py placebos <desde> <hasta> [instrumentos]"""
import os, sys
from pathlib import Path
os.environ["SQX_PLAN"] = "PLAN_T5.csv"; os.environ["SQX_PREFIJO"] = "T5"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sqx_tanda_t4 as T  # noqa: E402

if __name__ == "__main__":
    a = sys.argv[1:]
    raise SystemExit(T.placebos(*a[1:]) if a and a[0] == "placebos" else T.main(*a))
