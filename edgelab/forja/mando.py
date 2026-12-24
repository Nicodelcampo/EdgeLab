"""El mando: elige qué brazos correr, lanza a Kaggle (o acá), recoge, anota y arma la canasta. No usa ningún modelo de lenguaje.

  python -m edgelab forja vuelta     una pasada: recoge lo terminado y llena los lugares libres
  python -m edgelab forja correr     lo mismo, sin parar (24 h)
  python -m edgelab forja estado     qué se probó, qué sobrevivió y cómo le va a la canasta contra la de estrategias falsas
  python -m edgelab forja local      una tanda corta en esta máquina

Todo lo que produce vive fuera del repositorio, en EDGELAB_FORJA (por defecto E:/EdgeLab-turnos/forja). `config.json` de esa carpeta trae las cuentas y límites.

K68: excluye — no lee precios: sólo mira qué archivos M1 hay en cada depósito. Los lee `datos.py`.
"""
from __future__ import annotations

import base64
import gzip
import hashlib
import json
import os
import subprocess
import sys
import time
import zlib
from pathlib import Path

import numpy as np

from .conjunto import resumen
from .datos import CLASE, MERCADOS, presentes
from .panel import FAMILIAS

RAIZ = Path(__file__).resolve().parents[2]
PARES = 1 + 104 + 104 * 103 // 2          # combinaciones de cero, una o dos condiciones que se miran por base
MICRO = {"NQ": "MNQ", "ES": "MES", "YM": "MYM", "RTY": "M2K", "GC": "MGC", "CL": "MCL"}
FIJOS = dict(cuentas=[], por_cuenta=1, dataset="nicolasbuttaro/edgelab-nt8-m1-futuros", extras=("{cuenta}/edgelab-nt8-m1-6j-nkd",), modo="conjunto", minutos=40, tareas=10, tope=120, pausa=300, datos_locales="E:/EdgeLab-fabrica/data/m1nt8", herramienta="E:/EdgeLab-rev1206/tools/kaggle_kernel.py")


def casa() -> Path: p = Path(os.environ.get("EDGELAB_FORJA", "E:/EdgeLab-turnos/forja")); p.mkdir(parents=True, exist_ok=True); return p
def depositos(cfg: dict, cuenta: str) -> list[str]: return [cfg["dataset"], *(x.format(cuenta=cuenta) for x in cfg["extras"])]
def config() -> dict: f = casa() / "config.json"; return {**FIJOS, **(json.loads(f.read_text(encoding="utf8")) if f.exists() else {})}
def _lineas(f: Path) -> list: return [json.loads(x) for x in (gzip.open(f, "rt", encoding="utf8") if f.suffix == ".gz" else f.open(encoding="utf8"))] if f.exists() else []


def grupos() -> list[tuple[str, str]]:
    """Mercado y ventana que tienen sentido juntos."""
    v = {"IDX": ("NY", "LON"), "MET": ("COMEX", "LON", "NY"), "ENE": ("COMEX", "NY"), "BON": ("COMEX", "NY"), "FX": ("LON", "COMEX", "ASIA")}; return [(m, w) for m in MERCADOS for w in v[CLASE[m]]] + [("NKD", "ASIA"), ("NQ", "ASIA"), ("GC", "ASIA")]


# ---------------------------------------------------------------- memoria
def _igual(x: dict) -> tuple:
    """Dos bases que hicieron las mismas operaciones, aunque la ficha diga otra cosa."""
    return x["m"], x["v"], x["fam"], x["falso"], x.get("ops"), x.get("t1"), x.get("t2"), x.get("t3"), x.get("tA"), x.get("tB")


def anotar(lineas: list) -> None:
    """Suma una salida a la memoria: evidencia por brazo (sólo taller, sin repetidas ni hijas) y estrategias terminadas distintas."""
    ya = {_igual(x) for x in _lineas(casa() / "terminadas.jsonl.gz")}; L = []
    for x in lineas:
        k = _igual(x)
        if x["paso"] and k in ya: continue
        ya.add(k); L.append(x)
    lineas = L
    f = casa() / "brazos.json"; B = json.loads(f.read_text(encoding="utf8")) if f.exists() else {}
    for x in lineas:
        if x.get("hija"): continue
        b = B.setdefault(f"{x['m']}|{x['v']}|{x['fam']}", {k: [0, 0., 0.] for k in "rf"} | dict(seg=0.)); y = x["tB"] if x["paso"] else 0.; c = b["f" if x["falso"] else "r"]; c[0] += 1; c[1] += y; c[2] += y * y; b["seg"] += x["seg"]
    f.write_text(json.dumps(B), encoding="utf8")
    with gzip.open(casa() / "terminadas.jsonl.gz", "at", encoding="utf8") as fh:
        for x in lineas:
            if "final" in x and x["paso"]: fh.write(json.dumps(x) + "\n")
    libres = [{k: x.get(k) for k in ("m", "v", "fam", "falso", "paso", "etapa", "t1", "t2", "t3", "tB", "seg")} | dict(fin="final" in x) for x in lineas if x["libre"]]
    with (casa() / "sin_corte.jsonl").open("a", encoding="utf8") as fh: fh.writelines(json.dumps(x) + "\n" for x in libres)


def sumar(lineas: list) -> None:
    """Reglas del modo conjunto, reales y falsas."""
    with gzip.open(casa() / "conjunto.jsonl.gz", "at", encoding="utf8") as fh: fh.writelines(json.dumps(x) + "\n" for x in lineas)


def evidencia(b: dict) -> tuple[float, float]:
    """Ventaja de lo real sobre lo falso en meses que no eligieron, con un previo escéptico (cero, equivalente a 24 bases)."""
    m, v = [], []
    for k in "rf": n, s, q = b[k]; m.append(s / (n + 24)); v.append((q + 24 * .3) / (n + 24) / (n + 24))
    return m[0] - m[1], sum(v) ** .5


def elegir(cfg: dict, semilla: int, hay=None) -> dict:
    """Sorteo de Thompson: cada brazo saca un número de lo que se sabe de él; van los grupos con mejores números. Lo que ya se vio malo casi no vuelve."""
    from edgelab import costos
    f = casa() / "brazos.json"; B = json.loads(f.read_text(encoding="utf8")) if f.exists() else {}; g = np.random.default_rng(semilla); vacio = dict(r=[0, 0., 0.], f=[0, 0., 0.]); S = {}
    for x in _lineas(casa() / "terminadas.jsonl.gz"): S.setdefault((x["m"], x["v"], x["fam"]), {"r": [], "f": []})["f" if x["falso"] else "r"].append(x["q"])
    T = []
    for m, v in (x for x in grupos() if hay is None or x[0] in hay):
        z = {fam: float(g.normal(*evidencia(B.get(f"{m}|{v}|{fam}", vacio)))) for fam in FAMILIAS}; fs = [k for k in sorted(z, key=z.get, reverse=True) if z[k] > 0][:8]
        if fs: T.append((float(np.mean([z[k] for k in fs[:4]])), dict(m=m, v=v, familias=fs, costo=costos.friccion_rt_puntos(MICRO.get(m, m), "base"), semillas={k: {a: q[-12:] for a, q in S[(m, v, k)].items()} for k in fs if (m, v, k) in S})))
    T.sort(key=lambda t: -t[0]); return dict(semilla=semilla, minutos=cfg["minutos"], tope=cfg["tope"], tareas=[t for _, t in T[:cfg["tareas"]]])


# ---------------------------------------------------------------- correr
def paquete(pedido: dict, datos: str | None = None, cache: str | None = None, procesos: int | None = None, salida: str | None = None) -> str:
    """Programa autosuficiente: código exacto con su huella, sin claves, sin internet."""
    fs = {"edgelab/__init__.py": "", "edgelab/holdout.py": (RAIZ / "edgelab/holdout.py").read_text(encoding="utf8")} | {f"edgelab/forja/{n}.py": (RAIZ / f"edgelab/forja/{n}.py").read_text(encoding="utf8") for n in ("__init__", "datos", "panel", "carrera", "conjunto", "kernel")}
    raw = json.dumps(fs, sort_keys=True).encode(); sha = hashlib.sha256(raw).hexdigest(); b = base64.b64encode(zlib.compress(raw, 9)).decode()
    return f'''import base64,gzip,hashlib,json,os,subprocess,sys,tempfile,time,zlib
from pathlib import Path
T0=time.time();raw=zlib.decompress(base64.b64decode("{b}"))
if hashlib.sha256(raw).hexdigest()!="{sha}":raise ValueError("huella")
tmp=Path(tempfile.mkdtemp())
for p,x in json.loads(raw).items():
    f=tmp/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(x,encoding="utf8")
ped=json.loads({json.dumps(json.dumps(pedido))});ped["inicio"]=T0;ped["cache"]={cache!r} or str(tmp/"velas");(tmp/"pedido.json").write_text(json.dumps(ped))
datos={datos!r}
if not datos:                                        # los mercados pueden venir repartidos en varios depósitos
    datos=tmp/"datos";datos.mkdir()
    for f in Path("/kaggle/input").rglob("*.parquet"):
        if not (datos/f.name).exists():(datos/f.name).symlink_to(f)
    datos=str(datos)
sal=Path({salida!r} or "/kaggle/working");tr=tmp/"trabajo";tr.mkdir()
env=dict(os.environ,PYTHONPATH=str(tmp),PYTHONUTF8="1",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",PYTHONWARNINGS="ignore");N={procesos!r} or os.cpu_count()
ps=[subprocess.Popen([sys.executable,"-m","edgelab.forja.kernel",str(tmp/"pedido.json"),str(i),datos,str(tr)],env=env,cwd=str(tmp)) for i in range(N)];rc=[None]*N
while None in rc:                                    # si uno cae, se apaga todo: esperar a los demás sólo gasta el cupo
    time.sleep(1);rc=[p.poll() for p in ps]
    if any(rc):
        for p in ps:p.kill()
        rc=[p.wait() for p in ps]
with gzip.open(sal/"forja.jsonl.gz","wt",encoding="utf8") as g:
    for f in sorted(tr.glob("bases_*.jsonl")):g.write(f.read_text(encoding="utf8"))
br=[json.loads(x) for f in sorted(tr.glob("brazos_*.jsonl")) for x in f.read_text(encoding="utf8").splitlines()]
(sal/"kernel.json").write_text(json.dumps(dict(rc=rc,segundos=round(time.time()-T0),cpus=N,huella="{sha}",hechas=len(br),pedidas=len(ped["tareas"]),brazos=br)))
print("LISTO",round(time.time()-T0),"s",len(br),"de",len(ped["tareas"]))
if any(rc):raise SystemExit(f"fallaron {{rc}}")
'''


def _kaggle(cfg: dict, cuenta: str, *a) -> str:
    env = dict(os.environ, EDGELAB_KAGGLE_OWNER=cuenta, EDGELAB_KAGGLE_DATASET_OWNERS=cfg["dataset"].split("/")[0]); h = Path(cfg["herramienta"]); return subprocess.run([sys.executable, h.name, *a], cwd=h.parent, env=env, capture_output=True, text=True).stdout


def _hay(cfg: dict, cuenta: str) -> tuple[str, ...]:
    """Mercados del depósito que esa cuenta puede leer. Se pregunta antes de gastar un lugar."""
    env = dict(os.environ, EDGELAB_KAGGLE_OWNER=cuenta); h = Path(cfg["herramienta"]); c = "import sys,json;sys.path.insert(0,'.');from kaggle_kernel import curl,api_de;print(curl([api_de(sys.argv[1])+'/datasets/list/'+sys.argv[2]+'?pageSize=200']))"
    f = set()
    for x in depositos(cfg, cuenta):
        try: f |= {y["name"] for y in json.loads(subprocess.run([sys.executable, "-c", c, cuenta, x], cwd=h.parent, env=env, capture_output=True, text=True).stdout).get("datasetFiles", [])}
        except (ValueError, KeyError): continue
    return tuple(m for m in MERCADOS if f"{m}_M1_nonadj_utc.parquet" in f)


def _estado(cfg, l) -> str:
    try: return str(json.loads(_kaggle(cfg, l["cuenta"], "status", "--slug", l["slug"])).get("status", "?")).lower()
    except ValueError: return "?"


def vuelta() -> dict:
    """Una pasada, de a una por vez: si otra ventana está en eso, no hace nada."""
    c = casa() / "vuelta.candado"
    if c.exists() and time.time() - c.stat().st_mtime > 900: c.unlink(missing_ok=True)      # quedó de una que se cortó
    try: os.close(os.open(c, os.O_CREAT | os.O_EXCL))
    except FileExistsError: return dict(ocupado="otra ventana está recogiendo o lanzando")
    try: return _vuelta()
    finally: c.unlink(missing_ok=True)


def _vuelta() -> dict:
    """Recoge lo terminado y lanza en los lugares libres. Se puede cortar en cualquier momento: todo queda anotado en lanzamientos.json."""
    cfg = config(); f = casa() / "lanzamientos.json"; L = json.loads(f.read_text(encoding="utf8")) if f.exists() else []; h = dict(recogidos=0, fallados=0, lanzados=0, corriendo=0)
    guardar = lambda: f.write_text(json.dumps(L, indent=0), encoding="utf8")
    for l in [l for l in L if l["estado"] == "corriendo"]:
        e = _estado(cfg, l); viejo = time.time() - l["hora"] > 60 * (cfg["minutos"] + 90)
        if "complete" in e:
            d = casa() / "salidas" / l["slug"].split("/")[1]; d.mkdir(parents=True, exist_ok=True)
            for n in ("kernel.json", "forja.jsonl.gz"): _kaggle(cfg, l["cuenta"], "output", "--slug", l["slug"], "--file", n, "--out", str(d / n))
            try: (anotar if l.get("modo") != "conjunto" else sumar)(_lineas(d / "forja.jsonl.gz")); l["estado"] = "recogido"; l["segundos"] = json.loads((d / "kernel.json").read_text(encoding="utf8"))["segundos"]; h["recogidos"] += 1
            except (OSError, ValueError, EOFError) as x: l["intentos"] = l.get("intentos", 0) + 1; l["error"] = repr(x)[:120]; l["estado"] = "corriendo" if l["intentos"] < 3 else "sin_salida"
        elif "error" in e or "cancel" in e or viejo: l["estado"] = "fallado"; h["fallados"] += 1
        guardar()
    seguidos = [l["estado"] for l in L if l["estado"] != "corriendo" and not l.get("visto")][-3:]
    if len(seguidos) == 3 and "recogido" not in seguidos: h["freno"] = "tres fallas seguidas: no lanzo más hasta que alguien mire (corregida la causa, poner visto: true en lanzamientos.json)"; return h
    for c in cfg["cuentas"]:
        libres = cfg["por_cuenta"] - sum(l["cuenta"] == c and l["estado"] == "corriendo" for l in L)
        if libres < 1: continue
        hay = _hay(cfg, c)
        if not hay: h.setdefault("sin_acceso", []).append(c); continue
        for _ in range(cfg["por_cuenta"] - sum(l["cuenta"] == c and l["estado"] == "corriendo" for l in L)):
            n = len(L); ped = dict(modo="conjunto", semilla=1000 * (n + 1), minutos=cfg["minutos"], tareas=[]) if cfg["modo"] == "conjunto" else elegir(cfg, 1000 * (n + 1), hay)
            if not ped["tareas"] and "modo" not in ped: h["freno"] = "ningún brazo promete"; break
            d = casa() / "pedidos" / f"{n:04d}"; d.mkdir(parents=True, exist_ok=True); (d / "main.py").write_text(paquete(ped), encoding="utf8"); slug = f"{c}/edgelab-forja-{n:04d}"
            r = _kaggle(cfg, c, "push", "--slug", slug, "--title", slug.split("/")[1].replace("-", " "), "--script", str(d / "main.py"), *(y for x in depositos(cfg, c) for y in ("--dataset", x))); ok = '"hasError":false' in r.replace(" ", "")
            L.append(dict(n=n, cuenta=c, slug=slug, hora=time.time(), estado="corriendo" if ok else "fallado", modo=ped.get("modo", "brazos"), mercados=len(hay), tareas=[f"{t['m']}/{t['v']}" for t in ped["tareas"]]) | ({} if ok else dict(error=r[-200:]))); h["lanzados"] += ok; guardar()
            if not ok: break
    h["corriendo"] = sum(l["estado"] == "corriendo" for l in L); return h


def correr() -> None:
    while True:
        try: print(time.strftime("%d/%m %H:%M"), vuelta(), flush=True)
        except (OSError, ValueError) as x: print(time.strftime("%d/%m %H:%M"), "error, sigo:", repr(x)[:200], flush=True)
        time.sleep(config()["pausa"])


def local(minutos: float = 3, procesos: int = 2, tareas: int = 3) -> dict:
    """Lo mismo que Kaggle pero acá, con el mismo programa empaquetado y aislado."""
    cfg = config() | dict(minutos=minutos, tareas=tareas); n = int(time.time()); d = casa() / "salidas" / f"local-{n}"; d.mkdir(parents=True); junto = cfg["modo"] == "conjunto"
    ped = dict(modo="conjunto", semilla=n, minutos=minutos, tareas=[]) if junto else elegir(cfg, n % 10**6, presentes(cfg["datos_locales"]))
    (d / "main.py").write_text(paquete(ped, cfg["datos_locales"], str(casa() / "velas"), procesos, str(d)), encoding="utf8"); r = subprocess.run([sys.executable, "-I", str(d / "main.py")], cwd=d, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-1500:])
    (sumar if junto else anotar)(_lineas(d / "forja.jsonl.gz")); return json.loads((d / "kernel.json").read_text(encoding="utf8"))


# ---------------------------------------------------------------- canasta
def canasta(X: list, maximo: int = 40, corr: float = .5) -> dict | None:
    """Elige con el taller (mejor t primero, sin parecidas) y mide en el examen, todas con el mismo riesgo."""
    import pandas as pd
    from .datos import particion
    if not X: return None
    X = sorted(X, key=lambda x: -x["final"]["t"])[:400]; D = pd.DataFrame({i: pd.Series(x["serie"][1], x["serie"][0]) for i, x in enumerate(X)}).fillna(0.).sort_index(); p = particion(D.index.to_numpy()); T, E = D[p == 1], D[p == 2]; T = T / T.std(); C = np.nan_to_num(np.corrcoef(T.to_numpy().T)).reshape(len(X), -1); el = []
    for i in range(len(X)):
        if len(el) < maximo and all(C[i, j] < corr for j in el): el.append(i)
    e = (E[el] / D[p == 1][el].std()).sum(axis=1); m = e.groupby(e.index // 100).sum(); ex = [X[i]["examen"] for i in el if X[i]["examen"]["neto"] is not None]
    return dict(estrategias=len(el), de=len(X), ops_mes=round(sum(X[i]["final"]["ops_mes"] for i in el)), examen_t=round(float(m.mean() / m.std() * len(m) ** .5), 2) if len(m) > 2 else None, examen_meses_positivos=round(float((m > 0).mean()), 2), examen_neto_medio=round(float(np.mean([v["neto"] for v in ex])), 4), examen_bruto_medio=round(float(np.mean([v["bruto"] for v in ex])), 4), positivas=round(float(np.mean([v["neto"] > 0 for v in ex])), 2), elegidas=[(X[i]["m"], X[i]["v"], X[i]["fam"], X[i]["final"], X[i]["examen"]) for i in el[:15]])


def corte() -> dict | None:
    """Cuánto cuesta cortar temprano: una de cada doce bases corre completa igual, y acá se mira qué se habría perdido."""
    X = _lineas(casa() / "sin_corte.jsonl")
    if not X: return None
    a = [x for x in X if x["fin"]]; return dict(completas=len(X), habrian_pasado=round(float(np.mean([x["paso"] for x in X])), 3), terminadas=len(a), perdidas_reales=sum(not x["paso"] for x in a if not x["falso"]), perdidas_falsas=sum(not x["paso"] for x in a if x["falso"]))


def estado() -> dict:
    f = casa() / "brazos.json"; B = json.loads(f.read_text(encoding="utf8")) if f.exists() else {}; X = _lineas(casa() / "terminadas.jsonl.gz"); f = casa() / "lanzamientos.json"; L = json.loads(f.read_text(encoding="utf8")) if f.exists() else []; r, v = ([x for x in X if bool(x["falso"]) == k] for k in (False, True)); n = sum(b["r"][0] for b in B.values()); q = sorted(((k, *(round(u, 3) for u in evidencia(b))) for k, b in B.items()), key=lambda t: -t[1] / t[2])
    return dict(bases_reales=n, bases_falsas=sum(b["f"][0] for b in B.values()), variantes_miradas=n * PARES, terminadas_reales=len(r), terminadas_falsas=len(v), brazos_vistos=len(B), mejores_brazos=q[:8], corte=corte(), kernels={e: sum(l["estado"] == e for l in L) for e in {l["estado"] for l in L}}, canasta_real=canasta(r), canasta_falsa=canasta(v), conjunto=resumen(_lineas(casa() / "conjunto.jsonl.gz")))


def cli(a: list[str]) -> int:
    o = a[0] if a else "estado"
    if o == "correr": correr()
    elif o in ("vuelta", "estado"): print(json.dumps(globals()[o](), ensure_ascii=False, indent=1))
    elif o == "local": k = local(*(t(x) for t, x in zip((float, int, int), a[1:]))); print(json.dumps({x: k[x] for x in ("segundos", "hechas", "pedidas", "rc")}))
    else: print(__doc__); return 2
    return 0
