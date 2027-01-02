"""Cuatro preguntas que dejó la canasta (jun-2019 a 2026), contestadas además en 2008 a mayo de 2019, que ella no usó. Unidad ATR; costo micro por hora."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
MIC=dict(NQ="MNQ",ES="MES",YM="MYM",RTY="M2K",GC="MGC"); MM={}; CORTE=20190601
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

import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from mec import ejec
print("E) seguir un movimiento grande de Asia (19:00-03:00) o Europa (03:00-08:15) en otros mercados; stop 0,75; neto en rangos")
R=[]
def cos(c,a,b,n):
    try: return costo_puntos(c,"base",np.full(n,a),np.full(n,b))
    except ValueError: return costo_puntos(c,"base")
for m in "ES NQ YM RTY CL NG ZN ZB 6E 6B GC SI HG".split():
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); c={"ES":"MES","NQ":"MNQ","YM":"MYM","RTY":"M2K","CL":"MCL","GC":"MGC","SI":"SIL","HG":"MHG"}.get(m,m)
    a19,a3=M.primera(M.O,-300,5),M.primera(M.O,180,5); L={}
    for hub,x,ent in (("Asia",(a3-a19)/u,186),("Europa",(M.ultimo(495)-a3)/u,501)):
        for th in (.2,.3,.45):
            for fin in (570,930):
                s=np.nan_to_num(np.sign(x)*(np.abs(x)>th)); g=ejec(M.O,M.H,M.L,M.C,u,np.full(len(s),ent+360),s,.75,fin+360); br=pd.Series(g,M.ses).dropna(); co=pd.Series(cos(c,ent,fin,len(s))/u,M.ses).reindex(br.index); n=br-co; A=n.index<CORTE; R.append((m,hub,th,fin,A.sum(),n[A].mean(),t(n[A]),(~A).sum(),br[~A].mean(),n[~A].mean(),t(n[~A])))
X=pd.DataFrame(R,columns="m hub th fin ops_a neto_a t_a ops_b bruto_b neto_b t_b".split()); X["min"]=X[["t_a","t_b"]].min(axis=1); pd.set_option("display.width",200); print("casillas",len(X),"positivas en las dos épocas",((X.neto_a>0)&(X.neto_b>0)).sum()); print(X.sort_values("min",ascending=False).head(14).round(3).to_string(index=False)); print(X.groupby(["m","hub"])[["neto_a","t_a","neto_b","t_b"]].mean().round(3).to_string())
