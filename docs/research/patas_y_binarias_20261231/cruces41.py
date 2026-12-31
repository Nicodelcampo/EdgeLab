"""Extensión a otros pares. Sólo DESC. K68: excluye, spot sin empalmes."""
import sys
from pathlib import Path
from tokio41 import D,ds,np,pd,jp,a5_bloque,vigente
M1="AUDJPY AUDUSD EURCHF EURGBP EURJPY GBPJPY NZDUSD USDCAD USDCHF USDMXN".split()


def calendario():
    dias=pd.date_range('2016-01-01','2026-09-30',freq='B')
    pagos=set().union(*(jp.dias_de_pago(2016,2026,d) for d in [5,10,15,20,25]))
    return {d:int(d.strftime('%Y%m%d')) in pagos for d in dias if jp.habil(d.date()) and
            all(a5_bloque(x.strftime('%Y%m%d'))=='DESC' for x in [d,d-pd.Timedelta(days=1)])}


def barras(f,cal):
    instantes=[d.value+m*60*10**9 for d in cal for m in [55,56,60,61,70,71]]
    return ds.dataset(f,format='parquet').to_table(columns=['time_utc_ns','bid_open','ask_open','bid_vol','ask_vol'],
        filter=ds.field('time_utc_ns').isin(instantes))


def minutos(f,cal):
    a=barras(f,cal).to_pandas(ignore_metadata=True).set_index("time_utc_ns")
    assert a.index.is_unique
    ok=(a.bid_open>0)&(a.ask_open>=a.bid_open)
    p=np.rint((a.bid_open+a.ask_open)*5e6).where(ok)
    par=f.name[:6]
    lado=1 if par.endswith("USD") else -1
    for d,pago in cal.items():
        for lat in [0,60]:
            t=d.value+(3300+lat)*10**9
            for h in [300,900]:
                u=p.get(t,np.nan)
                v=p.get(t+h*10**9,np.nan)
                yield par,"Tokio","pago" if pago else "control",int(d.strftime('%Y%m%d')),lat,h,lado*(v-u)/1e7


def resumen(filas,nombre):
    x=pd.DataFrame(filas,columns=['par','evento','grupo','sesion','demora','plazo','cambio'])
    x.to_csv(D/(nombre+'.csv.gz'),index=False,compression=dict(method='gzip',mtime=0))
    res=[]
    claves=['par','evento','grupo','demora','plazo']
    for k,y in x.groupby(claves):
        p=y.cambio.dropna()
        v=pd.Series(np.where(p>0,.9,np.where(p<0,-1.,0.)),index=p.index)
        ano=y.loc[v.index,'sesion']//10000
        anuales=v.groupby(ano).mean()
        res.append(dict(zip(claves,k),n=len(p),faltan=len(y)-len(p),acierto=(p>0).mean(),empate=(p==0).mean(),
            ev90=v.mean(),ev70=v.mean()-.2*(p>0).mean(),hasta22=v[ano<=2022].mean(),desde23=v[ano>=2023].mean(),
            positivos=(anuales>0).sum(),anios=len(anuales)))
    pd.DataFrame(res).to_csv(D/(nombre+'.csv'),index=False,float_format='%.6f')


def eventos(cal,desde,hasta):
    for d,pago in cal.items():
        if not desde<=d.year<=hasta:
            continue
        dia=int(d.strftime('%Y%m%d'))
        yield d.value+3300*10**9,'Tokio','pago' if pago else 'control',dia
        t=(d+pd.Timedelta(hours=16,minutes=2,seconds=30)).tz_localize('Europe/London')
        fin=(d+pd.offsets.BDay(1)).month!=d.month
        yield t.value,'Londres','fin' if fin else 'resto',dia


def ventanas(f,lista):
    import pyarrow.parquet as pq
    # Seleccionar los intervalos por reloj antes de materializar precios.
    p=pq.ParquetFile(f)
    reloj=np.array(sorted(t for t,*_ in lista))
    tramos=[]
    for i in range(p.num_row_groups):
        ts=p.read_row_group(i,columns=['time_utc_ns']).column(0).to_numpy()
        j=np.searchsorted(reloj,ts+305*10**9,side='right')-1
        ids=np.flatnonzero((j>=0)&(ts<=reloj[j]+305*10**9))
        if len(ids):
            tramos.append(p.read_row_group(i,columns=['time_utc_ns','bid','ask']).take(ids).to_pandas(ignore_metadata=True))
    a=pd.concat(tramos,ignore_index=True)
    assert a.time_utc_ns.is_monotonic_increasing and (a.bid>0).all() and (a.ask>0).all()
    return a.time_utc_ns.to_numpy(),np.rint(a.bid.to_numpy()*1e6).astype('int64'),np.rint(a.ask.to_numpy()*1e6).astype('int64')


def ticks(f,lista,par):
    ts,b,a=ventanas(f,lista)
    def mid(t):
        i=vigente(ts,b,a,t)
        return (a[i]+b[i])/2e6 if i is not None else np.nan
    for t,evento,grupo,dia in lista:
        lado=1 if evento=="Tokio" else np.sign(mid(t-300*10**9)-mid(t))
        if lado==0:
            continue
        for lat in [1,2,5]:
            ini=t+lat*10**9
            for plazo in [5,60,300]:
                yield par,evento,grupo,dia,lat,plazo,lado*(mid(ini+plazo*10**9)-mid(ini))


def anteriores(carpeta,cal,par):
    from collections import defaultdict
    grupos=defaultdict(list)
    for r in eventos(cal,2018,2022):
        grupos[r[-1]//100].append(r)
    for mes,lista in sorted(grupos.items()):
        yield from ticks(carpeta/f"ticks_{mes}.parquet",lista,par)


def todos(cal,recientes,eur,gbp):
    for par,ruta in [("EURUSD",eur),("GBPUSD",gbp)]:
        yield from anteriores(ruta,cal,par)
        yield from ticks(recientes/(par+"_ticks.parquet"),list(eventos(cal,2023,2026)),par)


if __name__=="__main__":
    cal=calendario()
    velas,recientes,eur,gbp=map(Path,sys.argv[1:])
    resumen((r for par in M1 for r in minutos(velas/(par+"_m1_jforex.parquet"),cal)),"MINUTOS41")
    resumen(todos(cal,recientes,eur,gbp),"EUROPA41")
