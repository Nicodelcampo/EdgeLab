#!/usr/bin/env python3
"""EXTERNAS-ESCALA, corrida DESC/REP: `a5_campana.correr` con el lector rápido de M1 (verificado igual al estándar por
`tools/externas_escala_a5.py verificar`); el estándar agota la RAM en 20 años de M1 (PC de 16 GB).
  python tools/externas_escala_correr.py <carpeta M1NT8>"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import a5_campana as C
from externas_estructurales_a5 import cargar_ctx_m1nt8_rapido
C._ctx = lambda inst, datos, d0, d1: cargar_ctx_m1nt8_rapido(inst, d0, d1, Path(datos))
if __name__ == "__main__":
    C.correr("docs/research/externas_escala_a5_20261130", sys.argv[1])
