"""K68/K70: todo lector de `*_M1_nonadj_utc.parquet` (M1 de NT8 sin ajuste de roll) declara en el archivo «K68» y por qué es seguro
(intrasesión, o ajusta con `edgelab.metasimu.roll_nt8` / `datos_fut.barras_futuro`). Los lectores anteriores al 2026-12-09 sin revisar
son una lista cerrada (config/lectores_nonadj_sin_revisar.json): sus resultados de varios días no se citan sin revisarlos."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# K71 (2026-12-09): también la lectura indirecta (m1_largo.cargar), que la búsqueda del nombre del archivo no veía
PATRON = re.compile(r"M1_nonadj_utc|from m1_largo import cargar|m1_largo\.cargar\(")


def _lectores():
    fs = [p for p in list(ROOT.glob("edgelab/**/*.py")) + list(ROOT.glob("tools/**/*.py")) if "__pycache__" not in str(p)]
    return {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8", errors="ignore") for p in fs
            if PATRON.search(p.read_text(encoding="utf-8", errors="ignore"))}


def test_lectores_nuevos_declaran_k68():
    viejos = set(json.loads((ROOT / "config/lectores_nonadj_sin_revisar.json").read_text(encoding="utf-8")))
    mal = sorted(f for f, t in _lectores().items() if "K68" not in t and f not in viejos)
    assert not mal, "lee M1 NT8 sin ajuste de roll sin declarar «K68: intrasesión | ajusta el roll»:\n" + "\n".join(mal)


def test_lista_cerrada():
    viejos = json.loads((ROOT / "config/lectores_nonadj_sin_revisar.json").read_text(encoding="utf-8"))
    assert len(viejos) <= 69, "la lista de lectores sin revisar no crece (69 desde K71: incluye la lectura indirecta por m1_largo.cargar)"
