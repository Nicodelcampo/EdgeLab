"""Cuatro preguntas que dejó la canasta (jun-2019 a 2026), contestadas además en 2008 a mayo de 2019, que ella no usó. Unidad ATR; costo micro por hora."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
MIC=dict(NQ="MNQ",ES="MES",YM="MYM",RTY="M2K",GC="MGC"); MM={m:Q.cargar(m) for m in MIC}; CORTE=20190601
t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>9 else np.nan
def med(nom,serie):
    a=serie[serie.index<CORTE]; b=serie[serie.index>=CORTE]; print(f"{nom:58s} antes {len(a):4d} {a.mean():+.3f} t{t(a):5.1f} | canasta {len(b):4d} {b.mean():+.3f} t{t(b):5.1f}")
vx=Q._cboe()["vix_close"].dropna()
from functools import lru_cache
_c={}
def memo(M,m,f,*a):
    k=(m,f,a)
    if k not in _c: _c[k]=M.ultimo(*a) if f=='u' else M.primera(M.O,*a)
    return _c[k]
def sen(s,m):
    k=(m,s.__name__)
    if k not in _c: _c[k]=s(MM[m])
    return _c[k]
def tramo(M,m,a,b,u,neto=True):
    return (memo(M,m,'u',b)-memo(M,m,'p',a,5))/u, (costo_puntos(MIC[m],"base",a,b)/u if neto else 0*u)
def dia(sel,nom,a=571,b=955,filtro=None,neto=True):
    L=[]
    for m in ("ES","NQ","YM","RTY"):
        M=MM[m]; u=M.S.atr.to_numpy(float); e=sen(sel,m); act=e["activa"]&e["valida"]&np.isfinite(u)
        if filtro is not None: act&=filtro(M)
        g,c=tramo(M,m,a,b,u); L.append(pd.Series(np.where(act,e["lado"]*g-(c if neto else 0),np.nan),M.ses))
    med(nom,pd.concat(L,axis=1).mean(axis=1).dropna())
def vixalto(q,mayor=True):
    def f(M):
        v=pd.Series(Q._de_la_vispera(M,vx)); p=v.rolling(250,min_periods=100).quantile(q); return ((v>p) if mayor else (v<=p)).to_numpy()
    return f
def nivel(x,mayor=True): return lambda M:(Q._de_la_vispera(M,vx)>x) if mayor else (Q._de_la_vispera(M,vx)<=x)
print("C) oro de Shanghái: ¿cuándo se hace la ganancia?")
M=MM["GC"]; u=np.asarray(Q.ancho_sesion(M),float); e=Q.sigue_asia(M); mi=Q.minuto_en_zona(M,"15:05","Asia/Shanghai"); W=np.array([M.O[i,k:k+5] for i,k in enumerate(mi+360)]); ok=np.isfinite(W); p0=np.where(ok.any(1),W[np.arange(len(W)),ok.argmax(1)],np.nan); act=e["activa"]&e["valida"]&np.isfinite(u)
lo=np.full(len(M.ses),np.nan)
for f in (300,420,500,515,540,570,600,690,810,990):
    g=np.full(len(M.ses),np.nan)
    for i in np.where(act&np.isfinite(p0))[0]:
        s=e["lado"][i]; st=p0[i]-s*.75*u[i]; k0,k1=mi[i]+360,f+360; lo_=M.L[i,k0:k1] if s>0 else -M.H[i,k0:k1]; hit=np.where(lo_<=s*st)[0]
        z=st if len(hit) else M.ultimo(f)[i] if False else None
        if z is None:
            c=M.C[i,k0:k1]; c=c[np.isfinite(c)]; z=c[-1] if len(c) else np.nan
        g[i]=s*(z-p0[i])/u[i]
    med(f"salida {f//60}:{f%60:02d} neto",pd.Series(g-costo_puntos("MGC","base",mi,np.full(len(mi),f))/u,M.ses).dropna())
