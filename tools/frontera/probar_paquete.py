"""Corre el paquete aislado (sólo las fuentes embebidas) sobre los datos locales: mundos dados, salida JSONL."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import empaquetar as E
raw, _ = E.fuentes()
tmp = tempfile.mkdtemp(dir=os.environ.get("TEMP"))
for p, x in json.loads(raw).items():
    f = Path(tmp) / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(x, encoding="utf8")
for d in ("edgelab", "edgelab/discovery", "edgelab/research", "edgelab/sdk", "edgelab/metasimu", "tools"):
    i = Path(tmp) / d / "__init__.py"
    if not i.exists(): i.write_text("")
salida, desde, hasta, procesos = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
code = f'''
import sys;sys.path.insert(0,{tmp!r})
import edgelab.discovery.banco_m1 as B
B.G._friccion={E.FRICCION!r}.__getitem__
from edgelab.discovery import frontera as F
if __name__=="__main__":
    F.lote("E:/EdgeLab-fabrica/data/m1nt8",20261229,F.plan(400,200)[{desde}:{hasta}],{str(Path(salida).resolve())!r},999,{procesos})
'''
(Path(tmp) / "correr.py").write_text(code)
env = dict(os.environ, PYTHONPATH=tmp, EDGELAB_REGLAS=str(Path(tmp) / "reglas.json"), OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
r = subprocess.run([sys.executable, str(Path(tmp) / "correr.py")], capture_output=True, text=True, cwd=tmp, env=env)
print(r.stdout[-500:], r.stderr[-2000:])
