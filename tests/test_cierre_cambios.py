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
def test_sin_datos_esconde_lo_que_no_esta_en_git(tmp_path):
    """Las pruebas de lo cambiado corren como en el CI: un archivo de `data/` que no se subió no existe."""
    import os
    import subprocess
    import sys
    from pathlib import Path
    R = Path(__file__).resolve().parents[1]; cod = "import sys; sys.path.insert(0, 'tests'); import conftest, pandas as pd; from pathlib import Path\nassert not Path('data/m1nt8/GC_M1_nonadj_utc.parquet').exists() and Path('data/nt8_oracles').is_dir() and Path('tests').is_dir()\ntry: pd.read_parquet('data/m1nt8/GC_M1_nonadj_utc.parquet')\nexcept FileNotFoundError as e: assert 'no está en git' in str(e)\nelse: raise SystemExit(1)"
    r = subprocess.run([sys.executable, "-c", cod], cwd=R, env={**os.environ, "EDGELAB_SIN_DATOS": "1", "PYTHONUTF8": "1"}, capture_output=True, text=True); assert r.returncode == 0, r.stderr
