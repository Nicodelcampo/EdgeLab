"""Oro tras Shanghái, divisas tras las subastas del Tesoro y tras los fixings, y modelo cúbico en siete mercados (falta el dato de 6J en este equipo). Costo del contrato que se operaría. Uso: PYTHONPATH=. python otros.py"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
from informe import fila,ver
CON=dict(GC="MGC",SI="SIL",ES="MES",NQ="MNQ",CL="MCL"); F=[]
def px(M,mins,tol=5):
    """Apertura en un minuto distinto por sesión."""
    m=np.broadcast_to(np.asarray(mins),len(M.ses)); r=np.full(len(m),np.nan)
    for v in np.unique(m): k=m==v; r[k]=M.primera(M.O,int(v),tol)[k]
    return r
class Tabla:
    def __init__(s): s.A,s.B,s.N={},{},{}
    def pon(s,k,M,u,g,op):
        """g en puntos con signo; op dónde opera; el día sin dato queda en 0."""
        op=op&np.isfinite(g)&np.isfinite(u); v=np.isfinite(u); b=np.where(op,g/u,0.)[v]; n=op[v].astype(float); i=M.ses[v]; c=costo_puntos(CON.get(M.sym,M.sym),"base"); s.B[k]=pd.Series(b,i); s.N[k]=pd.Series(n,i); s.A[k]=pd.Series(b-n*c/u[v],i)
    def fila(s,nom,cond=lambda k:True):
        a,b,n=(pd.DataFrame({k:v for k,v in q.items() if cond(k)}).fillna(0) for q in (s.A,s.B,s.N)); F.append(fila(nom,a,b,n))
MM={m:Q.cargar(m) for m in ("GC","SI","6E","6B")}; UU={m:np.asarray(Q.ancho_sesion(M),float) for m,M in MM.items()}
for m in ("GC","SI"):                                            # la primera media hora de la noche de Shanghái (ayer 09:00 NY) y la apertura de su mañana
    M,u=MM[m],UU[m]; z=Q.minuto_en_zona(M,"21:00","Asia/Shanghai"); r=M.previo((px(M,z+30)-px(M,z))/u); e=Q.minuto_en_zona(M,"09:00","Asia/Shanghai"); p=px(M,e); X=Tabla()
    for th in (0,.05,.1,.2):
        for h in (30,60,90,300): X.pon((th,h),M,u,np.sign(r)*(px(M,e+h)-p),np.abs(r)>th)
    X.fila("SHANGHAI_NOCHE_A_DIA "+m)
Z=Q.cargar("ZN"); E=Q.cargar("ES"); a=pd.read_csv("docs/research/literatura_subasta_tesoro_20261211/SUBASTAS_TESORO_CUPON.csv"); dias=set(pd.to_datetime(a.auction_date).dt.strftime("%Y%m%d").astype(int)); zs=np.isin(Z.ses,list(dias)); d=np.log(px(Z,790)/px(Z,770)); d=pd.Series(d[zs],Z.ses[zs]); z=d/d.shift(1).rolling(60,min_periods=30).std()
def r5(M): C=pd.DataFrame(M.C).ffill(axis=1).to_numpy()[:,570+359:770+360:5]; return pd.DataFrame(np.diff(np.log(C),axis=1),M.ses)
x,y=r5(E),r5(Z); i=x.index.intersection(y.index); cor=x.loc[i].T.corrwith(y.loc[i].T); placebo=np.log(px(Z,790)/px(Z,770)); placebo=pd.Series(placebo[~zs],Z.ses[~zs]); zp=placebo/placebo.shift(1).rolling(60,min_periods=30).std()
for nom,zz in (("SUBASTA_A_DIVISAS",z),("   placebo: días sin subasta",zp)):
    X=Tabla()
    for m in ("6E","6B"):
        M,u=MM[m],UU[m]; q=zz.reindex(M.ses).to_numpy(); k=cor.reindex(M.ses).to_numpy(); g=px(M,995)-px(M,791)
        for th in (0,.75,1.5):
            for reg in ("todo","correlacion>0"): X.pon((m,th,reg),M,u,np.sign(q)*g,(np.abs(q)>th)&((k>0) if reg!="todo" else True))
    X.fila(nom); X.fila(nom+" corr>0",lambda k:k[2]!="todo")
vix=Q._cboe()["vix_close"].dropna(); vp=vix.rolling(250,min_periods=100).rank(pct=True)
for nom,mk,pre,ent,sal in (("FIX_LONDRES vuelve 11:03",("6E","6B"),(120,480),663,960),("FIX_TOKIO vuelve 09:56",("6E","6B"),None,None,120)):
    X=Tabla()
    for m in mk:
        M,u=MM[m],UU[m]; t0=ent if ent else Q.minuto_en_zona(M,"09:56","Asia/Tokyo"); r=(px(M,pre[1])-px(M,pre[0]))/u if pre else (px(M,t0-1)-px(M,-330))/u; g=px(M,sal)-px(M,t0); hv=Q._de_la_vispera(M,vp)>=.8
        for th in (.1,.25,.5): X.pon((m,"cae",th),M,u,g,r<-th)
        X.pon((m,"vix",0),M,u,g,hv); X.pon((m,"vix y cae",0),M,u,g,hv&(r<0))
    X.fila(nom)
del MM["SI"],Z
X=Tabla(); XF=[]
for m in ("ES","NQ","GC","CL","NG","6E","6B"):
    M=MM.get(m) or Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); C=pd.DataFrame(M.C).ffill(axis=1).to_numpy()
    for T in (64,128,256):
        w=np.arange(1,4*T)[::-1]; w=w*np.exp(-2*w/T); w/=np.sqrt((w**2).sum()); gs={}
        for h in (120,180):
            tot={k:np.zeros(len(u)) for k in ("sigue","vuelve")}; n={k:np.zeros(len(u)) for k in tot}
            for t in range(510,841,h):
                j=t+360; j0=max(j-len(w),1); W=w[-(j-j0):]; f=((C[:,j0:j]-C[:,j0-1:j-1])*W).sum(1); f=f/pd.Series(f).shift(1).rolling(60,min_periods=30).std().to_numpy(); g=px(M,min(t+h,955))-px(M,t); ok=np.isfinite(g)&np.isfinite(f)&np.isfinite(u)
                for k,q in (("sigue",(np.abs(f)>=.6)&(np.abs(f)<=1.6)),("vuelve",np.abs(f)>=2.2)): q=q&ok; tot[k][q]+=((1 if k=="sigue" else -1)*np.sign(f)*g)[q]; n[k][q]+=1
            c=costo_puntos(CON.get(m,m),"base"); v=np.isfinite(u); i=M.ses[v]
            for k in tot: key=(m,T,h,k); X.B[key]=pd.Series((tot[k]/u)[v],i); X.N[key]=pd.Series(n[k][v],i); X.A[key]=X.B[key]-X.N[key]*c/u[v]
    for k in ("sigue","vuelve"): X.fila(f"CUBICO {k} {m}",lambda q:q[0]==m and q[3]==k)
    MM.pop(m,None); del M
ver(F)
