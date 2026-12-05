"""Simulador histórico de EdgeLab (`META_SIMULADOR_EDGELAB`): universo 20y multi-activo/TF, generador ciego y máquina del tiempo."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRE_PATH = "docs/research/metasimu_edgelab_20261128/PREREGISTRO.md"
FAMILIA = "META_SIMULADOR_EDGELAB"
CACHE_DIR = ROOT / "data/metasimu_cache"
BARRAS_DIR = CACHE_DIR / "barras_v1"
OUT_DIR = ROOT / "docs/research/metasimu_edgelab_20261128"
