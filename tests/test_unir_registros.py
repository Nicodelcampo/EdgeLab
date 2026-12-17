"""tools/unir_registros.py: dos ramas que agregan al mismo registro se unen sin tocar líneas viejas (2026-12-11)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import unir_registros as U  # noqa: E402
TrialRegistry = U.trial_registry()


def _l(**k): return json.dumps(k, ensure_ascii=False)


def test_plano_conserva_lo_de_las_dos_ramas_y_frena_ids_distintos():
    base = _l(id="A", x=1) + "\n"
    ours, theirs = base + _l(id="B", x=2) + "\n", base + _l(id="C", x=3) + "\n"
    assert [json.loads(l)["id"] for l in U.unir_plano(base, ours, theirs).splitlines()] == ["A", "B", "C"]
    assert U.unir_plano(base, ours, ours) == ours                                         # lo mismo en las dos: una sola vez
    with pytest.raises(U.NoSeUne): U.unir_plano(base, ours, base + _l(id="B", x=9) + "\n")    # mismo id, distinto contenido
    with pytest.raises(U.NoSeUne): U.unir_plano(base, ours, _l(id="A", x=7) + "\n")           # editó una línea vieja


def _cadena(path, filas):
    r = TrialRegistry(path)
    for c in filas: r.ensure(*c)
    return path.read_text(encoding="utf-8")


def test_encadenado_vuelve_a_encadenar_lo_entrante(tmp_path):
    base = _cadena(tmp_path / "b.jsonl", [("c0", "F", 3)])
    ours = _cadena(tmp_path / "o.jsonl", [("c0", "F", 3), ("c1", "F", 2)])
    theirs = _cadena(tmp_path / "t.jsonl", [("c0", "F", 3), ("c2", "G", 5), ("c1", "F", 2)])
    unido = U.unir_encadenado(base, ours, theirs)
    (tmp_path / "u.jsonl").write_text(unido, encoding="utf-8")
    r = TrialRegistry(tmp_path / "u.jsonl")
    assert r.verify()["valid"] and r.total() == 10 and unido.startswith(ours)
    with pytest.raises(U.NoSeUne):
        U.unir_encadenado(base, ours, _cadena(tmp_path / "x.jsonl", [("c0", "F", 3), ("c1", "F", 4)]))


def test_encadenado_con_historias_cruzadas(tmp_path):
    ours = _cadena(tmp_path / "o.jsonl", [("c0", "F", 3), ("c9", "H", 1), ("c1", "F", 2)])          # c1 entró por otra rama, reencadenada
    theirs = _cadena(tmp_path / "t.jsonl", [("c0", "F", 3), ("c1", "F", 2), ("c2", "G", 5)])
    raro = "<<<<<<< base virtual\n"                                                                  # no es prefijo de ninguna
    (tmp_path / "u.jsonl").write_text(U.unir_encadenado(raro, ours, theirs), encoding="utf-8"); u = TrialRegistry(tmp_path / "u.jsonl")
    assert u.verify()["valid"] and u.total() == 11
    with pytest.raises(U.NoSeUne): U.unir_encadenado(raro, ours, theirs.replace('"n_trials": 5', '"n_trials": 4'))      # cadena rota


def test_el_registro_global_real_esta_encadenado():
    assert TrialRegistry(ROOT / "docs/research/TRIAL_REGISTRY_GLOBAL.jsonl").verify()["valid"]


def test_gitattributes_marca_los_registros():
    ga = (ROOT / ".gitattributes").read_text(encoding="utf-8")
    assert "docs/research/FACTORES.jsonl merge=union" in ga
    assert "docs/research/TRIAL_REGISTRY_GLOBAL.jsonl merge=registro_encadenado" in ga
