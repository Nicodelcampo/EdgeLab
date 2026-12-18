"""Prueba aislada: sólo precios artificiales, sin lector de mercado ni etiquetas en el detector."""
from __future__ import annotations

import json
from functools import lru_cache
import numpy as np
import pandas as pd

from edgelab.discovery.scan import cell_z, max_null, p_value
from edgelab.holdout import a5_bloque
from edgelab.research import generador_viable as G, ejecucion as EJ

SEMILLA = 771921
ESCENARIOS = dict(nulo=200, estres=200, inventario=100, flujo=100, fuerte=100, desaparece=100)
INVENTARIO = "noche_vs_dia_reversion"
FLUJO = "asia_a_europa"
PLANTILLAS = G.ROOT / "config/generador/plantillas_indices_v1.json"
MIN = 1380


@lru_cache(None)
def calendario(b):
    # Fechas son etiquetas del reloj, no series financieras.
    inicio = ("1997-10-02", "1998-11-03", "2006-01-03", "2010-11-01")[b]
    d = pd.bdate_range(inicio, periods=120)
    ses = d.strftime("%Y%m%d").to_numpy(dtype=np.int64)
    if not all(a5_bloque(i) == "DESC" for i in ses):
        raise ValueError("cambió el calendario de pruebas")
    medianoche = d.tz_localize("America/New_York").as_unit("s").asi8
    t = medianoche[:, None] + np.arange(-359, 1021) * 60
    return t.ravel(), np.repeat(ses, MIN)


def mercado(seed, b, intensidad=0., flujo=False, estres=False):
    """Presión distribuida desde un shock latente ya ocurrido; sin consultar eventos."""
    t, ses = calendario(b)
    rng = np.random.default_rng(seed)
    n = len(t)//MIN
    m = np.arange(-360,1020)
    perfil = (.45 + .4*(m >= 180) + .55*(m >= 570)
              + 1.1*np.exp(-((m-570)/35)**2) + .6*np.exp(-((m-950)/40)**2))
    vol = rng.normal(size=n)
    for i in range(1,n):
        vol[i] = .91*vol[i-1] + .4146*vol[i]
    escala = np.exp(np.clip(vol * (.65 if estres else .38), -1.3, 1.3))
    # Mezcla de escalas y saltos simétricos. No compensar fricción.
    z = rng.normal(size=(n,MIN))
    z *= np.where(rng.random(z.shape) < (.008 if estres else .002), 8., 1.)
    dx = z*perfil
    dx[:,0] += rng.normal(0,5,n)
    # Variable latente continua: desde la reapertura hasta 00:45 o 08:45.
    corte = 405 if flujo else 885
    shock = dx[:,:corte].sum(1)/np.linalg.norm(perfil[:corte])
    inicio = corte + rng.integers(30,110,n)
    duracion = rng.uniform(80,170,n) if flujo else rng.uniform(130,280,n)
    edad = np.arange(MIN)[None,:] - inicio[:,None]
    kernel = np.exp(-np.maximum(edad,0)/duracion[:,None])*(edad>=0)
    kernel /= kernel.sum(1,keepdims=True)
    magnitud = intensidad*(1 if flujo else -1)*np.tanh(shock)*np.linalg.norm(perfil[corte:])
    dx += kernel*magnitud[:,None]
    dx *= escala[:,None]
    c = np.rint((10000 + dx.ravel().cumsum())*4)/4
    o = np.r_[10000.,c[:-1]]
    o[::MIN] = c[::MIN]
    mecha = np.rint(np.abs(rng.normal(size=(n,MIN))) * escala[:,None]*perfil*1.6).ravel()/4
    h = np.maximum(o,c)+mecha
    l = np.minimum(o,c)-np.r_[0.,mecha[:-1]]
    # Orden de pseudo-ticks del lector M1NT8 rápido.
    sube = c >= o
    px = np.column_stack([o,np.where(sube,l,h),np.where(sube,h,l),c]).ravel()
    return dict(t=t,ses=ses,o=o,h=h,l=l,c=c,tick=.25,m1_sintetico=True,
                tpx=px,tstart=np.arange(len(t)+1)*4)


@lru_cache(None)
def reglas():
    plantillas = json.loads(PLANTILLAS.read_text(encoding="utf8"))
    permitidos = {"siempre","mov","compresion","dia","quiebre","falso_quiebre"}
    internas = [p for p in plantillas if all(not cd or cd["tipo"] in permitidos
                for cd in (p["cond"],p.get("filtro")))]
    rs = [x["regla"] for x in G.compilar_fuentes(internas,["ES"])["propuestas"]]
    if not {INVENTARIO,FLUJO} <= {r["mecanismo"] for r in rs}:
        raise ValueError("cambió el universo")
    return rs


@lru_cache(None)
def costo():
    return G._friccion("ES")


def panel(ctx, rs, friccion):
    """Ruta de ops_de_plantillas, sin invertir el lado ni sustituir la ejecución."""
    E = G.eventos_de(rs, ctx, solo_bloques=("DESC",))
    ses = ctx["ses"]
    fechas = np.unique(ses)
    M = np.zeros((len(fechas),len(rs)))
    N = np.zeros_like(M)
    _, _, _, atr, rapido = G._sesiones(ses,ctx["h"],ctx["l"],ctx["c"])
    pesos = np.clip(np.nan_to_num(atr/rapido,nan=1.),.5,2.)
    if len(E):
        spec, = G.EJECUCIONES
        D = EJ.desenlaces(E,ctx,[spec])
        col = EJ.nombre(spec)
        riesgo = D["k_"+col].to_numpy()
        neto = D["r_"+col].to_numpy() - friccion/riesgo
        idx = np.searchsorted(fechas,ses[E.k.to_numpy()])
        j = E[[r["id"] for r in rs]].to_numpy().argmax(axis=1)
        ok = np.isfinite(neto) & (riesgo>0)
        np.add.at(M,(idx[ok],j[ok]),neto[ok])
        np.add.at(N,(idx[ok],j[ok]),1)
    return M,N,pesos


def elegir(datos, ponderar, seed, candidata=None, detalle=False, alfa=.05, sorteos=399):
    """Máximo z de la familia con nulo de signos por sesión. Devuelve la columna si p <= alfa; con `detalle`,
    un dict con la columna de máximo z (aunque no pase), su z, su p familiar y su n de operaciones."""
    M,N,W = datos
    z,_,cols,panel_z = cell_z(M*W[:,None] if ponderar else M,N,30)
    if candidata is not None:
        keep = cols==candidata
        z,cols,panel_z = z[keep],cols[keep],panel_z[:,keep]
    vacio = dict(columna=None,z=None,p=1.,n=0,pasa=False)
    if not len(z):
        return vacio if detalle else None
    k = int(z.argmax())
    if z[k]<=0 or M[:,cols[k]].sum()<=0:
        return dict(vacio,columna=int(cols[k]),z=float(z[k]),n=int(N[:,cols[k]].sum())) if detalle else None
    nulo = max_null(panel_z,sorteos,seed,one_sided=True)
    p = p_value(z[k],nulo)
    if detalle:
        return dict(columna=int(cols[k]),z=float(z[k]),p=float(p),n=int(N[:,cols[k]].sum()),pasa=bool(p<=alfa),
                    sorteos=int(sorteos))
    return int(cols[k]) if p<=alfa else None


def ensayo(tarea):
    escenario, i = tarea
    clave = [SEMILLA,list(ESCENARIOS).index(escenario),i]
    rs = reglas()
    flujo = escenario=="flujo"
    objetivo = FLUJO if flujo else INVENTARIO
    fuerza = dict(nulo=0.,estres=0.,inventario=.16,flujo=.16,fuerte=.55,desaparece=.55)[escenario]
    bloques = []
    for b in range(4):
        amp = 0. if b>=2 and escenario=="desaparece" else fuerza
        ctx = mercado(clave+[b],b,amp,flujo,escenario=="estres")
        bloques.append(panel(ctx,rs,costo()))
        del ctx
    filas = {}
    for metodo in "ABC":
        d,r = bloques[0],bloques[2]
        if metodo=="C":
            d,r = (tuple(np.concatenate(v) for v in zip(*bloques[j:j+2])) for j in (0,2))
        j = elegir(d,metodo=="B",clave+[4])
        rep = j is not None and elegir(r,metodo=="B",clave+[5],j)==j
        verdad = bool(fuerza and j is not None and rs[j]["mecanismo"]==objetivo)
        elegible = any(x["mecanismo"]==objetivo and min(d[1][:,k].sum(),r[1][:,k].sum())>=30
                       for k,x in enumerate(rs))
        filas[metodo] = dict(elegible=bool(fuerza and elegible), nomina=j is not None,
                             identifica=verdad, confirma=rep, recupera=rep and verdad and escenario!="desaparece",
                             id=None if j is None else rs[j]["id"])
    return filas


def correr(procesos=3):
    from concurrent.futures import ProcessPoolExecutor
    import sys
    import hashlib
    import subprocess
    from pathlib import Path

    def estado():
        def git(*args):
            return subprocess.check_output(["git","-c","safe.directory="+G.ROOT.as_posix(),
                                            "-c","core.fsmonitor=false",*args],cwd=G.ROOT,text=True).strip()
        archivos = [PLANTILLAS,Path(__file__),Path(G.__file__),Path(EJ.__file__),
                    G.ROOT/"edgelab/discovery/scan.py",G.ROOT/"docs/research/BANCO_M1_PROTOCOLO.md"]
        return dict(head=git("rev-parse","HEAD"),dirty=bool(git("status","--porcelain")),
                    sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in archivos})

    inicio = estado()
    tareas = [(e,i) for e,n in ESCENARIOS.items() for i in range(n)]
    with ProcessPoolExecutor(max_workers=procesos) as pool:
        salida = {}
        for j,((e,i),filas) in enumerate(zip(tareas,pool.map(ensayo,tareas)),1):
            salida.setdefault(e,[]).append(filas)
            if j%50==0:
                print(j,"/",len(tareas),file=sys.stderr,flush=True)
    fin = estado()
    if inicio != fin:
        raise RuntimeError("cambió la base durante la prueba")
    return dict(inicio=inicio,fin=fin,semilla=SEMILLA,reglas=reglas(),costo=costo(),
                sintetico=True,ventana=[int(calendario(i)[1][0]) for i in range(4)],mundos=salida)
