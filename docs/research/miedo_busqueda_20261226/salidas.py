"""Ruptura del Nasdaq con contexto (56 variantes, sin elegir): cortar temprano lo que no avanza, sumar a lo que gana y dejar correr. 18 salidas; diferencia por día contra la salida de siempre. Uso: PYTHONPATH=. python salidas.py"""
import sys,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from numba import njit
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
@njit(cache=True)
def corre(O,H,L,C,u,e0,s0,k,fin,tcor,xcor,suma,arr,prot):
    """tcor minuto-columna en que se revisa (0 nunca) y xcor avance mínimo en ATR; suma: agrega otra unidad al ganar `suma` ATR; arr: arrastre desde el máximo; prot: a los `prot` ATR el stop pasa a la entrada. Devuelve ATR y viajes."""
    n=O.shape[0]; g=np.zeros(n); v=np.zeros(n)
    for d in range(n):
        s=s0[d]
        if s==0 or not u[d]>0: continue
        e=-1
        for j in range(e0[d],min(e0[d]+5,fin)):
            if O[d,j]==O[d,j]: e=j; break
        if e<0: continue
        p=O[d,e]; st=p-s*k*u[d]; mx=p; x=np.nan; ul=p; p2=np.nan; rev=False; v[d]=1
        for j in range(e,fin):
            if O[d,j]!=O[d,j]: continue
            if tcor>0 and not rev and j>=max(tcor,e+15):
                rev=True
                if s*(ul-p)<xcor*u[d]: x=O[d,j]; break
            if j>e and s*(O[d,j]-st)<=0: x=O[d,j]; break
            if suma>0 and p2!=p2 and s*(ul-p)>=suma*u[d]: p2=O[d,j]; v[d]=2
            if (L[d,j]<=st if s>0 else H[d,j]>=st): x=st; break
            ul=C[d,j]; mx=max(mx,H[d,j]) if s>0 else min(mx,L[d,j])
            if prot>0 and s*(mx-p)>=prot*u[d] and s*(p-st)>0: st=p
            if arr>0 and s*((mx-s*arr*u[d])-st)>0: st=mx-s*arr*u[d]
        if x!=x: x=ul
        g[d]=s*(x-p)/u[d]+(s*(x-p2)/u[d] if p2==p2 else 0)
    return g,v
def primera(f,T): j=(f!=0).argmax(1); return (T[j]+360).astype(np.int64),f[np.arange(len(f)),j].astype(float)
SAL={"siempre":(0,0.,0.,0.,0.)}
for h in (660,720,780): 
    for x in (0.,.1,.2): SAL[f"revisa {h//60}:00 pide {x}"]=(h+360,x,0.,0.,0.)
for x in (.2,.4,.6): SAL[f"suma a +{x}"]=(0,0.,x,0.,0.)
for x in (.4,.7): SAL[f"arrastre {x}"]=(0,0.,0.,x,0.)
for x in (.2,.4): SAL[f"cubre a +{x}"]=(0,0.,0.,0.,x)
SAL["revisa 12:00 y suma a +.4"]=(1080,0.,.4,0.,0.); t=lambda x:x.mean()/x.std()*len(x)**.5
for m,mi in (("NQ","MNQ"),("ES","MES")):
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); c=costo_puntos(mi,"base")/u; Cf=pd.DataFrame(M.C).ffill(axis=1).to_numpy(); cx=Q.contexto_ruptura(M); L=cx["lados"]&cx["valida"][:,None]; ok=np.isfinite(u); O,H,Lo,C=(np.ascontiguousarray(np.asarray(getattr(M,k),float)) for k in "OHLC"); E=[]
    for a,r in ((540,15),(540,30),(555,15),(570,5),(570,15),(570,30),(570,60)):
        h,l=M.rango(a,a+r)
        for v in (5,15):
            T=np.arange(max(570,a+r)+(v if a+r>=570 else 0),841,v); X=Cf[:,T+359]; f=np.where((X>h[:,None])&L[:,:1],1,np.where((X<l[:,None])&L[:,1:],-1,0)); E.append(primera(f,T))
    R={}
    for n,a in SAL.items():
        z=[]; o=0
        for e,s in E:
            for k in (.15,.25,.4,.6): g,v=corre(O,H,Lo,C,u,e,s,k,955+360,*a); z.append(np.where(ok,g-v*np.nan_to_num(c),0)); o+=(v[ok]>0).sum()
        R[n]=pd.Series(np.mean(z,0)[ok],M.ses[ok]); R[n].attrs["o"]=o/56/ok.sum()
    F=[]; b=R["siempre"]
    for n,x in R.items():
        f=x.attrs["o"]; d=x-b; p=x.index<20200000; w=x[~p]; w2=(x.index>=20200000)&(x.index<20230000); w3=x.index>=20230000; dd=lambda y:(y.cumsum()-y.cumsum().cummax()).min(); F.append((n,x[p].mean()/f,w.mean()/f,t(w),d[~p].mean()/f,t(d[~p]) if n!="siempre" else 0,d[w2].mean()/f,d[w3].mean()/f,d[p].mean()/f,w.mean()/w.std()*252**.5,dd(w)/w.std(),(w.sum()-w.nlargest(10).sum())/len(w)/f))
    print(m); pd.set_option("display.width",220); print(pd.DataFrame(F,columns="salida antes desde20 t dif t_dif dif20_22 dif23_26 dif_antes sharpe caida_desvios sin10".split()).round(3).to_string(index=False))
