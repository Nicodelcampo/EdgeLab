"""Configuración común de la suite.

Caché de numba aislado por corrida (2026-10-22). Varias pruebas cargan herramientas de `tools/` con
`importlib.util.spec_from_file_location` y un nombre de módulo propio; las funciones `@njit(cache=True)` de esos archivos
guardan el índice del caché en `tools/__pycache__` con el nombre de módulo con que se compilaron. Si el mismo archivo se
cargó antes con otro nombre (otra prueba, o un script corrido a mano), numba intenta reabrir el índice viejo y falla con
`ModuleNotFoundError: No module named '<dynamic>'`. Con un directorio de caché nuevo por sesión de pytest el resultado no
depende de lo que haya quedado en el árbol de trabajo. Tiene que fijarse ANTES de que se importe numba.
"""
import os
import tempfile

os.environ.setdefault("NUMBA_CACHE_DIR", tempfile.mkdtemp(prefix="edgelab_numba_cache_"))

import sys

try:                                                   # el autopilot (Debian) usa fcntl; en Windows se emula con msvcrt (bloqueo real)
    import fcntl  # noqa: F401
except ImportError:
    sys.path.insert(0, os.path.dirname(__file__))
    import _fcntl_windows
    sys.modules["fcntl"] = _fcntl_windows

import pytest



def _esconder_datos():
    """Con EDGELAB_SIN_DATOS=1 los archivos de `data/` que no están en git no existen, igual que en el CI. El 2026-12-30 una prueba leía el oro local: pasaba acá y rompió el CI en tres subidas. Lo prende `tools/cierre.py`."""
    import subprocess
    from pathlib import Path
    import pandas as pd
    raiz = Path(__file__).resolve().parents[1]; datos = str(raiz / "data") + os.sep
    subidos = subprocess.run(["git", "ls-files", "data"], cwd=raiz, capture_output=True, text=True).stdout.split("\n"); hay = {str(q) for f in subidos if f for q in (raiz / f, *(raiz / f).parents)}
    falta = lambda x: isinstance(x, (str, os.PathLike)) and (r := os.path.abspath(os.fspath(x))).startswith(datos) and r not in hay

    def envolver(f, malo):
        def g(x, *a, **k): return malo(x) if falta(x) else f(x, *a, **k)
        return g

    def no_esta(x): raise FileNotFoundError(f"{x}: no está en git, en el CI no existe")
    for n in ("exists", "is_file", "is_dir"): setattr(Path, n, envolver(getattr(Path, n), lambda x: False))
    for n in ("exists", "isfile", "isdir"): setattr(os.path, n, envolver(getattr(os.path, n), lambda x: False))
    for n in ("read_parquet", "read_csv"): setattr(pd, n, envolver(getattr(pd, n), no_esta))


if os.environ.get("EDGELAB_SIN_DATOS") == "1": _esconder_datos()

_SOLO_POSIX = ("research_ops",)                        # O_NOFOLLOW, descriptores de directorio, symlinks, mkfifo: diseño para el Debian


def pytest_collection_modifyitems(config, items):
    """En Windows se saltean las pruebas de módulos que exigen POSIX por diseño (fallan cerrado a propósito);
    corren en el CI de Ubuntu (.github/workflows/ci.yml y research-ops.yml). No se debilita la protección."""
    if os.name == "posix":
        return
    marca = pytest.mark.skip(reason="requiere POSIX por diseño (corre en el CI de Ubuntu y en el Debian)")
    for it in items:
        if any(f"{os.sep}{d}{os.sep}" in str(it.fspath) for d in _SOLO_POSIX):
            it.add_marker(marca)


@pytest.fixture(autouse=True)
def _candado_causalidad(request, monkeypatch):
    """El candado de causalidad del lanzamiento (`embudo_runners.exigir_causalidad`, 2026-11-02) certifica cada experimento con
    datos de control: en las pruebas de runners eso sería lento y escribiría el archivo de certificados del repo. Se reemplaza por
    uno que no hace nada, salvo en las pruebas marcadas `causalidad_real`, que prueban el candado de verdad (y en ésas el archivo
    de certificados se redirige a un temporal)."""
    if request.node.get_closest_marker("causalidad_real"):
        from edgelab.research import preflight as PF
        monkeypatch.setattr(PF, "CERTIFICADOS", __import__("pathlib").Path(tempfile.mkdtemp()) / "cert.json")
        return
    try:
        from edgelab.research import embudo_runners as ER
    except Exception:
        return
    monkeypatch.setattr(ER, "exigir_causalidad", lambda modulo: None)


@pytest.fixture(autouse=True)
def _modulos_edgelab_intactos():
    """Los kernels de Kaggle (lotes 6, 8 y 9, catálogo de condiciones) se arman como un solo texto que registra a mano
    `edgelab.metasimu.roll_nt8` y otros módulos en `sys.modules` con una copia recortada del fuente (2026-12-12). Algunas
    pruebas ejecutan ese texto dentro del proceso de pytest, y el módulo recortado quedaba registrado para las pruebas
    siguientes: `from edgelab.metasimu.roll_nt8 import ajustar` fallaba con "(unknown location)" según el orden de la batería.
    Al terminar cada prueba se devuelve a su lugar todo módulo `edgelab*` reemplazado y se quita todo módulo `edgelab*`
    nuevo creado a mano (sin `__spec__`). No cambia lo que mide ninguna prueba: sólo evita que una deje estado a la otra."""
    antes = {k: v for k, v in sys.modules.items() if k == "edgelab" or k.startswith("edgelab.")}
    yield
    sacados = {}
    for k in [k for k in sys.modules if k == "edgelab" or k.startswith("edgelab.")]:
        m = sys.modules[k]
        if k in antes:
            if m is not antes[k]:
                sys.modules[k] = antes[k]; sacados[id(m)] = k
        elif getattr(m, "__spec__", None) is None:
            del sys.modules[k]; sacados[id(m)] = k
    for k, v in antes.items():
        sys.modules.setdefault(k, v)
    for k, v in antes.items():                         # un atributo del paquete padre que apunte a un módulo sacado
        for nombre, hijo in list(vars(v).items()):
            if id(hijo) in sacados and sacados[id(hijo)] == f"{k}.{nombre}":
                if f"{k}.{nombre}" in antes:
                    setattr(v, nombre, antes[f"{k}.{nombre}"])
                else:
                    delattr(v, nombre)
