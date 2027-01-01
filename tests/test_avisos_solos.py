"""K86: `fichas.operaciones` trae avisos y días sin aviso. Un script que no los separa mide estar comprado, no la regla."""
import re
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import fichas as F

RAIZ = Path(__file__).resolve().parents[1]; LLAMA = re.compile(r"\b(?:F|fichas)\.operaciones\("); SEPARA = re.compile(r"EVENTO|\.avisos\(|V\.tabla\(|\.por_dia\(|\.medir_canasta\(")


def test_mezclar_los_dias_sin_aviso_diluye_la_regla():
    o = pd.DataFrame(dict(clase=["EVENTO"] * 10 + ["NADA"] * 90, bruto=np.r_[np.full(10, 1.0), np.full(90, -0.1)])); solos = F.avisos({"X": o})["X"]
    assert len(solos) == 10 and solos.bruto.mean() == 1.0 and o.bruto.mean() < .02


def test_ningun_script_usa_operaciones_sin_separar_los_avisos():
    T = {f: f.read_text(encoding="utf-8", errors="replace") for d in ("docs/research", "tools") for f in (RAIZ / d).rglob("*.py")}
    assert not [str(f.relative_to(RAIZ)) for f, s in T.items() if LLAMA.search(s) and not SEPARA.search(s)]
