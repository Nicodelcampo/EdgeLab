"""Nivel operativo por probabilidad posterior: umbrales, factor de tamaño y documento generado al día."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import edges_probables as E  # noqa: E402

CFG = json.loads(E.CONFIG.read_text(encoding="utf-8"))


def test_niveles_y_factor():
    assert E.nivel(0.90, 1, CFG) == "PROBABLE"
    assert E.nivel(0.90, 0, CFG) == "POSIBLE"   # sin muestra limpia no pasa a PROBABLE
    assert E.nivel(0.70, 3, CFG) == "POSIBLE"
    assert E.nivel(0.60, 3, CFG) == "PISTA"
    assert E.factor_tamano(0.98, CFG) == 1.0 and E.factor_tamano(0.60, CFG) == 0.0
    assert abs(E.factor_tamano(0.80, CFG) - 0.5) < 1e-9


def test_doc_al_dia():
    libro = json.loads(E.V.LIBRO.read_text(encoding="utf-8"))
    assert E.DOC.read_text(encoding="utf-8") == E.informe(E.clasificar(libro, CFG), CFG), \
        "python tools/edges_probables.py --write"


def test_toda_candidata_tiene_operativa():
    libro = json.loads(E.V.LIBRO.read_text(encoding="utf-8"))
    assert {c["id"] for c in libro["candidatas"]} <= set(CFG["operativa"])
