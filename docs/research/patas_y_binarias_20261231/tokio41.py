"""Sólo DESC. USDJPY spot como proxy. K68: excluye, sin empalmes de futuros."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.dataset as ds

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2]))
from edgelab.sdk import calendario_japon as jp
from edgelab.holdout import a5_bloque


def precios(f, fechas):
    campo = ds.field("time_utc_ns")
    filtros = [(campo >= d.value + 2980*10**9) & (campo < d.value + 4510*10**9) for d in fechas]
    if not filtros:
        return None
    filtro = filtros.pop()
    for mascara in filtros:
        filtro = filtro | mascara
    a = ds.dataset(f,format="parquet").to_table(columns=["time_utc_ns","bid","ask"],filter=filtro).to_pandas(ignore_metadata=True)
    assert a.time_utc_ns.is_monotonic_increasing and (a.bid>0).all() and (a.ask>0).all()
    print(f.name,fechas[0].year,len(a),"cruzados",int((a.ask<a.bid).sum()),flush=True)
    return a.time_utc_ns.to_numpy(),np.rint(a.bid.to_numpy()*10**6).astype('int64'),np.rint(a.ask.to_numpy()*10**6).astype('int64')


def indice(ts,t):
    i = ts.searchsorted(t,side="right")-1
    return i if i>=0 and t-ts[i]<=5*10**9 else None


def vigente(ts,b,a,t):
    # Un mercado cruzado invalida la observación. Nunca retroceder a una cotización más favorable.
    i=indice(ts,t)
    return i if i is not None and a[i]>=b[i] else None


def medir(carpeta,year):
    pagos = {}
    for dia in [5,10,15,20,25]:
        pagos.update(jp.dias_de_pago(year,year,dia))
    fechas = [d for d in pd.date_range(str(year)+'-01-01',min(str(year)+"-12-31","2026-09-30")) if jp.habil(d.date())
              and all(a5_bloque(x.strftime('%Y%m%d'))=='DESC' for x in [d,d-pd.Timedelta(days=1)])]
    if not fechas:
        return
    ruta=carpeta/(f"USDJPY_ticks_{year}.parquet" if year<2023 else "USDJPY_ticks.parquet")
    ts,b,a = precios(ruta,fechas)
    for d in fechas:
        ses = int(d.strftime('%Y%m%d'))
        clase = pagos.get(ses,'control')
        if clase=='dia' and d.day%5:
            clase='anticipo'
        for m,lado in [(50,1),(55,-1),(60,-1)]:
            for lat in [1,2,5]:
                t = d.value+(m*60+lat)*10**9
                i = vigente(ts,b,a,t)
                for h in [5,10,15,30,60,180,300,600,900]:
                    fin=t+h*10**9
                    j = vigente(ts,b,a,fin)
                    mid = cruce = np.nan
                    if i is not None and j is not None:
                        mid = lado*((a[j]+b[j])-(a[i]+b[i]))/2e6
                        cruce = ((b[j]-a[i]) if lado==1 else (b[i]-a[j]))/1e6
                    temprano=tarde=np.nan
                    if i is not None:
                        def diferencia(ms):
                            k=vigente(ts,b,a,fin+ms*10**6)
                            return np.nan if k is None else lado*((a[k]+b[k])-(a[i]+b[i]))/2e6
                        temprano,tarde=diferencia(-500),diferencia(500)
                    yield ses,clase,m,lat,h,mid,cruce,temprano,tarde


def resumen(g):
    x = g.dropna(subset=["mid"])
    n = len(x)
    if not n:
        return dict(n=0,faltan=len(g))
    ac = (x.mid>0).mean()
    per = (x.mid<0).mean()
    v = np.where(x.mid>0,.9,np.where(x.mid<0,-1.,0.))
    return dict(n=n,faltan=len(g)-n,acierto=ac,empate=(x.mid==0).mean(),minimo=per/ac if ac else np.nan,
                ev90=v.mean(),ev80=.8*ac-per,ev70=.7*ac-per,empate_pierde=1.9*ac-1,
                margen=1.9*(x.mid>.001).mean()-1,cruce=1.9*(x.cruce>0).mean()-1,
                peor_faltantes=(v.sum()-(len(g)-n))/len(g),
                desfase=1.9*((g.mid>0)&(g.temprano>0)&(g.tarde>0)).mean()-1)


def main(carpeta):
    x=pd.DataFrame((r for y in range(2016,2027) for r in medir(carpeta,y)),
                   columns=['sesion','clase','minuto','demora','plazo','mid','cruce','temprano','tarde'])
    x.to_csv(D/'TICKS41.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    z=pd.concat([x,x[x.clase!='control'].assign(clase='pagos')])
    campos=['clase','minuto','demora','plazo']
    partes={"todos":z,"2016-17":z[z.sesion<20180101],"2018-22":z[z.sesion.between(20180101,20221231)],"2023+":z[z.sesion>=20230101]}
    out=pd.DataFrame([dict(epoca=epoca,**dict(zip(campos,k)),**resumen(g))
                      for epoca,u in partes.items() for k,g in u.groupby(campos)])
    out.to_csv(D/'BINARIAS41.csv',index=False,float_format='%.6f')
    print(out.query("epoca=='todos' and clase=='pagos' and minuto==55 and demora==1").round(3).to_string(index=False))


if __name__=='__main__':
    main(Path(sys.argv[1]))
