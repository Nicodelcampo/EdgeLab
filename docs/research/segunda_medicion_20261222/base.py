import numpy as np, pandas as pd, sys
from edgelab.sdk import senales as S
from edgelab.holdout import a5_bloque
from edgelab import costos as C
SY=('ES','NQ','YM','RTY'); PER={'<=17':(0,20171231),'18-21':(20180101,20211231),'22-26':(20220101,20260930),'18-26':(20180101,20260930)}
fr=lambda s: C.friccion_rt_puntos(s,'base')
def cargar(s):
    M=S.cargar(s); assert all(a5_bloque(int(f))=='DESC' for f in M.ses); return M
def atr(M):
    h,l=M.rango(570,960); return pd.Series(h-l).rolling(20,min_periods=15).mean().shift(1).to_numpy()
def fila(d,col='neto'):
    r=[]
    for p,(a,b) in PER.items():
        x=d[(d.f>=a)&(d.f<=b)]; g=x.groupby('f')[col].mean()
        if len(g)<8: r+=[f'{p}: n {len(x)}']; continue
        r+=[f"{p}: n{len(x)} dias{len(g)} br {x.bruto.mean():+.1f} net {x.neto.mean():+.1f} t {g.mean()/g.std()*len(g)**.5:+.2f}"]
    return ' | '.join(r)
