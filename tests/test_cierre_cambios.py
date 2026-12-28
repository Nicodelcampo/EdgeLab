"""El cierre tiene que encontrar las pruebas de un módulo cambiado aunque estén en otra carpeta (2026-12-28)."""
from pathlib import Path

from tools.cierre import pruebas_de

ROOT = Path(__file__).resolve().parents[1]


def test_encuentra_pruebas_de_otras_carpetas():
    q = pruebas_de(["edgelab/sdk/en_cuenta.py"], ROOT); assert "tests/propfirm/test_en_cuenta.py" in q and "tests/test_variantes.py" in q
    assert "tests/test_boleta_t.py" in pruebas_de(["edgelab/live_swing/boleta_t.py"], ROOT) and pruebas_de(["docs/INDEX.md"], ROOT) == []
    assert pruebas_de(["tests/test_variantes.py"], ROOT) == ["tests/test_variantes.py"]
