"""bloquear_campana: rechaza la plantilla sin llenar y no se rompe si el pre-registro ya estaba commiteado."""
import subprocess

import pytest

from edgelab.sdk import gobernanza as G


def _repo(tmp_path, texto):
    g = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=tmp_path, check=True, capture_output=True, text=True)
    g("init", "-q"); (tmp_path / "PREREGISTRO.md").write_text(texto, encoding="utf-8"); g("add", "."); g("commit", "-qm", "x")
    return g


def test_rechaza_plantilla_sin_llenar(tmp_path, monkeypatch):
    _repo(tmp_path, "Potencia previa: por completar con algo"); monkeypatch.setattr(G, "validar_preregistro", lambda *a, **k: [])
    with pytest.raises(SystemExit, match="sin llenar"): G.bloquear_campana("c", "F", 1, "PREREGISTRO.md", shard=True, root=tmp_path)


def test_ya_commiteado_solo_cuenta(tmp_path, monkeypatch):
    g = _repo(tmp_path, "completo"); monkeypatch.setattr(G, "validar_preregistro", lambda *a, **k: [])
    monkeypatch.setattr(G, "escribir_trial_shard", lambda *a, **k: tmp_path / "shard.json")
    assert G.bloquear_campana("c", "F", 1, "PREREGISTRO.md", shard=True, root=tmp_path) == "shard.json"
    assert g("rev-list", "--count", "HEAD").stdout.strip() == "1"
