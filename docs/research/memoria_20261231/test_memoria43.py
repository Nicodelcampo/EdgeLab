"""Verificación de las fuentes DESC y del inventario reproducible."""

import sys
from pathlib import Path
import pytest
import pandas as pd

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
sys.path.insert(0, str(D.parents[2]))
from auditar import cartera, binarias, cotas
from tools import parciales as p


def test_friccion():
    assert p.clasificar(1, 0, [1, 2]) == "SOLO_CONTEXTO"
    assert p.clasificar(1, 1, [1, None]) == "INCOMPLETO"
    assert p.clasificar(1, 1, [1, 0]) == "CAMBIA_DE_SIGNO"
    assert p.clasificar(0, -1, [1, 2]) == "SIN_BRUTO_POSITIVO"
    with pytest.raises(ValueError):
        p.numero("nan")


def test_inventario():
    assert p.generar() == (p.ROOT / p.OUT).read_text(encoding="utf-8")
    a = pd.read_csv(p.ROOT / p.OUT)
    assert not a.duplicated(["mercado", "mecanismo", "contexto", "unidad"]).any()
    assert len(a) == sum(
        len(pd.read_csv(p.ROOT / z)) for z in (p.FX, p.PRECIO, p.APORTE)
    )
    assert "RIESGO_COMUN" in " ".join(p.consultar(["nasdaq"]))
    assert "ausente" in p.consultar(["oro"], D)[0]
    assert sum(x[-1] for x in p.cola()) == len(pd.read_csv(p.ROOT / p.PRECIO))


def test_cotas():
    assert cotas(0.5, -0.145, 0.71) == pytest.approx(-0.25)
    assert cotas(1, 0.9, 0.9) == pytest.approx(0.9)
    x = binarias()
    assert (x.piso_ev <= x.ev).all()
    assert (x.piso_faltan_pierden <= x.piso_ev + 1e-9).all()
    assert x.to_csv(index=False, float_format="%.8f") == (D / "PAGOS43.csv").read_text()


def test_contrastes():
    a = pd.DataFrame(cartera())
    assert (
        a.to_csv(index=False, float_format="%.2f") == (D / "APORTE43.csv").read_text()
    )
    o, b, r, t = a.aporte
    assert b - o == pytest.approx(t - r)
    assert (a.coincidencias <= a.activos).all()
