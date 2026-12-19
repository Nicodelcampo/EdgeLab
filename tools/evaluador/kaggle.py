"""Empaqueta y lanza el evaluador de fuentes v3 congelado en Kaggle (kernel privado, sin internet ni GPU, cuentas
secundarias). Reutiliza `tools/frontera/lanzar.py` (kk, estado) y el dataset de M1 de frontera.

  python tools/evaluador/kaggle.py probar <dir> <lote> <lotes>    # paquete aislado sobre datos locales
  python tools/evaluador/kaggle.py lanzar <nombre> <kernels> <procesos> <tope> <cuenta> [<cuenta> ...]

Cada kernel recibe los archivos con sus bytes exactos (los del hash congelado en runs/evaluador_v3/manifiesto.json),
la copia de candidatos, el manifiesto y el archivo de intensidades; corre `lanzamiento.py correr --etapa evaluacion`
en `procesos` subprocesos con lotes k·procesos + i de kernels·procesos. lanzamiento.py vuelve a verificar el hash."""
import base64
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "tools" / "frontera"))
MANIFIESTO = RAIZ / "runs" / "evaluador_v3" / "manifiesto.json"
INTENSIDADES = RAIZ / "runs" / "evaluador_v3" / "intensidades.jsonl"
DATASET = "nicolasbuttaro/edgelab-nt8-m1-futuros"


def archivos():
    doc = json.loads(MANIFIESTO.read_text(encoding="utf8"))
    rutas = list(doc["codigo"]) + ["config/costos/costos_canonicos.json", "tools/datos.py", "edgelab/research/generador_viable.py",
                                   "runs/puerta_fuentes_copia/candidatos_v1.json", "runs/puerta_fuentes_copia/CONTRATO_V1.md",
                                   "runs/puerta_fuentes_copia/candidatos_v1.sha256",
                                   "runs/evaluador_v3/manifiesto.json", "runs/evaluador_v3/intensidades.jsonl"]
    out = {r: base64.b64encode((RAIZ / r).read_bytes()).decode() for r in sorted(set(rutas))}
    for r in doc["codigo"]:
        if hashlib.sha256(base64.b64decode(out[r])).hexdigest() != doc["codigo"][r]:
            raise SystemExit(f"{r} difiere del congelado")
    return out, doc["hash_fuentes"]


def codigo(lotes_kernel, lotes_total, raiz_datos=None):
    fs, h = archivos()
    raw = json.dumps(fs, sort_keys=True).encode()
    sha = hashlib.sha256(raw).hexdigest()
    cadena = base64.b64encode(zlib.compress(raw, 9)).decode()
    datos = repr(raiz_datos)
    return f'''import base64,hashlib,json,zlib,os,sys,tempfile,time,subprocess
from pathlib import Path
T0=time.time()
raw=zlib.decompress(base64.b64decode("{cadena}"))
if hashlib.sha256(raw).hexdigest()!="{sha}":raise ValueError("hash paquete")
tmp=Path(tempfile.mkdtemp())
for p,x in json.loads(raw).items():
    f=tmp/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(base64.b64decode(x))
datos={datos} or str(next(Path("/kaggle/input").rglob("ES_M1_nonadj_utc.parquet")).parent)
sal=Path("/kaggle/working") if Path("/kaggle/working").exists() else tmp/"salida"
sal.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,PYTHONPATH=str(tmp),PYTHONUTF8="1",EDGELAB_M1NT8=datos,OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
ps=[subprocess.Popen([sys.executable,str(tmp/"tools/evaluador/lanzamiento.py"),"correr",str(tmp/"runs/evaluador_v3/manifiesto.json"),
    "--etapa","evaluacion","--lote",str(k),"--lotes","{lotes_total}","--salida",str(sal),"--intensidades",
    str(tmp/"runs/evaluador_v3/intensidades.jsonl")],env=env,cwd=str(tmp)) for k in {list(lotes_kernel)}]
rc=[p.wait() for p in ps]
json.dump(dict(rc=rc,lotes={list(lotes_kernel)},lotes_total={lotes_total},total=time.time()-T0,cpus=os.cpu_count(),
  paquete_sha="{sha}",hash_fuentes="{h}"),open(sal/"kernel.json","w"),indent=1)
if any(rc):raise SystemExit(f"fallaron {{rc}}")
print("SALIDA",sal)
'''


def probar(dest, lote, lotes):
    dest = Path(dest).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "main.py").write_text(codigo([int(lote)], int(lotes), os.environ.get("EDGELAB_M1NT8", "E:/EdgeLab-fabrica/data/m1nt8")),
                                  encoding="utf8")
    r = subprocess.run([os.environ.get("EDGELAB_PY", sys.executable), "-I", str(dest / "main.py")], cwd=tempfile.gettempdir(), capture_output=True, text=True)
    print(r.stdout[-2000:], r.stderr[-3000:])


def lanzar(nombre, kernels, procesos, tope, cuentas):
    import lanzar as L
    total = kernels * procesos
    salida = RAIZ / "runs" / "evaluador_v3" / "kaggle"
    reg = salida / f"{nombre}_lanzamientos.jsonl"
    salida.mkdir(parents=True, exist_ok=True)
    hechos = {json.loads(x)["kernel"] for x in reg.open(encoding="utf8")} if reg.exists() else set()
    activos = {c: [] for c in cuentas}
    for k in range(kernels):
        if k in hechos:
            continue
        while True:
            for c in cuentas:
                activos[c] = [s for s in activos[c] if L.estado(c, s) in ("running", "queued", "?")]
            libres = [c for c in cuentas if len(activos[c]) < tope]
            if libres:
                break
            time.sleep(60)
        c = min(libres, key=lambda x: len(activos[x]))
        d = salida / "lotes" / f"{nombre}_{k:03d}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "main.py").write_text(codigo([k * procesos + i for i in range(procesos)], total), encoding="utf8")
        slug = f"{c}/edgelab-{nombre}-{k:03d}"
        out = L.kk(c, "push", "--slug", slug, "--title", slug.split("/")[1].replace("-", " "), "--script",
                   str(d / "main.py"), "--dataset", DATASET)
        ok = '"hasError":false' in out
        with reg.open("a", encoding="utf8") as fh:
            fh.write(json.dumps(dict(kernel=k, lotes=[k * procesos + i for i in range(procesos)], lotes_total=total,
                                     cuenta=c, slug=slug, ok=ok, hora=time.time())) + "\n")
        if not ok:
            raise SystemExit(f"push falló en kernel {k}: {out[-300:]}")
        activos[c].append(slug)
        print("ENVIADO", k, slug, flush=True)
        time.sleep(5)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "probar":
        probar(*a[1:4])
    else:
        lanzar(a[1], int(a[2]), int(a[3]), int(a[4]), a[5:])
