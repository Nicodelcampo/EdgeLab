"""Persistencia entre agentes, sin red ni lectura de operaciones."""

import json
from pathlib import Path
import subprocess
import pytest
from tools import relevo


def test_detecta_revision_sin_actualizarla(tmp_path, monkeypatch):
    monkeypatch.setattr(relevo, "ROOT", tmp_path)
    (tmp_path / "config").mkdir()
    base = "a" * 40
    actual = "b" * 40
    p = tmp_path / "config/relevo.json"
    p.write_text(json.dumps({"gemini/prueba": base}))
    llamadas = []

    def sim(*args, **kwargs):
        if args[0] == "rev-parse":
            return ".cache"
        if args[0] == "ls-remote":
            llamadas.append(args)
            return actual + " refs/heads/gemini/prueba"
        if args[0] == "cat-file":
            return ""
        if args[0] == "diff":
            return "M\tedgelab/sdk/datos.py"
        raise AssertionError(args)

    monkeypatch.setattr(relevo, "git", sim)
    assert "gemini/prueba" in relevo.aviso()
    assert "edgelab/sdk/datos.py" in relevo.aviso(detalle=True)
    assert len(llamadas) == 1 and json.loads(p.read_text())["gemini/prueba"] == base
    p.write_text(json.dumps({"gemini/prueba": actual}))
    assert not relevo.aviso() and len(llamadas) == 2


def test_red_ausente_no_equivale_a_sin_cambios(monkeypatch):
    def sin_red(*args, **kwargs):
        raise subprocess.TimeoutExpired("git", 1)

    monkeypatch.setattr(relevo, "git", sin_red)
    assert "Sin verificación" in relevo.aviso()
    assert relevo.diferencias({"claude/a": "a"}, {}) == [("claude/a", "a", None)]


def test_factores_no_se_pisan(tmp_path, monkeypatch):
    sha = "a" * 40
    (tmp_path / "config").mkdir()
    (tmp_path / "config/relevo.json").write_text(json.dumps({"gemini/prueba": sha}))
    (tmp_path / "docs/evidencia").mkdir(parents=True)
    p = tmp_path / relevo.LIBRO
    p.parent.mkdir()
    p.write_text("")
    dato = dict(id="A", factor="primero", evidencia=["docs/x.md"])
    monkeypatch.setattr(relevo, "git", lambda *a, **k: json.dumps(dato))
    with pytest.raises(ValueError):
        relevo.incorporar("b" * 40, tmp_path)
    assert relevo.incorporar(sha, tmp_path) == 1
    assert relevo.incorporar(sha, tmp_path) == 0
    dato["factor"] = "otro"
    with pytest.raises(ValueError):
        relevo.incorporar(sha, tmp_path)
    assert json.loads(p.read_text())["factor"] == "primero"
