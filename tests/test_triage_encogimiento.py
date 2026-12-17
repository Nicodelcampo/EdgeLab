"""El recalibrado del triage arma sus casos sin mirar REP y calcula los factores fuera de muestra (PREREGISTRO triage_encogimiento)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import triage_encogimiento as E  # noqa: E402


def test_casos():
    C = E.casos()
    assert len(C) == 37 and len({c["familia"] for c in C}) == 12
    assert E.familia("ESTIRADO_REV_K10__GC") == "ESTIRADO_REV"


def test_loco_no_usa_la_propia_celda():
    C = [dict(id=f"F{i}", familia="F" if i < 2 else "G", clase="X", q_esp=1.0, q_med=v) for i, v in enumerate([10.0, 0.0, 1.0, 1.0])]
    S = E.puntajes(C, kappa=0.0)
    assert S["B"][0] == 0.0 and S["B"][1] == 10.0  # cada celda de F ve sólo a la otra
    assert np.allclose(S["A"], 1.0)


def test_decidir():
    assert E.decidir(0.06, 0.85, -0.1) == "VINCULANTE"
    assert E.decidir(0.06, 0.85, 0.1) == "NO_MEJORA"
    assert E.decidir(0.04, 0.95, -0.1) == "NO_MEJORA"
