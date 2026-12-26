"""Ruptura del Nasdaq con contexto (56 variantes): segunda entrada tras stop, ruptura de la tarde y confirmación de ES y RTY.
Uso: PYTHONPATH=. python medir.py. Sólo DESC. Unidad: ATR de sesión, costo de MNQ."""
import time,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from numba import njit
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
from edgelab.holdout import a5_bloque
t0=time.time(); rng=np.random.default_rng(7); FIN=955+360; NS=40
RG=((540,15),(540,30),(555,15),(570,5),(570,15),(570,30),(570,60)); KS=(.15,.25,.4,.6)
@njit(cache=True)
def corre(O,H,L,C,u,e0,s0,k):
    """Resultado bruto en ATR, si operó, columna de salida por stop (-1 si llegó al cierre)."""
    n=O.shape[0]; g=np.zeros(n); v=np.zeros(n); q=np.full(n,-1)
    for d in range(n):
        s=s0[d]
        if s==0 or not u[d]>0: continue
        e=-1
        for j in range(e0[d],min(e0[d]+5,1315)):
            if O[d,j]==O[d,j]: e=j; break
        if e<0: continue
        p=O[d,e]; st=p-s*k*u[d]; x=np.nan; ul=p; v[d]=1
        for j in range(e,1315):
            if O[d,j]!=O[d,j]: continue
            if j>e and s*(O[d,j]-st)<=0: x=O[d,j]; q[d]=j; break
            if (L[d,j]<=st if s>0 else H[d,j]>=st): x=st; q[d]=j; break
            ul=C[d,j]
        if x!=x: x=ul
        g[d]=s*(x-p)/u[d]
    return g,v,q
def prim(f,T): j=(f!=0).argmax(1); return (T[j]+360).astype(np.int64),f[np.arange(len(f)),j].astype(float)
def lados(X,h,l): return np.where(X>h[:,None],1,np.where(X<l[:,None],-1,0))
def rej(a,r,v): return np.arange(max(570,a+r)+(v if a+r>=570 else 0),841,v)
OTR={}
for m in ("ES","RTY"):
    M=Q.cargar(m); F=pd.DataFrame(M.C).ffill(axis=1).to_numpy(); OTR[m]={(a,r,v):pd.DataFrame(lados(F[:,rej(a,r,v)+359],*M.rango(a,a+r)),M.ses) for a,r in RG for v in (5,15)}; print(m,M.ses[0],M.ses[-1],len(M.ses)); del M,F
M=Q.cargar("NQ"); assert all(a5_bloque(int(x))=="DESC" for x in M.ses)
u=np.asarray(Q.ancho_sesion(M),float); c=np.nan_to_num(costo_puntos("MNQ","base")/u); cx=Q.contexto_ruptura(M); L2=cx["lados"]&cx["valida"][:,None]; ok=np.isfinite(u); n=len(u); ses=M.ses
O,H,Lo,C=(np.ascontiguousarray(np.asarray(getattr(M,k),float)) for k in "OHLC"); F=pd.DataFrame(C).ffill(axis=1).to_numpy(); print("carga",round(time.time()-t0),"dias",ok.sum())

class Ac:
    def __init__(s): s.g=np.zeros(n); s.v=np.zeros(n); s.c=0
    def mas(s,g,v): s.g+=g-v*c; s.v+=v
def tramo(a,m,N): 
    y=a.g[m]/N; o=a.v[m].sum(); 
    return (a.g[m].sum()/o if o else np.nan, y.mean()/y.std()*len(y)**.5 if o else np.nan)
R={}
UA,UB,UC=rng.random((3,NS,n))  # el mismo sorteo en las 56 variantes: si no, el placebo sale demasiado angosto
bar=lambda x,i,U: x[np.argsort(U[i][x])]
def ac(k): return R.setdefault(k,Ac())
def op(k,e,s,st): g,v,q=corre(O,H,Lo,C,u,e,s,st); ac(k).mas(g,v); return g,v,q
MD=lambda f: np.where((f>0)&L2[:,:1],1,np.where((f<0)&L2[:,1:],-1,0))
hT,lT=M.rango(720,810)
for a,r in RG:
    h,l=M.rango(a,a+r)
    for v in (5,15):
        T=rej(a,r,v); f0=lados(F[:,T+359],h,l); f=MD(f0); e,s=prim(f,T)
        # c) confirmación al momento de la señal del NQ
        both=np.ones(f0.shape,bool); hay=np.ones(n,bool)
        for m in OTR: z=OTR[m][a,r,v].reindex(ses); hay&=z.notna().all(1).to_numpy(); both&=(z.fillna(0).to_numpy()==f0)
        jj=(f!=0).argmax(1); cf=both[np.arange(n),jj]&hay; e3,s3=prim(np.where(both&hay[:,None],f,0),T); e0,s0=prim(f0,T); j0=(f0!=0).argmax(1); c0=both[np.arange(n),j0]&hay; sin=(s0!=0)&(f[np.arange(n),j0]==0)
        T2=np.arange(T[0],901,v); fL=lados(F[:,T2+359],h,l); nuevo=np.zeros(fL.shape,bool); nuevo[:,1:]=(fL[:,1:]!=0)&(fL[:,1:]!=fL[:,:-1])
        TT=np.arange(810+v,901,v); ft=lados(F[:,TT+359],hT,lT); ftc=MD(ft)
        for k in KS:
            g,w,q=op("base",e,s,k)
            for nom,mk in (("c NQ con ES y RTY",cf),("c NQ sin acuerdo",hay&~cf)): op(nom,e,np.where(mk,s,0),k)
            op("c espera el acuerdo",e3,s3,k)
            for nom,mk in (("c sin contexto, todas",sin),("c sin contexto, con acuerdo",sin&c0),("c sin contexto, sin acuerdo",sin&hay&~c0)): op(nom,e0,np.where(mk,s0,0),k)
            # a) segunda entrada: cruce nuevo posterior al stop
            pos=(T2[None]+360>q[:,None])&(q[:,None]>=0)&nuevo
            for nom,lim,mask in (("a mismo lado hasta 14:00",841,fL==s[:,None]),("a mismo lado hasta 15:00",901,fL==s[:,None]),("a lado contrario hasta 14:00",841,fL==-s[:,None])):
                e2,s2=prim(np.where(pos&mask&(T2<lim),fL,0),T2); op(nom,e2,s2,k)
                dl=(e2-q)[s2!=0]; st=np.flatnonzero(q>=0); sg=1 if "mismo" in nom else -1
                if not len(dl): continue
                for i in range(NS):
                    # placebo: misma cantidad por época, demoras barajadas sobre todos los días con stop, sin mirar el nivel
                    es=np.zeros(n); ee=np.zeros(n,np.int64)
                    for ep in (ses[st]<20200000,ses[st]>=20200000):
                        dd=st[ep]; so=bar(np.flatnonzero((s2!=0)&((ses<20200000)==(ses[dd[0]]<20200000))),i,UB) if len(dd) else []
                        if len(so)==0: continue
                        dd=bar(dd,i,UA); x=np.resize((e2-q)[so],len(dd)); val=q[dd]+x<lim+360; dd,x=dd[val][:len(so)],x[val][:len(so)]; ee[dd]=q[dd]+x; es[dd]=sg*s[dd]
                    op(f"P{i}|"+nom,ee,es,k)
            # b) tarde
            for nom,ff,lib in (("b tarde, contexto, mañana sin operar",ftc,True),("b tarde, contexto, todos los días",ftc,False),("b tarde sin contexto, todos",ft,False)):
                fx=np.where((s[:,None]!=0)&(e[:,None]<=TT[None]+360),0,ff) if lib else ff
                if not lib and (a,r)!=RG[0]: continue
                e2,s2=prim(fx,TT); op(nom,e2,s2,k)
                el=ok&(L2.any(1)|("sin contexto" in nom))&((s==0)|(e>815+360)|(not lib))
                for i in range(NS):
                    es=np.zeros(n); ee=np.zeros(n,np.int64)
                    for ep in (ses<20200000,ses>=20200000):
                        so=np.flatnonzero((s2!=0)&ep&ok); dd=bar(np.flatnonzero(el&ep),i,UA)[:len(so)]; ee[dd]=e2[bar(so,i,UB)[:len(dd)]]
                        lad=np.where(L2[dd,0]&L2[dd,1],np.where(UC[i][dd]<.5,-1,1),np.where(L2[dd,0],1,-1)) if "sin contexto" not in nom else s2[bar(so,i,UC)][:len(dd)]
                        es[dd]=lad
                    op(f"P{i}|"+nom,ee,es,k)
    print(a,r,round(time.time()-t0),flush=True)
pre=ok&(ses<20200000); w=ok&(ses>=20200000); B=R["base"]; F=[]
sh=lambda x:x.mean()/x.std()*252**.5
IB=rng.integers(0,w.sum(),(2000,w.sum())); shb=lambda x:x[IB].mean(1)/x[IB].std(1)*252**.5; BB=shb(B.g[w])
for k,x in R.items():
    if k[0]=="P" : continue
    N=8 if k.startswith("b tarde, contexto, todos") or k.startswith("b tarde sin") else 56
    P=[R[f"P{i}|{k}"] for i in range(NS)] if f"P0|{k}" in R else []; pw=[p.g[w].sum()/p.v[w].sum() for p in P]; pp=[p.g[pre].sum()/p.v[pre].sum() for p in P]; real=x.g[w].sum()/x.v[w].sum()
    y=x.g/N; ys=np.sort(y[w])[::-1]; j=B.g/56+y; w1=w&(ses<20230000); w2=w&(ses>=20230000)
    F.append((k,x.v[w].sum()/N/w.sum()*21,tramo(x,pre,N)[0],real+(x.v*c)[w].sum()/x.v[w].sum(),real,tramo(x,w,N)[1],tramo(x,w1,N)[0],tramo(x,w2,N)[0],ys[10:].sum()*N/x.v[w].sum(),np.mean(pp) if P else np.nan,np.mean(pw) if P else np.nan,np.mean(np.array(pw)>=real) if P else np.nan,sh(y[w]),sh(j[w]) if k[0] in "ab" and k!="base" or "sin contexto," in k else np.nan,sh(j[pre]) if k!="base" else sh(B.g[pre]),(shb(j[w])>BB).mean()))
pd.set_option("display.width",260); print(pd.DataFrame(F,columns="regla ops_mes neto_antes bruto20 neto20 t20 n20_22 n23_26 sin10 plac_antes plac20 p_plac sharpe20 sh_conj20 sh_conj_antes prob_mejora".split()).round(3).to_string(index=False))
for x,y,z in (("c NQ con ES y RTY","c NQ sin acuerdo","acuerdo con contexto"),("c sin contexto, con acuerdo","c sin contexto, sin acuerdo","acuerdo sin contexto")):
    for nm,m in (("antes",pre),("desde20",w)):
        X,Y=R[x],R[y]; mx,my=X.g[m].sum()/X.v[m].sum(),Y.g[m].sum()/Y.v[m].sum(); inf=(X.g[m]-mx*X.v[m])/X.v[m].sum()-(Y.g[m]-my*Y.v[m])/Y.v[m].sum(); print(z,nm,"dif",round(mx-my,3),"t",round((mx-my)/np.sqrt((inf**2).sum()),2),"dias",int((X.v[m]>0).sum()),int((Y.v[m]>0).sum()))
print("dias DESC antes",pre.sum(),"desde 2020",w.sum(),"seg",round(time.time()-t0))
