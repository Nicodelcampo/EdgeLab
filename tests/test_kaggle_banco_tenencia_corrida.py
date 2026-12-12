"""El armador del script de Kaggle del banco de tenencia no deja palabras que el puente bloquea."""
import importlib.util
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _cargar(nombre):
    spec = importlib.util.spec_from_file_location(nombre, RAIZ / "tools" / f"{nombre}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_script_sin_palabras_vedadas_y_compila():
    lectura = _cargar("kaggle_banco_tenencia_20261212")
    salida = subprocess.run([sys.executable, str(RAIZ / "tools" / "kaggle_banco_tenencia_corrida_20261212.py")],
                            capture_output=True, text=True, check=True, cwd=RAIZ).stdout
    assert not lectura.PALABRAS_VEDADAS.search(salida)
    compile(salida, "corrida_kaggle.py", "exec")
    assert "===RESUMEN===" in salida and "TRAMOS" in salida
