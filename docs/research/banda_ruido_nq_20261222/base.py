import sys,numpy as np,pandas as pd
sys.path.insert(0,'E:/EdgeLab-turnos/flujo_20261222/factores_fs'); import lib as L
from edgelab.holdout import a5_bloque
from edgelab.costos import friccion_rt_puntos
OUT='E:/EdgeLab-turnos/flujo_20261222/ideas_cola/'
CORTE=pd.Timestamp('2026-09-30 22:00')
class B:  pass
class MS: pass
def cargar(sym,desde='2016-06-01'):
    m=pd.read_parquet(f'{L.D}/m1nt8/{sym}_M1_nonadj_utc.parquet',columns=['open','high','low','close'],filters=[('datetime','>=',pd.Timestamp(desde)),('datetime','<',CORTE)])
    ms=MS(); ms.sym=sym; b=B(); b.ts_ns=m.index.as_unit('ns').asi8
    for c in ['open','high','low','close']: setattr(b,c,m[c].to_numpy(float))
    ms.bip1=b; return ms
CAL=L.CAL
MESES=len(CAL)/21
def desc(f): return np.array([a5_bloque(int(x))=='DESC' for x in f],bool)
def ny(ns): return pd.to_datetime(np.asarray(ns,'int64'),utc=True).tz_convert('America/New_York')
def guardar(d,ident):
    d[['fecha','mercado','lado','bruto','costo','R','unidad']].to_csv(OUT+f'ops/{ident}.csv.gz',index=False)
def resumen(d,desde=2018):
    """d: fecha, R, Rb"""
    if not len(d): return dict(n=0)
    a=d.fecha<20220101
    nm1=(CAL<20220101).sum()/21; nm2=(CAL>=20220101).sum()/21
    s=d.groupby('fecha').R.sum()
    return dict(n=len(d),ops_mes=len(d)/MESES,bruto=d.Rb.mean(),neto=d.R.mean(),neto_mes=d.R.sum()/MESES,t=s.mean()/s.std()*len(s)**.5,
                neto_18_21=d.R[a].mean(),neto_22_26=d.R[~a].mean(),mes_18_21=d.R[a].sum()/nm1,mes_22_26=d.R[~a].sum()/nm2)
def peor_racha(x):
    c=np.r_[0,np.cumsum(x)]; return float((np.maximum.accumulate(c)-c).max())
