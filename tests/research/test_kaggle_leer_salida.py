"""El lector embebido corre el `leer` del repo sobre la salida de otro notebook y vuelca lo pedido al log."""
import json
import os
import subprocess
import sys

import pytest

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "tools"))
import kaggle_leer_salida as K  # noqa: E402


def test_lector_corre_y_vuelca(tmp_path):
    raiz = tmp_path / "repo_falso"
    (raiz / "tools").mkdir(parents=True)
    (raiz / "tools" / "lector.py").write_text(
        "import json, sys, pathlib\n"
        "d = json.loads(pathlib.Path(sys.argv[1]).read_text())\n"
        "s = pathlib.Path(sys.argv[2])\n"
        "(s / 'R.md').write_text('suma ' + str(sum(d['x'])))\n"
        "(s / 'R.json').write_text(json.dumps(dict(a=1, grande=list(range(5)), b=2)))\n")
    script = K.armar(["tools/lector.py"], "tools/lector.py {ENTRADA}/ev.json {SALIDA}", ["R.md"], ["R.json:a,b"], raiz=raiz)
    entradas = tmp_path / "input" / "fuente"
    entradas.mkdir(parents=True)
    (entradas / "ev.json").write_text(json.dumps(dict(x=[1, 2, 3])))
    (tmp_path / "s.py").write_text(script)
    env = dict(os.environ, LECTOR_TRABAJO=str(tmp_path / "work"), LECTOR_ENTRADAS=str(tmp_path / "input"))
    out = subprocess.run([sys.executable, str(tmp_path / "s.py")], env=env, capture_output=True, text=True, check=True).stdout
    assert "=== R.md sha256=" in out and "suma 6" in out
    assert '"a": 1' in out and '"b": 2' in out and "grande" not in out


def test_nombres_vedados():
    with pytest.raises(ValueError):
        K.armar(["tools/kaggle_leer_salida.py"], "tools/kaggle_leer_salida.py {ENTRADA}/x_holdout.json {SALIDA}", [], [])


def test_modo_commit_lleva_hashes_y_no_contenido(tmp_path):
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "a.py").write_text("print('hola')\n")
    s = K.armar(["tools/a.py"], "tools/a.py", [], [], raiz=tmp_path, commit="abc123")
    assert "sha256:" in s and "hola" not in s and "raw.githubusercontent.com" in s and "'abc123'" in s
