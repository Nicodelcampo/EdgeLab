"""tools/lote9_intradia_desc.py: fricción de cada micro igual a la canónica y calendario FOMC limpio igual al de pre_fomc_limpio."""
import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _const(path, nombre):
    for n in ast.parse((ROOT / path).read_text(encoding="utf-8")).body:
        if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == nombre for t in n.targets):
            return ast.literal_eval(n.value)
    raise KeyError(nombre)


def test_friccion_micro_canonica():
    costos = pytest.importorskip("edgelab.costos")
    fric, micro = _const("tools/lote9_intradia_desc.py", "FRIC"), _const("tools/lote9_intradia_desc.py", "MICRO")
    for k, v in fric.items():
        assert abs(costos.friccion_rt_puntos(micro[k]) - v) < 1e-6, k


@pytest.mark.parametrize("nombre", ["EXCLUDE_UNSCHED", "PRESS_1230"])
def test_calendario_fomc_igual(nombre):
    assert _const("tools/lote9_intradia_desc.py", nombre) == _const("tools/pre_fomc_limpio_20261127.py", nombre)


def test_sesiones_desc_igual_a5():
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import lote9_intradia_desc as L
    assert L.sesiones_desc() == L.sesiones_desc_a5()
