"""Metales condicionados a su volatilidad propia: ruptura de rango, rezagado oro-plata, cobre tras el índice, seguir a Asia.
Señal con cierres anteriores a T; se entra en la apertura de T (o de la vela siguiente a la ruptura). Uso: PYTHONPATH=. python medir.py <salida.pkl>"""
import sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,"docs/research/auditoria_canasta_propia_20261225")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
from mec import ejec
MIC=dict(GC="MGC",SI="SIL",HG="MHG"); rng=np.random.default_rng(5); TS=(120,180,300,500,570,600,660,720); R=[]; X={}
def cierre(M,t): return M.ultimo(t,max(t-10,-360))
def rasgos(M):
    u=np.asarray(Q.ancho_sesion(M),float); return u,pd.Series(u/M.previo(M.ultimo(955))).rolling(250,min_periods=100).rank(pct=True).to_numpy()
def mov(m):
    M=Q.cargar(m); u,p=rasgos(M); a=M.primera(M.O,-355,5); b=M.primera(M.O,500,5); d={("noche",t):(cierre(M,t)-a)/u for t in TS}; d.update({("ny",t):(cierre(M,t)-b)/u for t in TS if t>500}); return pd.DataFrame(d,index=M.ses)
for m in ("ES","GC","SI"): X[m]=mov(m)
def ruptura(M,a,b,h,k=0.):
    """primer cierre fuera del rango [a,b) antes de h; entra en la vela siguiente."""
    H,L=M.rango(a,b); w=np.isfinite(M.C[:,a+360:b+360]).mean(1)>.6; C=M.C[:,b+360:h+360]; s=np.where(C>H[:,None],1,np.where(C<L[:,None],-1,0)); j=(s!=0).argmax(1); l=s[np.arange(len(s)),j]*w; return np.where(l!=0,j+b+360+1,0).astype(np.int64),l.astype(float)
for m in ("GC","SI","HG"):
    M=Q.cargar(m); u,p=rasgos(M); n=len(u); fijo=lambda t:np.full(n,t+360,np.int64); al=lambda o,c:X[o][c].reindex(M.ses).to_numpy(); S=[]
    for nom,a,b,h in (("asia",-355,180,480),("londres",180,500,720),("comex",500,530,720),("bolsa",570,600,720)):
        e,l=ruptura(M,a,b,h); S+=[("ruptura_"+nom,(k,f),e,l,k,f) for k in (.35,.75) for f in (810,955)]
    if m in("GC","SI"):
        o="SI" if m=="GC" else "GC"
        for w,ts in (("noche",(180,500,600)),("ny",(570,600,660))):
            for t in ts:
                y,z=X[m][(w,t)].reindex(M.ses).to_numpy(),al(o,(w,t))
                for th in (.2,.35): S+=[("rezagado_"+w,(t,th,f),fijo(t),np.where((np.abs(z)>th)&(np.sign(z)*y<.5*np.abs(z)),np.sign(z),0.),.75,f) for f in (810,955)]
    else:
        for w,ts in (("noche",(180,500,570)),("ny",(600,660))):
            y0=mov("HG")
            for t in ts:
                y,z=y0[(w,t)].to_numpy(),al("ES",(w,t))
                for th in (.2,.35): S+=[("cobre_tras_ES_"+w,(t,th,f),fijo(t),np.where((np.abs(z)>th)&(np.sign(z)*y<.5*np.abs(z)),np.sign(z),0.),.75,f) for f in (810,955)]
    q=cierre(M,120)-M.primera(M.O,-355,5)
    for th in (.1,.25): S+=[("sigue_asia",(t,th,f),fijo(t),np.where(np.abs(q/u)>th,np.sign(q),0.),.75,f) for t in (120,180) for f in (810,955)]
    for fam,var,e,l,k,f in S:
        ok=np.isfinite(u)&np.isfinite(p); l=np.where(ok,l,0.); g=ejec(M.O,M.H,M.L,M.C,u,e,l,k,f+360); c=costo_puntos(MIC[m],"base",np.maximum(e-360,-355).astype(float),np.full(n,float(f)))/u
        pl=np.full((n,8),np.nan)                      # placebo: la hora y el lado de otra fecha del mismo régimen y época
        for r in range(8):
            e2,l2=e.copy(),np.zeros(n)
            for rg in (p<=.35,(p>.35)&(p<=.7),p>.7):
                for ep in (M.ses<20200000,M.ses>=20200000):
                    i=np.flatnonzero(rg&ep&ok); z=rng.permutation(i); e2[i]=e[z]; l2[i]=l[z]
            pl[:,r]=ejec(M.O,M.H,M.L,M.C,u,e2,l2,k,f+360)
        i=np.isfinite(g)|np.isfinite(pl).any(1); R.append(pd.DataFrame(dict(m=m,fam=fam,var=str(var),ses=M.ses[i],p=p[i],b=g[i],c=c[i],lado=l[i],pl=np.nanmean(pl[i],1))))
    print(m,len(S),"variantes",flush=True); del M
pd.concat(R).to_pickle(sys.argv[1])
