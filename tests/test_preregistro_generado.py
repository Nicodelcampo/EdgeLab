"""tools/preregistro.py: el pre-registro generado desde una especificación pasa `preflight.validar_preregistro` (las mismas exigencias
que `registro_global.py preregistrado`) y completa solo el sha256 de la North Star, la versión de la guía y el número de pruebas."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import preregistro as P  # noqa: E402

from edgelab.research.preflight import north_star_sha256  # noqa: E402

CARPETA = "docs/research/_prueba_preregistro_generado_20991231"


def _spec(**cambios):
    s = dict(P.PLANTILLA)
    s.update(titulo="PRUEBA-GENERADOR — sólo para el test", carpeta=CARPETA, familia="PRUEBA_PREREGISTRO_GENERADO",
             grilla={"lookback": [10, 20, 40], "umbral": [0.5, 1.0]}, k68="excluye — el test no lee datos",
             comandos=[])
    s.update(cambios)
    return s


@pytest.fixture(autouse=True)
def _limpio():
    yield
    f = ROOT / CARPETA / "PREREGISTRO.md"
    f.unlink(missing_ok=True)
    if (ROOT / CARPETA).is_dir():
        (ROOT / CARPETA).rmdir()


def test_completa_lo_automatico():
    t = P.renderizar(_spec(), hoy="2099-12-31")
    assert north_star_sha256(ROOT) in t
    assert f"LEER_ANTES_DE_CADA_CORRIDA {P.version_leer_antes()}" in t
    assert "Estado: PRE-REGISTRO. 6 pruebas." in t                                 # 3 × 2 de la grilla
    assert P.n_pruebas(_spec(grilla={}, pruebas=4)) == 4


def test_generado_valida_y_se_escribe():
    texto, errores = P.nuevo(_spec(), hoy="2099-12-31")
    assert errores == [], errores
    assert (ROOT / CARPETA / "PREREGISTRO.md").read_text(encoding="utf-8") == texto


def test_no_escribe_si_no_valida_ni_reescribe():
    with pytest.raises(ValueError, match="pregunta_2"):
        P.renderizar(_spec(pregunta_2=""))
    _, errores = P.nuevo(_spec(etapa="EF9", estado="Sin etapa válida."), hoy="2099-12-31")   # falta la etapa EF2–5
    assert errores and not (ROOT / CARPETA / "PREREGISTRO.md").exists()
    P.nuevo(_spec(), hoy="2099-12-31")
    _, errores = P.nuevo(_spec(), hoy="2099-12-31")
    assert any("ya existe" in e for e in errores)
