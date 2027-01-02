"""El gancho .githooks/pre-push frena la subida con índices viejos o sin commitear (error del 2026-12-29)."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

GANCHO = Path(__file__).resolve().parents[1] / ".githooks" / "pre-push"


@pytest.mark.skipif(os.name == "nt" or not shutil.which("bash"), reason="necesita bash")
@pytest.mark.parametrize("revision, tocar, sale", [(0, False, 0), (1, False, 1), (0, True, 1)])
def test_frena_indices_viejos(tmp_path, revision, tocar, sale):
    def git(*a):
        subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", *a], cwd=tmp_path, check=True, capture_output=True)

    (tmp_path / "docs").mkdir(); (tmp_path / "tools").mkdir(); (tmp_path / ".venv/bin").mkdir(parents=True)
    for n in ("INDEX.md", "INDEX.csv"):
        (tmp_path / "docs" / n).write_text("a\n")
    (tmp_path / "tools/indices.py").write_text(f"raise SystemExit({revision})\n")
    py = tmp_path / ".venv/bin/python"; py.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n'); py.chmod(0o755)
    git("init", "-q"); git("add", "docs", "tools"); git("commit", "-qm", "x")
    if tocar:
        (tmp_path / "docs/INDEX.md").write_text("b\n")
    assert subprocess.run(["bash", str(GANCHO)], cwd=tmp_path, capture_output=True).returncode == sale
