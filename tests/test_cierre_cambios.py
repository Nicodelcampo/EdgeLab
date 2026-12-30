"""El cierre tiene que encontrar las pruebas de un módulo cambiado aunque estén en otra carpeta (2026-12-28)."""
from pathlib import Path

from tools.cierre import pruebas_de

ROOT = Path(__file__).resolve().parents[1]


def test_encuentra_pruebas_de_otras_carpetas():
    q = pruebas_de(["edgelab/sdk/en_cuenta.py"], ROOT); assert "tests/propfirm/test_en_cuenta.py" in q and "tests/test_variantes.py" in q
    assert "tests/test_boleta_t.py" in pruebas_de(["edgelab/live_swing/boleta_t.py"], ROOT) and pruebas_de(["docs/INDEX.md"], ROOT) == []
    assert pruebas_de(["tests/test_variantes.py"], ROOT) == ["tests/test_variantes.py"]


def test_un_script_de_estudio_corre_las_guardas_que_revisan_los_estudios():
    """El error: `abiertas.py` pasó el cierre y la guarda de velas falló recién en el CI."""
    assert "tests/test_variantes.py" in pruebas_de(["docs/research/x_20261228/abiertas.py"], ROOT) and pruebas_de(["docs/research/x_20261228/EXPLORACION.md"], ROOT) == []


def test_cierre_incluye_pruebas_locales_solo_del_estudio_tocado(tmp_path):
    for nombre in ("uno", "dos"):
        carpeta = tmp_path / "docs/research" / nombre
        carpeta.mkdir(parents=True)
        (carpeta / "test_curva.py").touch()
    assert pruebas_de(["docs/research/uno/calculo.py", "docs/research/uno/test_curva.py"], tmp_path) == [
        "docs/research/uno/test_curva.py"]
    assert pruebas_de(["docs/research/uno/EXPLORACION.md"], tmp_path) == []
