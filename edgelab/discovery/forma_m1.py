"""Calibración de forma ES/NQ. El camino real no llama al simulador de operaciones."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

from edgelab.discovery import banco_m1 as B
from edgelab.metasimu import roll_nt8
from edgelab.research import catalogo_condiciones as CC
from edgelab.sdk.stats import bloques_contiguos
from edgelab import holdout

HUELLAS = {"ES":"5b000bc44191bafd3d220bc71ce75efeeb3fc72981bcf93f92e95b17809bd50e",
           "NQ":"997bd50872962d51db5dc1107680a1acec90ae10c4e69b2b50229966cb60a48b",
           "YM":"4f77b42571bbbc3b264d82e02de96155e4ab26ce754b5f4f82325073bed9cc0a",
           "RTY":"d9bf155c492ad1a04d24eb5a9c632b80066e963d5098cf3c3a8a785e365d065e",
           "EMD":"c7d7cb9d7fc83c950c2dd4e7b33176b9c4859b22f6b025fc7cbf49606aae554f"}
MIN = B.MIN
PANEL = ("ES", "NQ")                       # activos del banco sintético; HUELLAS puede tener más
PASOS = {"RTY": .1, "EMD": .1}           # tick de precio; el resto cotiza en cuartos (YM en enteros, múltiplo de .25)


def leer(root,s,desde=2016,hasta=2024):
    import duckdb
    from tools.datos import _sha
    if not 2016<=desde<=hasta<=2025:
        raise ValueError("ventana no permitida")
    p = Path(root)/f"{s}_M1_nonadj_utc.parquet"
    if _sha(p)!=HUELLAS[s]:
        raise ValueError("fuente distinta")
    # Predicado por sesión antes de convertir a pandas. No usar el lector que
    # materializa todos los precios antes de filtrar. Timestamp de apertura UTC.
    dias = pd.bdate_range(f"{desde}-01-01",f"{hasta}-12-31")
    dias = dias[[holdout.a5_bloque(f)=="DESC" for f in dias.strftime("%Y%m%d")]]
    def utc(d):
        return d.tz_localize("America/New_York").tz_convert("UTC").tz_localize(None).to_pydatetime()
    ventanas = pd.DataFrame(dict(inicio=utc(dias-pd.Timedelta(hours=6)),fin=utc(dias+pd.Timedelta(hours=17))))
    with duckdb.connect(config={"threads":2}) as con:
        con.register("dias_desc",ventanas)
        m = con.execute("""SELECT datetime,open,high,low,close FROM read_parquet(?)
            JOIN dias_desc ON datetime>=inicio AND datetime<fin ORDER BY datetime""",[str(p)]).df().set_index("datetime")
    m.columns = list("ohlc")
    m.index = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    if not m.index.is_unique or not m.index.is_monotonic_increasing:
        raise ValueError("orden o duplicados")
    f = CC.fecha_operativa(m.index)
    if not np.isin(f,dias.strftime("%Y%m%d").astype(int)).all():
        raise ValueError("fecha no habilitada")
    vals = m.to_numpy()
    paso = PASOS.get(s, .25)
    if not np.isfinite(vals).all() or (np.abs(np.round(vals/paso)-vals/paso)>1e-6).any():
        raise ValueError("precio no válido")
    return m,f


def fuente(root,desde=2016,hasta=2024,simbolos=("ES","NQ")):
    # el banco es ES+NQ; HUELLAS tiene más índices (control IBS) y no define el panel
    datos = [leer(root,s,desde,hasta) for s in simbolos]
    return datos


def muestra(datos,desde,hasta,simbolos=("ES","NQ")):
    if len(datos)!=len(simbolos):
        raise ValueError("datos y simbolos no coinciden")
    partes,rolls = [],set()
    for (m,f),s in zip(datos,simbolos):
        d = m[(f//10000>=desde)&(f//10000<=hasta)]
        rolls.update(CC.saltos_por_empalme(d,s,roll_nt8))
        partes.append(d)
    counts = pd.concat([pd.Series(CC.fecha_operativa(m.index)).value_counts() for m in partes],axis=1).fillna(0)
    eleg = counts.min(axis=1)>=.95*MIN
    fechas = np.sort(counts.index[eleg & ~counts.index.isin(rolls)].to_numpy(dtype=np.int64))
    base = pd.to_datetime(fechas.astype(str)).as_unit("ns").asi8
    idx = pd.to_datetime((base[:,None]+np.arange(-360,1020)*60_000_000_000).ravel())
    px = np.stack([m.reindex(idx).to_numpy().reshape(-1,MIN,4) for m in partes])
    info = dict(union=len(counts),insuficientes=int((~eleg).sum()),empalmes=int(eleg.sum()-len(fechas)),
                usadas=len(fechas),ausencia=np.isnan(px[:,:,:,0]).mean(axis=(1,2)).tolist())
    return fechas,px,info


def contexto(fechas,px):
    d = pd.to_datetime(fechas.astype(str)).tz_localize("America/New_York").as_unit("s").asi8
    t = (d[:,None]+60*np.arange(-359,1021)).ravel()
    mask = np.isfinite(px[:,:,0].ravel())
    return dict(t=t[mask],ses=np.repeat(fechas,MIN)[mask],
                **dict(zip("ohlc",px.reshape(-1,4)[mask].T)))


def donantes(fechas,n,rng,largo=5):
    bloques = bloques_contiguos(fechas,["DESC"]*len(fechas))
    ok = np.flatnonzero(bloques[largo-1:]==bloques[:len(bloques)-largo+1])
    return (rng.choice(ok,size=(n+largo-1)//largo)[:,None]+np.arange(largo)).ravel()[:n]


def innovaciones(fechas,px,n,rng,largo=5,indices=None,signo_por="minuto"):
    """signo_por: 'minuto' (invierte cada minuto: borra tendencia intradía y apalancamiento),
    'sesion' (un signo por sesión: conserva la forma del camino) o 'ninguno'."""
    ids = donantes(fechas,n,rng,largo) if indices is None else indices
    x = px[:,ids]
    # Separar hueco de apertura y cuerpo. Reiniciar nivel al día siguiente
    # sin saltos ficticios entre plantillas. Hueco nocturno sólo entre días vecinos.
    m = x.shape[0]
    if signo_por == "minuto":
        signo = rng.choice([-1.,1.],size=(n,MIN))
    elif signo_por == "sesion":
        signo = np.repeat(rng.choice([-1.,1.],size=(n,1)),MIN,axis=1)
    elif signo_por == "ninguno":
        signo = np.ones((n,MIN))
    else:
        raise ValueError(signo_por)
    valido = np.isfinite(x[:,:,:,0])
    j = np.arange(n*MIN)
    c = x[:,:,:,3].reshape(m,-1)
    ant = np.maximum.accumulate(np.where(np.isfinite(c),j,-1),axis=1)
    ant = np.column_stack([np.full(m,-1),ant[:,:-1]])
    previo = np.take_along_axis(c,ant,axis=1).reshape(m,n,MIN)
    nuevo = (ant.reshape(m,n,MIN)//MIN != np.arange(n)[:,None])
    reinicio = np.r_[True,np.diff(ids)!=1]
    previo = np.where(nuevo & reinicio[:,None],x[:,:,:,0],previo)
    rel = np.where(valido[...,None],x-previo[...,None],0.)*signo[...,None]
    h,l = rel[...,1].copy(),rel[...,2].copy()
    rel[...,1],rel[...,2] = np.maximum(h,l),np.minimum(h,l)
    return rel,valido


def reconstruir(rel,valido):
    dx = rel[...,3].reshape(len(rel),-1)
    nivel = (10000+dx.cumsum(axis=1)-dx).reshape(dx.shape[0],-1,MIN)
    out = rel+nivel[...,None]
    out[~valido] = np.nan
    return out


def reglas(s):
    if s=="ES":
        return B.reglas()
    p = json.loads(B.PLANTILLAS.read_text(encoding="utf8"))
    internas = [r for r in p if all(not v or v["tipo"] in ("siempre","mov","compresion","dia","quiebre","falso_quiebre")
                                   for v in (r["cond"],r.get("filtro")))]
    return [r["regla"] for r in B.G.compilar_fuentes(internas,[s])["propuestas"]]


def forma(fechas,px,simbolos):
    out = {}
    for s,x in zip(simbolos,px):
        ctx = contexto(fechas,x)
        rs = reglas(s)
        e = B.G.eventos_de(rs,ctx,("DESC",))
        n = sum(np.isfinite(a) and a>0 for _,_,_,a,_ in B.G._historia_por_bloque(
            ctx["ses"],ctx["h"],ctx["l"],ctx["c"],("DESC",)))
        rango = np.nanmax(x[:,:,1],axis=1)-np.nanmin(x[:,:,2],axis=1)
        rel = x[:,:,1]-x[:,:,2]
        slots = [0,480,930,990,1260,1380]
        ady = np.diff(bloques_contiguos(fechas,["DESC"]*len(fechas)))==0
        out[s] = dict(n_util=int(n),rango=np.percentile(rango,[50,95]).tolist(),
            cola=float(np.nanpercentile(rel,99)),horario=[float(np.nanmean(rel[:,a:b])) for a,b in zip(slots,slots[1:])],
            persistencia=float(np.corrcoef(rango[:-1][ady],rango[1:][ady])[0,1]),
            disparos={r["id"]:100*int(e[r["id"]].sum())/n for r in rs})
    if len(px)==2:
        cuerpos = (px[:,:,:,3]-px[:,:,:,0]).reshape(2,-1)
        out["corr_cuerpos"] = float(np.corrcoef(cuerpos[:,np.isfinite(cuerpos).all(0)])[0,1])
    return out


def informe(root,v2=False):
    datos = fuente(root,2022,2025) if v2 else fuente(root)
    f,x,ia = muestra(datos,2022,2024) if v2 else muestra(datos,2016,2021)
    g,y,ib = muestra(datos,2025,2025) if v2 else muestra(datos,2022,2024)
    rng = np.random.default_rng(73466+int(v2))
    z = reconstruir(*innovaciones(f,x,len(g),rng,20 if v2 else 5))
    previo = []
    for j in range((len(g)+119)//120):
        c = B.mercado([73466,j],j%4)
        previo.append(np.stack([c[k] for k in "ohlc"],axis=1).reshape(-1,MIN,4))
    v = np.concatenate(previo)[:len(g)]
    return dict(sha={s: HUELLAS[s] for s in PANEL},calibracion=ia,contraste=ib,entrenamiento=forma(f,x,PANEL),
                real=forma(g,y,PANEL),nuevo=forma(g,z,PANEL),anterior=forma(g,v[None],["ES"]))


if __name__=="__main__":
    import sys
    datos = informe(sys.argv[1],"--v2" in sys.argv)
    with open(sys.argv[2],"x",encoding="utf8") as archivo:
        json.dump(datos,archivo,allow_nan=False,indent=2)
