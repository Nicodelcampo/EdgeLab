#!/usr/bin/env python3
"""JAPON_NOCTURNO_CONFIRMA_20261217: las reglas YEN_A_INDICES y NIKKEI_MENOS_ES_A_INDICES de senal_nocturna_cruzada_20261217, sin
cambiar nada, en sesiones anteriores a 2015 (6J y NKD de NT8 2007–2014, descargados después de esa corrida y nunca mirados).

  python tools/japon_nocturno_confirma_20261217.py

Reglas y decisión: docs/research/japon_nocturno_confirma_20261217/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path: sys.path.insert(0, str(p))

import senal_nocturna_cruzada_20261217 as ORIGEN  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402

DIR = ROOT / "docs/research/japon_nocturno_confirma_20261217"
CORTE, CONFIRMAR = 20150101, ("YEN_A_INDICES", "NIKKEI_MENOS_ES_A_INDICES")


def reglas() -> dict[str, pd.DataFrame]:
    ORIGEN.REGLAS = {k: v for k, v in ORIGEN.REGLAS.items() if k in CONFIRMAR}
    return {k: x[x.fecha < CORTE].reset_index(drop=True) for k, x in ORIGEN.reglas().items()}


def main(): print(json.dumps(RF.correr(DIR, reglas), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
