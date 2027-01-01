"""Reproduce el error del 2026-12-29: escribir un índice desde una copia parcial de git borraba las entradas que no estaban."""
import subprocess

import pytest

from tools.copia_completa import exigir, faltan


def _git(d, *a): subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null", *a], cwd=d, check=True, capture_output=True)


def test_copia_parcial_no_escribe_y_la_completa_si(tmp_path):
    for f in ("docs/a/uno.md", "docs/b/dos.md"): (tmp_path / f).parent.mkdir(parents=True); (tmp_path / f).write_text("x")
    _git(tmp_path, "init", "-q"); _git(tmp_path, "add", "."); _git(tmp_path, "commit", "-qm", "x"); exigir(tmp_path, "docs", ".md")
    (tmp_path / "docs/a/uno.md").unlink(); assert faltan(tmp_path, "docs", ".md") == []            # borrado de verdad: no frena
    _git(tmp_path, "checkout", "--", "."); _git(tmp_path, "sparse-checkout", "set", "--no-cone", "/docs/a/"); assert faltan(tmp_path, "docs", ".md") == ["docs/b/dos.md"]
    with pytest.raises(SystemExit, match="COPIA PARCIAL"): exigir(tmp_path, "docs", ".md")
