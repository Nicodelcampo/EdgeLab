"""Lado contrario (mirado después): en volatilidad alta, operar el metal en contra del movimiento del otro. ¿Importa que esté rezagado? ¿Vale para el cobre? Uso: PYTHONPATH=. python remate.py"""
import sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,"docs/research/auditoria_canasta_propia_20261225")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
from mec import ejec
TS=(180,300,500,540,570,600,630,660,690,720); X={}; F=[]; t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>19 else np.nan
def mov(M,u): return pd.DataFrame({(w,k):(M.ultimo(k,k-10)-M.primera(M.O,a,5))/u for w,a in (("noche",-355),("ny",500)) for k in TS if k>a+30},index=M.ses)
G={}
for m in ("SI","GC","HG"):
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); X[m]=mov(M,u); G[m]=pd.Series(u/M.previo(M.ultimo(955)),M.ses).rolling(250,min_periods=100).rank(pct=True); del M
for m,o in (("GC","SI"),("SI","GC"),("HG","SI"),("HG","GC")):
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); p=G[m].to_numpy(); n=len(u)
    for w,k in X[m].columns:
        y=X[m][(w,k)].to_numpy(); z=X[o][(w,k)].reindex(M.ses).to_numpy(); c=costo_puntos(dict(GC="MGC",SI="SIL",HG="MHG")[m],"base",np.array([float(k)]),np.array([955.]))[0]/u
        for th in (.15,.25,.35):
            q=np.isfinite(u)&np.isfinite(y)&np.isfinite(z)&(np.abs(z)>th); s=np.sign(z)
            for nom,k2 in (("rezagado",s*y<.5*np.abs(z)),("acompana",s*y>=.5*np.abs(z))):
                g=ejec(M.O,M.H,M.L,M.C,u,np.full(n,k+360,np.int64),np.where(q&k2&np.isfinite(p),-s,0.),.75,1315); i=np.isfinite(g)
                F.append(pd.DataFrame(dict(par=m+" contra "+o,w=w,caso=nom,k=k,th=th,ses=M.ses[i],p=p[i],b=g[i],n=(g-c)[i])))
    del M
R=pd.concat(F); R.to_pickle(sys.argv[1]); y=R.ses//10000
def fila(d):
    v=d.groupby(["w","k","th"]).n.mean(); a=d.ses//10000; x=d.groupby("ses").n.sum()/len(v); return pd.Series(dict(var=len(v),ops=len(d)/len(v),dias=d.ses.nunique(),bruto=d.b.mean(),neto=d.n.mean(),t=t(x),antes20=d.n[a<2020].mean(),desde20=d.n[a>=2020].mean(),pares=d.n[a%2==0].mean(),impares=d.n[a%2==1].mean(),ganan=(v>0).mean(),sin10=(x.sum()-x.nlargest(10).sum())*len(v)/len(d)))
pd.set_option("display.width",250)
for q in (.6,.7,.8): print("volatilidad >",q); print(R[R.p>q].groupby(["par","caso"]).apply(fila).round(3).to_string())
print("volatilidad <= .7"); print(R[R.p<=.7].groupby(["par","caso"]).apply(fila).round(3).to_string())
g=R[(R.p>.7)&(R.par=="GC contra SI")&(R.caso=="rezagado")]; print(g.groupby("k").apply(lambda d:pd.Series(dict(ops=len(d)/6,neto=d.n.mean()))).round(3).T.to_string()); print(g.assign(l=0).groupby(g.ses//10000).n.mean().round(2).to_dict())
