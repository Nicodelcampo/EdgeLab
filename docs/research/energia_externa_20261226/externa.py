"""ENERGIA_AL_REVES sin tocar (umbral .75, volatilidad >.7) en Brent CFD (HistData) y ETF UGA, BNO, USO, UNG (Yahoo). Sólo DESC. Uso: PYTHONPATH=. python externa.py <carpeta x>
Las piezas son las del SDK: se arma un `Mercado` con los datos de afuera. Unidad = rango medio de 20 sesiones (Brent: aperturas de minuto 18:00-16:59; ETF: rango verdadero diario, con el cierre anterior)."""
import json,sys,warnings; warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np,pandas as pd
from edgelab.holdout import a5_bloque
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
X=Path(sys.argv[1]); NC=Q.COLUMNAS_MIN; rng=np.random.default_rng(7)
# Costo ida y vuelta del ETF en % del precio: un spread completo + 0,02 % supuesto de comisión y deslizamiento
CETF=dict(UGA=.24+.02,BNO=.02+.02,USO=.02+.02,UNG=.10+.02)
desc=lambda s:np.array([a5_bloque(int(v))=="DESC" for v in s],bool)
def contig(s): d=pd.to_datetime(pd.Series(s).astype(str)).diff().dt.days.to_numpy(); return np.nan_to_num(d,nan=99)<=5
def merc(sym,s,O,H,L,C): n=len(s); return Q.Mercado(sym,s,np.full(n,"DESC"),contig(s),np.zeros(n,bool),O,H,L,C,None,None)
def brent():
    d=pd.concat([pd.read_parquet(f) for f in sorted((X/"hd").glob("bcousd_*.parquet"))]).drop_duplicates("t").sort_values("t")
    loc=pd.to_datetime(d.t.to_numpy("i8")*60-5*3600,unit="s"); dia=(loc+pd.Timedelta(hours=6)).normalize(); j=((loc-dia)/pd.Timedelta(minutes=1)).to_numpy().astype(int)+360
    s=dia.strftime("%Y%m%d").to_numpy().astype(int); ok={v:a5_bloque(int(v))=="DESC" for v in np.unique(s)}; k=(j>=0)&(j<min(NC,1380))&pd.Series(s).map(ok).to_numpy()
    o=pd.Series(d.o.to_numpy(float)[k]); m=o.rolling(5,center=True,min_periods=1).median(); o=o.where((o/m-1).abs()<.03).to_numpy(); ses,i=np.unique(s[k],return_inverse=True)
    P=np.full((len(ses),NC),np.nan); P[i,j[k]]=o; b=np.isfinite(P).sum(1)>300; ses,P=ses[b],P[b]; C=P.copy(); sg=P[:,1:]; C[:,:-1]=np.where(np.isfinite(sg)&np.isfinite(P[:,:-1]),sg,P[:,:-1]); return merc("BRENT",ses,P,P,P,C)
def etf(sym,verdadero=True):
    r=json.load(open(X/f"{sym}.json"))["chart"]["result"][0]; q=pd.DataFrame(r["indicators"]["quote"][0]); q["s"]=pd.to_datetime(r["timestamp"],unit="s",utc=True).tz_convert("America/New_York").strftime("%Y%m%d").astype(int)
    q=q[desc(q.s)].dropna().drop_duplicates("s"); q=q[(q.volume>0)&(q.high>q.low)]; s=q.s.to_numpy(np.int64); n=len(s); h,l,c=(q[k].to_numpy(float) for k in("high","low","close"))
    if verdadero: p=np.r_[np.nan,c[:-1]]; p[~contig(s)]=np.nan; h,l=np.fmax(h,p),np.fmin(l,p)
    A=[np.full((n,NC),np.nan) for _ in range(4)]; A[0][:,571+360]=q.open; A[1][:,571+360]=h; A[2][:,571+360]=l; A[3][:,954+360]=c; return merc(sym,s,*A)
def tabla(M,costo,fut):
    u=np.asarray(Q.ancho_sesion(M),float); en=M.primera(M.O,571,5); sa=M.primera(M.O,955,5) if fut else M.ultimo(955); a=Q.ayer_al_reves(M,.75); v=Q.volatilidad_propia(M,.7); lim=M.contigua&~M.empalme&~np.r_[False,M.empalme[:-1]]
    r=(sa-en)/u; k=lim&a["valida"]&v["valida"]&np.isfinite(r)
    return pd.DataFrame(dict(r=r,g=a["lado"]*r,c=costo(en)/u,on=a["activa"],alta=v["activa"]),M.ses)[k],en,sa,u
t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>3 else np.nan
F=[]
def fila(n,corte,z):
    if len(z)<5: F.append((n,corte,len(z))); return
    x=(z.g-z.c); F.append((n,corte,len(z),z.g.mean(),t(z.g),x.mean(),t(x),x.sort_values()[:-10].mean() if len(x)>30 else np.nan))
def placebo(T,N=2000):
    """Las mismas señales (con sus rachas y su lado) corridas en el calendario: cuántas veces ganan igual o más."""
    w=np.where(T.on&T.alta,np.sign(T.g/T.r.replace(0,np.nan)).fillna(0),0.); r=T.r.to_numpy(); m=(w!=0).sum(); b=np.array([(np.roll(w,int(h))*r).sum()/m for h in rng.integers(20,len(r)-20,N)]); o=(w*r).sum()/m; return o,b.mean(),(b>=o).mean()
R={}; W={}
for m,mi in(("CL","MCL"),("NG","NG")): M=Q.cargar(m); R[m],en,sa,u=tabla(M,lambda p:costo_puntos(mi,"base"),True); W[m]=pd.Series(sa-en,M.ses); TOD=M.ses if m=="CL" else TOD; del M
M=brent(); print("Brent sesiones",len(M.ses),M.ses[0],M.ses[-1])
# reloj: correlación del tramo 09:31-15:55 del Brent, corrido en minutos, con el de CL; por estación
for est,ms in(("invierno",(12,1,2)),("verano",(4,5,6,7,8,9))):
    q=[]
    for h in(-60,-30,0,30,60): z=pd.concat([pd.Series(M.primera(M.O,600+h,5)-M.primera(M.O,571+h,5),M.ses),W["_a"] if "_a" in W else W.setdefault("_a",(lambda K:pd.Series(K.primera(K.O,600,5)-K.primera(K.O,571,5),K.ses))(Q.cargar("CL")))],axis=1).dropna(); z=z[np.isin(z.index//100%100,ms)]; q.append((h,round(z.corr("spearman").iloc[0,1],2)))
    print("reloj",est,q)
R["BRENT"],en,sa,u=tabla(M,lambda p:costo_puntos("MCL","base"),True); W["BRENT"]=pd.Series(sa-en,M.ses); del M
for s in CETF: R[s],en,sa,u=tabla(etf(s),lambda p,s=s:p*CETF[s]/100,False); W[s]=pd.Series(sa/en-1,etf(s).ses)
if __name__=="__main__":
    ini=int(TOD[0]); print("CL empieza",ini)
    for n,T in R.items():
        z=T[T.on&T.alta]; fila(n,"REGLA",z); fila(n,"vol baja",T[T.on&~T.alta]); fila(n,"antes 2020",z[z.index<20200000]); fila(n,"desde 2020",z[z.index>=20200000]); fila(n,"compras",z[z.g*z.r.map(np.sign)*1>=0][lambda y:np.sign(y.g)==np.sign(y.r)]); fila(n,"ventas",z[np.sign(z.g)!=np.sign(z.r)])
        if n in("BRENT","BNO","UGA","USO","UNG"):
            b="NG" if n=="UNG" else "CL"; k=R[b]; act=k.index[k.on&k.alta]; fila(n,f"con señal {b}",z[z.index.isin(act)]); fila(n,f"{b} valida, sin señal",z[z.index.isin(k.index)&~z.index.isin(act)]); fila(n,f"antes de datos {b}",z[z.index<ini])
        if n=="UGA": y=set(R["CL"].index[R["CL"].on&R["CL"].alta])|set(R["USO"].index[R["USO"].on&R["USO"].alta]); fila(n,"sin señal CL ni USO",z[~z.index.isin(y)])
        o,b,p=placebo(T); print(f"{n:6s} placebo: bruto {o:+.3f}, corridas {b:+.3f}, p {p:.3f} | años netos + {((z.g-z.c).groupby(z.index//10000).sum()>0).sum()}/{len(set(z.index//10000))} | años {z.index.min()//10000}-{z.index.max()//10000}")
    d=pd.DataFrame(F,columns="mercado corte n bruto t_b neto t_n sin10".split()).round(3); print(d.to_string(index=False)); d.to_csv(Path(__file__).with_name("tabla.csv"),index=False)
    g={n:(T.g)[T.on&T.alta] for n,T in R.items()}; print("correlación de resultados en días con las dos señales (y n)")
    for a,b in(("BRENT","CL"),("BNO","CL"),("USO","CL"),("UGA","CL"),("UGA","USO"),("UGA","BNO"),("UNG","NG"),("UGA","UNG")): z=pd.concat([g[a],g[b]],axis=1).dropna(); w=pd.concat([W[a],W[b]],axis=1).dropna(); al=pd.concat([g[a],g[b]],axis=1).fillna(0); print(f"  {a}-{b}: {z.corr().iloc[0,1]:.2f} ({len(z)}) | serie con ceros {al.corr().iloc[0,1]:.2f} | movimiento del día {w.corr('spearman').iloc[0,1]:.2f} ({len(w)})")

    pd.to_pickle(R,sys.argv[2]) if len(sys.argv)>2 else None
