"""Grafo de integridad resultado ← datos ← código (edgelab/research/grafo_integridad.py).

Los primeros tests arman un repo de juguete; los últimos exigen, sobre el repo real, que cada resultado afectado por un K registrado lo
diga en su RESULTADO y que un K con `codigo` no deje carpetas alcanzadas sin decidir."""
import json
import subprocess
from pathlib import Path

import pytest

from edgelab.research import grafo_integridad as gi

ROOT = Path(__file__).resolve().parents[1]


def _w(root: Path, rel: str, txt: str) -> None:
    f = root / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(txt, encoding="utf-8")


def _git(root: Path, *a: str) -> str:
    return subprocess.run(["git", *a], cwd=root, check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    _w(tmp_path, "edgelab/__init__.py", "")
    _w(tmp_path, "edgelab/costos.py", "FRICCION = 1\n")
    _w(tmp_path, "edgelab/motor.py", "from edgelab.costos import FRICCION\n")
    _w(tmp_path, "tools/correr.py", "from edgelab.motor import *\nimport ayuda\n")
    _w(tmp_path, "tools/ayuda.py", "")
    _w(tmp_path, "tools/otro.py", "")
    _w(tmp_path, "tools/run_fabrica.py", "import edgelab.costos\n")
    _w(tmp_path, "tools/datos.py", 'DATASETS = {\n    "M1NT8": dict(dataset="u/m1-futuros", carpeta="x"),\n}\n')
    _w(tmp_path, "docs/research/motor_20261201/RESULTADO.md",
       "# Motor\n\nEstado: CERRADO\n\nCorrido con `python tools/correr.py --todo` sobre M1NT8 y `universo.npz`.\n")
    _w(tmp_path, "docs/research/libro_20261202/RESULTADO.md",
       "# Libro\n\nEstado: VIGENTE\n\nToma la cifra de `docs/research/motor_20261201/RESULTADO.md`.\n")
    _w(tmp_path, "docs/research/ajeno_20261203/RESULTADO.md", "# Ajeno\n\nEstado: CERRADO\n\nUsa `tools/otro.py`.\n")
    _w(tmp_path, "docs/research/fabrica_20261204/RESULTADO.md", "# Fábrica\n\nEstado: CERRADO\n\nSin citar el corredor.\n")
    _w(tmp_path, "config/errores_afectados.json", json.dumps({
        "_doc": "x",
        "K90": {"fecha": "2026-12-05", "que": "fricción mal", "afecta": ["docs/research/motor_20261201"]},
    }))
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "inicio")
    return tmp_path


def test_dependencias_por_cita_import_y_nombre(repo):
    g = gi.grafo(repo)
    assert set(g) == {"motor_20261201", "libro_20261202", "ajeno_20261203", "fabrica_20261204"}
    m = g["motor_20261201"]
    assert "tools/correr.py" in m["codigo_citado"]
    assert {"edgelab/motor.py", "edgelab/costos.py", "tools/ayuda.py"} <= set(m["codigo"])      # cierre por imports
    assert "kaggle:u/m1-futuros" in m["datos"] and "cache:universo.npz" in m["datos"]
    assert g["libro_20261202"]["resultados"] == ["motor_20261201"]
    assert "tools/run_fabrica.py" in g["fabrica_20261204"]["codigo"]                             # corredor por el nombre


def test_afectados_por_codigo_y_por_cita(repo):
    g = gi.grafo(repo)
    a = gi.afectados_por(g, codigo={"edgelab/costos.py"})
    assert set(a) == {"motor_20261201", "fabrica_20261204", "libro_20261202"}
    assert a["libro_20261202"].startswith("cita ")
    assert "ajeno_20261203" not in a
    assert set(gi.afectados_por(g, codigo={"edgelab/costos.py"}, saltos_cita=0)) == {"motor_20261201", "fabrica_20261204"}


def test_propagacion_exige_decidir_las_candidatas(repo):
    f = repo / "config/errores_afectados.json"
    e = json.loads(f.read_text())
    e["K90"]["codigo"] = ["edgelab/costos.py"]
    f.write_text(json.dumps(e))
    r = gi.propagacion("K90", repo)
    assert r["sin_decidir"] == ["fabrica_20261204", "libro_20261202"]
    assert r["reejecutar"]["motor_20261201"] == ["python tools/correr.py --todo"]
    e["K90"]["revisado_no_afecta"] = {"fabrica_20261204": "no usa la fricción", "libro_20261202": "sólo contexto"}
    f.write_text(json.dumps(e))
    assert gi.propagacion("K90", repo)["sin_decidir"] == []


def test_avisos_se_generan_una_vez_debajo_del_estado(repo):
    assert gi.avisos_faltantes(repo) == [("docs/research/motor_20261201/RESULTADO.md", "K90")]
    gi.escribir_avisos(repo)
    t = (repo / "docs/research/motor_20261201/RESULTADO.md").read_text()
    lineas = t.split("\n")
    assert lineas[2] == "Estado: CERRADO" and lineas[4].startswith("> **AFECTADO por K90 (2026-12-05)**")
    assert "Corrido con" in t
    assert gi.avisos_faltantes(repo) == []


def test_sellos_vigencia_y_arreglo_posterior(repo):
    g = gi.grafo(repo)
    s = gi.sellar(None, repo, g)
    assert s["motor_20261201"]["origen"] == "git"
    gi.escribir_sellos(s, repo)
    assert gi.vigencia(repo) == {}
    _w(repo, "edgelab/costos.py", "FRICCION = 2\n")
    _git(repo, "commit", "-qam", "arreglo")
    arreglo = _git(repo, "rev-parse", "HEAD")
    assert gi.vigencia(repo) == {c: ["edgelab/costos.py"] for c in ("fabrica_20261204", "motor_20261201")}
    _w(repo, "docs/research/nuevo_20261210/RESULTADO.md", "# Nuevo\n\nEstado: CERRADO\n\nUsa `tools/correr.py`.\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "resultado con el arreglo")
    g = gi.grafo(repo)
    gi.escribir_sellos(gi.sellar(["nuevo_20261210"], repo, g), repo)
    previas = gi.versiones_previas(["edgelab/costos.py"], arreglo, repo)
    a = gi.afectados_por(g, codigo={"edgelab/costos.py"}, saltos_cita=0, sellos=gi.leer_sellos(repo), previas=previas)
    assert set(a) == {"motor_20261201", "fabrica_20261204"}                                     # el nuevo corrió con el arreglo


# ------------------------------------------------------------------------------------------------------------- repo real
def test_cada_resultado_afectado_menciona_su_k():
    falt = gi.avisos_faltantes(ROOT)
    assert not falt, f"resultados afectados sin la mención de su K (python tools/grafo_integridad.py avisos --write): {falt}"


def test_k_con_codigo_no_deja_candidatas_sin_decidir():
    errores = gi.leer_errores(ROOT)
    con_codigo = [k for k, e in errores.items() if e.get("codigo")]
    if not con_codigo:
        pytest.skip("ningún K declara `codigo` todavía")
    g = gi.grafo(ROOT)
    for k in con_codigo:
        r = gi.propagacion(k, ROOT, g)
        assert not r["sin_decidir"], (f"{k}: carpetas alcanzadas por el código corregido, ni en `afecta` ni en `revisado_no_afecta` "
                                      f"(python tools/grafo_integridad.py afectados {k}): {r['sin_decidir']}")


def test_sellos_validos():
    sellos = gi.leer_sellos(ROOT)
    assert sellos, "config/integridad/sellos.json vacío: python tools/grafo_integridad.py sellar"
    for c, s in sellos.items():
        assert (ROOT / gi.RESEARCH / c).is_dir(), f"sello de una carpeta que no existe: {c}"
        assert s["origen"] in ("git", "HEAD") and len(s["commit"]) == 40


def test_sellar_omite_grafo_solo_sin_pendientes(tmp_path, monkeypatch):
    from tools import grafo_integridad as cli
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    monkeypatch.setattr(gi, "carpetas_resultado", lambda root: ["a"])
    monkeypatch.setattr(gi, "leer_sellos", lambda root: {"a": {}})
    monkeypatch.setattr(gi, "escribir_sellos", lambda s, root: root / "sellos.json")
    llamadas = []
    monkeypatch.setattr(gi, "sellar", lambda carpetas, root: llamadas.append(carpetas) or {})
    assert cli.main(["sellar"]) == 0
    assert llamadas == []
    assert cli.main(["sellar", "a"]) == 0
    monkeypatch.setattr(gi, "carpetas_resultado", lambda root: ["a", "b"])
    assert cli.main(["sellar"]) == 0
    assert llamadas == [["a"], ["b"]]
