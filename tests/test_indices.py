"""Una sola lista de generadores (config/indices.json), que usan tools/indices.py y tools/cierre.py, y que cubre todo documento que se
declara generado. Caso que lo motiva (2026-12-11): CANASTAS_VIGENTES y EDGES_PROBABLES no estaban en la lista de cierre.py."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEN = json.loads((ROOT / "config/indices.json").read_text(encoding="utf-8"))["generadores"]
RX = re.compile(r"generado (?:por|con) `?python3? (tools/[\w/]+\.py)", re.I)
FECHADA = re.compile(r"^docs/research/[^/]+_20\d{6}")          # las carpetas de corridas citan sus propios scripts


def test_generadores_existen():
    for c in GEN:
        assert (ROOT / c[0]).is_file(), c


def test_todo_documento_generado_tiene_su_generador_en_la_lista():
    archivos = subprocess.run(["git", "ls-files", "*.md", "*.json"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    listados = {c[0] for c in GEN}
    faltan = {}
    for a in archivos:
        if FECHADA.match(a) or not (ROOT / a).is_file():
            continue
        cab = (ROOT / a).read_text(encoding="utf-8", errors="ignore")[:3000]
        for t in RX.findall(cab):
            if t not in listados and t != "tools/preregistro.py":
                faltan[a] = t
    assert not faltan, f"documentos generados cuyo generador no está en config/indices.json: {faltan}"


def test_cierre_usa_la_misma_lista():
    sys.path.insert(0, str(ROOT / "tools"))
    import cierre
    assert cierre.REGENERAR == GEN


def test_check_preserva_ediciones_y_archivos_concurrentes(tmp_path, monkeypatch):
    from tools import indices
    config = tmp_path / "indices.json"
    config.write_text(json.dumps({"salidas": ["índice.md", "nuevo.md"]}))
    monkeypatch.setattr(indices, "ROOT", tmp_path)
    monkeypatch.setattr(indices, "CONFIG", config)
    indice = tmp_path / "índice.md"
    indice.write_bytes(b"edicion local\r\n")
    ajeno = tmp_path / "otro.py"
    ajeno.write_bytes(b"original")

    def generar(verbose):
        indice.write_bytes(b"generado")
        (tmp_path / "nuevo.md").touch()
        ajeno.write_bytes(b"modificado")
        (tmp_path / "trabajo.py").touch()
        return 0

    monkeypatch.setattr(indices, "correr", generar)
    assert indices.main(["--check"]) == 1
    assert indice.read_bytes() == b"edicion local\r\n"
    assert not (tmp_path / "nuevo.md").exists()
    assert ajeno.read_bytes() == b"modificado"
    assert (tmp_path / "trabajo.py").exists()
