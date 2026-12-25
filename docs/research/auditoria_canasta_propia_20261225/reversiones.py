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
print("B) ¿el rebote ocurre a la tarde? (por tramo; bruto y neto)")
for n,s in (("DEVUELVE",Q.devuelve),("REVERSION",Q.reversion_de_dia)):
    for a,b in ((810,955),): dia(s,f"{n} {a//60}:{a%60:02d}-{b//60}:{b%60:02d} bruto",a,b,neto=False)
    for a in (690,): dia(s,f"{n} entrar {a//60}:{a%60:02d}, neto",a,955)
base=lambda M:dict(activa=np.ones(len(M.ses),bool),valida=np.ones(len(M.ses),bool),lado=np.ones(len(M.ses)))
dia(base,"comprar siempre 11:30-15:55, neto",690,955)

print("F) ruptura simple de NQ (30 min, cierre 15:55, stop 0,4) por operación, según lo que diga DEVUELVE en ES")
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from mec import ejec,primera,cierres
M=MM["NQ"]; u=np.asarray(Q.ancho_sesion(M),float); h,l=M.rango(570,600); T,C=cierres(M,615,840,15); f=np.where(C>h[:,None],1,np.where(C<l[:,None],-1,0)); cx=Q.contexto_ruptura(M); e_,s_=primera(f,T); L=cx["lados"]&cx["valida"][:,None]; s_=np.where(np.where(s_>0,L[:,0],L[:,1]),s_,0); g=ejec(M.O,M.H,M.L,M.C,u,e_.astype(np.int64),s_,.4,955+360)-costo_puntos("MNQ","base")/u
d=Q.devuelve(MM["ES"]); d=pd.Series(np.where(d["activa"]&d["valida"],d["lado"],0),MM["ES"].ses).reindex(M.ses).fillna(0).to_numpy()
for nm,k in (("mismo lado",s_*d>0),("contrario",s_*d<0),("nada",d==0)): med("ruptura con DEVUELVE: "+nm,pd.Series(np.where(k&(s_!=0),g,np.nan),M.ses).dropna())
