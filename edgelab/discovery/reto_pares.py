"""Reto local M1. Sin apertura de resultados en mercados reales."""
from pathlib import Path
import hashlib
import json
import secrets
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from edgelab.discovery import forma_m1 as F, pares_m1 as P, banco_m1 as B

ARCHIVOS = [Path(m.__file__) for m in (P,F,B,B.EJ,B.G)] + [
    Path(__file__),B.PLANTILLAS,B.G.ROOT/"edgelab/discovery/scan.py",
    *(B.G.ROOT/"docs/research"/f"M1_PARES_{k}.md" for k in ("PLAN","V2","CIEGO"))]
CANTIDADES = dict(nulo=120,debil=100,fuerte=50,desaparece=50)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def estado():
    def git(*cmd):
        return subprocess.check_output(["git","-c","safe.directory="+B.G.ROOT.as_posix(),
            "-c","core.fsmonitor=false",*cmd],cwd=B.G.ROOT,text=True).strip()
    return dict(head=git("rev-parse","HEAD"),dirty=bool(git("status","--porcelain")),
                hashes={p.name:sha(p) for p in ARCHIVOS})


def escribir(path,x):
    with path.open("x",encoding="utf8") as f:
        json.dump(x,f,allow_nan=False,sort_keys=True)


def desafio(rel,mask,amp,rng):
    # Cero impacto antes de 09:15 NY. La escala usa únicamente sesiones previas.
    base = F.reconstruir(rel,mask)
    n = base.shape[1]
    rango = np.nanmax(base[:,:,:,1],axis=2)-np.nanmin(base[:,:,:,2],axis=2)
    previo = np.zeros_like(rango)
    previo[:,20:] = np.lib.stride_tricks.sliding_window_view(rango,20,axis=1)[:,:-1].mean(axis=2)
    impulso = rel[:,:,1:885,3].sum(axis=2)
    objetivo = -amp*previo*np.tanh(impulso/np.maximum(.32*previo,.25))
    activo = rng.random(n)<.83
    centro = rng.uniform(1000,1230,n)
    edad = np.arange(F.MIN)[None,:]
    curva = 1/(1+np.exp((centro[:,None]-edad)/rng.uniform(24,62,(n,1))))
    curva = np.maximum(curva-curva[:,915:916],0)
    despl = np.rint(4*objetivo[:,:,None]*activo[:,None]*curva)/4
    # Mantener continuidad entre cierres y aperturas incluso con minutos faltantes.
    for j in range(2):
        d = despl[j][mask[j]]
        cambio = np.column_stack([np.r_[0.,d[:-1]],d])
        cambio[np.r_[0,mask[j].sum(axis=1).cumsum()[:-1]],0] = 0.
        x = base[j][mask[j]]
        x[:,0] += cambio[:,0]
        x[:,3] += d
        x[:,1] += cambio.max(axis=1)
        x[:,2] += cambio.min(axis=1)
        base[j][mask[j]] = x
    return base


def preparar(root):
    global MUESTRAS
    data = F.fuente(root,2022,2024)
    MUESTRAS = [F.muestra(data,2022,2023),F.muestra(data,2024,2024)]
    P.universo()


def mundo(plan):
    tipo,seed = plan
    bloques = []
    for b in range(4):
        rng = np.random.default_rng([seed,b])
        fechas,px,_ = MUESTRAS[b//2]
        rel,mask = F.innovaciones(fechas,px,120,rng,20)
        amp = {"nulo":0.,"debil":.16,"fuerte":.55,"desaparece":.55 if b<2 else 0.}[tipo]
        velas = desafio(rel,mask,amp,rng)
        fechas_destino = B.calendario(b)[1][::F.MIN]
        contextos = [dict(F.contexto(fechas_destino,x),artificial=True) for x in velas]
        bloques.append(P.medidas(contextos))
    return P.predecir(bloques,seed)


def correr(root,destino):
    inicio = estado()
    if inicio["hashes"]["pares_m1.py"]!="19bb3c6f8197200dc956900946f386f34f420441750a36a7a8429daad706f96c":
        raise ValueError("detector modificado")
    destino.mkdir(exist_ok=False)
    plan = [(k,secrets.randbits(63)) for k,n in CANTIDADES.items() for _ in range(n)]
    secrets.SystemRandom().shuffle(plan)
    sello = hashlib.sha256(json.dumps(plan).encode()).hexdigest()
    escribir(destino/"sello.json",dict(inicio=inicio,sello=sello,fuentes={s: F.HUELLAS[s] for s in F.PANEL},costos=P.universo()[1]))
    pred = destino/"predicciones.jsonl"
    with ProcessPoolExecutor(4,initializer=preparar,initargs=(root,)) as pool, pred.open("x") as f:
        for i,salida in enumerate(pool.map(mundo,plan),1):
            print(json.dumps(salida,allow_nan=False),file=f,flush=True)
            if i%20==0:
                print(i,flush=True)
    fin = estado()
    if inicio!=fin:
        raise ValueError("cambio de base")
    escribir(destino/"cierre.json",dict(fin=fin,sha=sha(pred)))
    escribir(destino/"clave.json",plan)


if __name__=="__main__":
    correr(sys.argv[1],Path(sys.argv[2]))
