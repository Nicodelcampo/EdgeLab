"""Petróleo y gas hacia la liquidación (ETF apalancados), inventarios de los miércoles y compresión del oro en 60 minutos. Uso: PYTHONPATH=. python energia.py"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
from informe import fila,ver
F=[]
class Tabla:
    def __init__(s,M,u,c): s.M,s.u,s.c,s.A,s.B,s.N=M,u,c,{},{},{}
    def pon(s,k,g,op):
        op=op&np.isfinite(g); v=np.isfinite(s.u); b=np.where(op,g/s.u,0.)[v]; n=op[v].astype(float); i=s.M.ses[v]; s.B[k]=pd.Series(b,i); s.N[k]=pd.Series(n,i); s.A[k]=pd.Series(b-n*s.c/s.u[v],i)
    def fila(s,nom,cond=lambda k:True): a,b,n=(pd.DataFrame({k:v for k,v in q.items() if cond(k)}) for q in (s.A,s.B,s.N)); F.append(fila(nom,a,b,n))
for m in ("CL","NG"):
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); P=lambda t,tol=5:M.primera(M.O,t,tol); c=costo_puntos(m,"base"); r=(P(810)-M.previo(P(870)))/u; X=Tabla(M,u,c)
    for e in (815,840):
        for a,b in ((0,.5),(.5,9),(.75,9),(1,9),(1.5,9)): X.pon(("sigue",e,a),np.sign(r)*(P(868)-P(e)),(np.abs(r)>a)&(np.abs(r)<=b))
    for h in (900,960):
        for a,b in ((0,.5),(.5,9),(.75,9),(1,9),(1.5,9)): X.pon(("vuelve",h,a),-np.sign(r)*(P(h)-P(871)),(np.abs(r)>a)&(np.abs(r)<=b))
    for t,n in (("sigue","ETF sigue a 14:28"),("vuelve","ETF vuelve tras 14:31")): X.fila(f"{m} {n}, día > 0,5",lambda k:k[0]==t and k[2]>0); X.fila("   extremo > 1",lambda k:k[0]==t and k[2]>=1); X.fila("   control: día chico",lambda k:k[0]==t and k[2]==0)
    if m=="CL":
        dw=pd.to_datetime(pd.Series(M.ses.astype(str))).dt.dayofweek.to_numpy(); r3=(P(660)-P(630))/u
        for nom,q in (("CL inventarios miércoles",dw==2),("   control: otros días",dw!=2)):
            X=Tabla(M,u,c)
            for e in (810,839):
                for th in (.05,.1,.2,.3): X.pon((e,th),np.sign(r3)*(P(869)-P(e)),q&(np.abs(r3)>th))
            X.fila(nom)
M=Q.cargar("GC"); u=np.asarray(Q.ancho_sesion(M),float); n=len(u); H,L,C,O=(np.asarray(getattr(M,k),float)[:,:1380].reshape(n,23,60) for k in "HLCO"); ult=pd.DataFrame(np.asarray(M.C,float)[:,:1380].reshape(-1,60)).ffill(axis=1).to_numpy()[:,-1]; h=pd.Series(np.nanmax(H,2).ravel()); l=pd.Series(np.nanmin(L,2).ravel()); cc=pd.Series(ult); vale=cc.notna(); h,l,cc=h[vale],l[vale],cc[vale]
tr=pd.concat([h-l,(h-cc.shift()).abs(),(l-cc.shift()).abs()],axis=1).max(axis=1); XX=Tabla(M,u,costo_puntos("MGC","base")); Of,Hf,Lf,Cf=(np.asarray(getattr(M,k),float) for k in "OHLC"); FIN=1000+360
for n_ in (15,20,30):
    med,sd,atr=cc.rolling(n_).mean(),cc.rolling(n_).std(),tr.rolling(n_).mean(); mom=cc-cc.shift(n_//2); sma=cc.rolling(200).mean()
    for kk in (1.5,2.):
        ap=(2*sd<kk*atr).shift(1,fill_value=False)
        for lado in (1,-1):
            sg=(ap&(lado*(cc-med)>2*sd)&(lado*(cc-sma)>0)&(lado*(mom-mom.shift())>0)); z=np.zeros(n*23,bool); z[sg.index[sg]]=True; z=z.reshape(n,23); A=np.full(n*23,np.nan); A[atr.index]=atr; A=A.reshape(n,23)
            for ks,kt in ((3,6),(2,4)):
                g=np.full(n,np.nan)
                for d in np.flatnonzero(z[:,:21].any(1)):
                    b=int(np.argmax(z[d,:21])); w=np.arange((b+1)*60,FIN); w=w[np.isfinite(Of[d,w])]
                    if len(w)<5: continue
                    p=Of[d,w[0]]; a=A[d,b]; pe=np.flatnonzero(lado*((Lf if lado>0 else Hf)[d,w]-(p-lado*ks*a))<=0); ga=np.flatnonzero(lado*((Hf if lado>0 else Lf)[d,w]-(p+lado*kt*a))>=0); i,j=(pe[0] if len(pe) else 10**6),(ga[0] if len(ga) else 10**6)
                    g[d]=-ks*a if i<=j and i<10**6 else kt*a if j<10**6 else lado*(Cf[d,w[-1]]-p)
                XX.pon((n_,kk,lado,ks),g,np.isfinite(g))
XX.fila("ORO compresión, compra",lambda k:k[2]>0); XX.fila("ORO compresión, venta",lambda k:k[2]<0); ver(F)
