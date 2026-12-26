"""¿La ventaja desde 2020 es meseta? Familia entera de ruptura (112 variantes) y de salto rechazado (27) en cuatro índices, una operación por día, costo micro. Lista escrita antes de medir."""
import os,sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,"docs/research/auditoria_canasta_propia_20261225")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
from mec import ejec
MIC=dict(NQ="MNQ",ES="MES",YM="MYM",RTY="M2K"); G={}; N={}; V={}
def primera(f,T): j=(f!=0).argmax(1); return T[j]+360,f[np.arange(len(f)),j].astype(float)
for m in MIC:
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); c=costo_puntos(MIC[m],"base")/u; Cf=pd.DataFrame(M.C).ffill(axis=1).to_numpy(); at=lambda t:Cf[:,t+359]; cx=Q.contexto_ruptura(M); L=cx["lados"]&cx["valida"][:,None]
    def pon(k,e,s,st):
        g=ejec(M.O,M.H,M.L,M.C,u,np.asarray(e,np.int64),s,st,955+360); G[k,m]=pd.Series(g,M.ses); N[k,m]=pd.Series(g-c,M.ses)
    for a,r in ((540,15),(540,30),(555,15),(570,5),(570,15),(570,30),(570,60)):
        h,l=M.rango(a,a+r)
        for v in (5,15):
            T=np.arange(max(570,a+r)+(v if a+r>=570 else 0),841,v); X=at(T); f=np.where(X>h[:,None],1,np.where(X<l[:,None],-1,0))
            for cn in ("todo","contexto"):
                q=f if cn=="todo" else np.where(((f>0)&L[:,:1])|((f<0)&L[:,1:]),f,0); e,s=primera(q,T)
                for st in (.15,.25,.4,.6): pon(("ruptura",a,r,v,cn,st),e,s,st)
    o=M.primera(M.O,570,5); gap=(o-M.previo(M.ultimo(960,900)))/u
    for hs in (600,630,660):
        mv=(at(hs)-o)/u
        for sa in (.1,.2,.35):
            for re in (.05,.1,.2): pon(("hueco",sa,re,hs),np.full(len(u),hs+361),np.nan_to_num(np.sign(mv)*((abs(gap)>sa)&(mv*np.sign(gap)<-re))),9.)
    if m=="NQ":
        vx=Q._de_la_vispera(M,Q._cboe()["vix_close"].dropna()); vol=np.nansum(M.V[:,930:960],1); V=pd.DataFrame(dict(vix=vx,rango_pct=u/M.previo(M.ultimo(955))*100,vol_ap=vol/pd.Series(vol).shift(1).rolling(20,min_periods=10).mean().to_numpy(),costo=c,rango_ap=(M.rango(570,600)[0]-M.rango(570,600)[1])/u,dia=pd.to_datetime(M.ses.astype(str)).dayofweek),index=M.ses)
pd.to_pickle((G,N,V),sys.argv[1]); print(len(N),"series")
