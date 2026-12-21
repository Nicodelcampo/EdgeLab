"""Empaquetado del banco de frontera V2 para Kaggle (copia independiente del método de Astra: fuentes embebidas
con hash, kernel privado, sin internet, sin GPU). No contiene credenciales."""
import base64, hashlib, json, sys, zlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
ARCHIVOS = ["edgelab/holdout.py", "tools/datos.py", "edgelab/metasimu/roll_nt8.py", "edgelab/sdk/stats.py",
            "edgelab/research/ejecucion.py", "edgelab/research/generador_viable.py", "edgelab/research/catalogo_condiciones.py",
            "edgelab/discovery/banco_m1.py", "edgelab/discovery/forma_m1.py", "edgelab/discovery/regimen_v3.py",
            "edgelab/discovery/regimen_v4.py", "edgelab/discovery/banco_dr.py", "edgelab/discovery/scan.py",
            "edgelab/discovery/backend.py", "edgelab/discovery/recuperacion_dr.py", "edgelab/discovery/recuperacion_dr2.py",
            "edgelab/discovery/frontera.py"]
FRICCION = {"ES": .8877, "NQ": 1.5454999999999999}
DATASET = "nicolasbuttaro/edgelab-nt8-m1-futuros"


def fuentes():
    f = {p: (RAIZ / p).read_text(encoding="utf8") for p in ARCHIVOS}
    f["reglas.json"] = (Path(__file__).with_name("reglas.json")).read_text(encoding="utf8")
    raw = json.dumps(f, sort_keys=True).encode()
    return raw, {p: hashlib.sha256(x.encode()).hexdigest() for p, x in f.items()}


def codigo(raw, semilla, desde, hasta, nulos, plantados, sorteos, procesos):
    cadena = base64.b64encode(zlib.compress(raw, 9)).decode()
    return f'''import base64,hashlib,json,zlib,os,sys,tempfile,time,resource
os.environ["OPENBLAS_NUM_THREADS"]="1";os.environ["MKL_NUM_THREADS"]="1";os.environ["OMP_NUM_THREADS"]="1"
from pathlib import Path
T0=time.time()
raw=zlib.decompress(base64.b64decode("{cadena}"))
if hashlib.sha256(raw).hexdigest()!="{hashlib.sha256(raw).hexdigest()}":raise ValueError("hash")
tmp=tempfile.mkdtemp()
for p,x in json.loads(raw).items():
    f=Path(tmp)/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(x,encoding="utf8")
for d in ("edgelab","edgelab/discovery","edgelab/research","edgelab/sdk","edgelab/metasimu","tools"):
    i=Path(tmp)/d/"__init__.py"
    if not i.exists():i.write_text("",encoding="utf8")
sys.path.insert(0,tmp);os.environ["PYTHONPATH"]=tmp;os.environ["EDGELAB_REGLAS"]=tmp+"/reglas.json"
import edgelab.discovery.banco_m1 as B
FR={json.dumps(FRICCION)}
B.G._friccion=FR.__getitem__
from edgelab.discovery import frontera as F
root=next(Path("/kaggle/input").rglob("ES_M1_nonadj_utc.parquet")).parent
todas=F.plan({nulos},{plantados})[{desde}:{hasta}]
T1=time.time()
F.lote(str(root),{semilla},todas,"/kaggle/working/mundos.jsonl",{sorteos},{procesos})
ru=resource.getrusage(resource.RUSAGE_SELF);rc=resource.getrusage(resource.RUSAGE_CHILDREN)
json.dump(dict(cpus=os.cpu_count(),procesos={procesos},arranque=T1-T0,total=time.time()-T0,mundos=len(todas),
  rss_max_kb_padre=ru.ru_maxrss,rss_max_kb_hijos=rc.ru_maxrss,cpu_hijos=rc.ru_utime+rc.ru_stime,
  fuentes_sha="{hashlib.sha256(raw).hexdigest()}"),open("/kaggle/working/manifiesto.json","w"),indent=1)
'''


def paquete(dest, cuenta, nombre, **kw):
    raw, hashes = fuentes()
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=False)
    (dest / "main.py").write_text(codigo(raw, **kw), encoding="utf8")
    slug = f"{cuenta}/{nombre}"
    meta = dict(slug=slug, hashes=hashes, parametros=kw, dataset=DATASET,
                main_sha=hashlib.sha256((dest / "main.py").read_bytes()).hexdigest())
    (dest / "manifiesto_local.json").write_text(json.dumps(meta, indent=1), encoding="utf8")
    return slug


if __name__ == "__main__":
    dest, cuenta, nombre, semilla, desde, hasta, nulos, plantados, sorteos, procesos = sys.argv[1:11]
    print(paquete(dest, cuenta, nombre, semilla=int(semilla), desde=int(desde), hasta=int(hasta), nulos=int(nulos),
                  plantados=int(plantados), sorteos=int(sorteos), procesos=int(procesos)))
