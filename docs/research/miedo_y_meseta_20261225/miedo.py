"""Interruptor de miedo: todas las reglas auditadas de índices, con el VIX del último cierre conocido a la entrada. Corte 22 fijo; los vecinos sólo dibujan la meseta."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
MIC=dict(NQ="MNQ",ES="MES",YM="MYM",RTY="M2K"); vx=Q._cboe()["vix_close"].dropna(); MM={m:Q.cargar(m) for m in MIC}; A={m:pd.Series(M.S.atr.to_numpy(float),M.ses) for m,M in MM.items()}; CORTE=20190601; r=np.random.default_rng(7)
t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>9 else np.nan; F=[]; C=[]
def vix(ent):
    e=pd.to_datetime(ent); d=e.dt.normalize(); k=np.where(e.dt.hour>=17,"right","left"); a=vx.index.searchsorted(d,"right"); b=vx.index.searchsorted(d,"left"); return vx.to_numpy()[np.where(k=="right",a,b)-1]
RG="PANICO DEVUELVE REVERSION_DE_DIA NOCHE_ARRIBA IBS_CON_MIEDO IBS_SESION IBS_US2 IBS_US2_1555 C2VZ SKEW25 PCR30 PRIMA_QQQ PRE_FOMC TESTIMONIO ORB_NQ RUPTURA_PREVIA".split()
for k in RG:
    d=pd.read_csv(f"docs/estrategias/{k}.csv.gz"); d["vix"]=vix(d.entra_ny); s=np.where(d.lado=="COMPRA",1,-1); at=np.array([A[m].get(f,np.nan) for m,f in zip(d.mercado,d.sesion)]); c=np.array([costo_puntos(MIC[m],"base") for m in d.mercado]); d["g"]=s*(d.precio_salida-d.precio_entrada)/at; d["n"]=d.g-c/at; d["b"]=np.nan
    # control: la misma compra/venta, a las mismas horas, en cualquier otro día del mismo lado del 22 (sólo reglas de una sesión)
    e=pd.to_datetime(d.entra_ny); x=pd.to_datetime(d.sale_ny); ses=pd.to_datetime(d.sesion.astype(str)); mi=lambda q:((q-ses)/pd.Timedelta("1min")).astype(int); d["a0"],d["b0"]=mi(e),mi(x); una=(d.b0<=1019).all() and d.a0.nunique()<=2
    if una:
        a0,b0=int(d.a0.mode()[0]),int(d.b0.mode()[0])
        for m in d.mercado.unique():
            M=MM[m]; z=pd.Series((M.primera(M.O,b0,5)-M.primera(M.O,a0,5))/A[m].to_numpy(),M.ses).dropna(); vz=vix(pd.Series(pd.to_datetime(z.index.astype(str))+pd.Timedelta(minutes=a0))); 
            for hi in (0,1): q=(d.mercado==m)&((d.vix>22)==bool(hi)); d.loc[q,"b"]=np.where(s[q]>0,1,-1)*z[(vz>22)==bool(hi)].mean()
    d=d.dropna(subset=["n"]); D=d.groupby("sesion").agg(n=("n","mean"),g=("g","mean"),b=("b","mean"),vix=("vix","first")); hi=D.vix>22; pre=D.index<CORTE; f=lambda q:(int(q.sum()),D.n[q].mean(),t(D.n[q])); dif=D.n[hi].mean()-D.n[~hi].mean(); ee=(D.n[hi].var()/hi.sum()+D.n[~hi].var()/(~hi).sum())**.5
    F.append((k,*f(hi),*f(~hi),dif/ee,*f(hi&pre)[1:],*f(~hi&pre)[1:],*f(hi&~pre)[1:],*f(~hi&~pre)[1:],(D.g-D.b)[hi].mean(),t((D.g-D.b)[hi].dropna())))
    C.append([k]+[round(D.n[D.vix>x].mean(),3) for x in (14,16,18,20,22,24,26,30)]+[round(D.n[(D.vix>a)&(D.vix<=b)].mean(),3) for a,b in ((0,14),(14,18),(18,22),(22,28),(28,99))])
pd.set_option("display.width",260); print(pd.DataFrame(F,columns="regla dias_alto neto_alto t_alto dias_bajo neto_bajo t_bajo t_dif antes_alto t antes_bajo t desp_alto t desp_bajo t exceso_vs_compra_alto t".split()).round(2).to_string(index=False)); print(pd.DataFrame(C,columns="regla >14 >16 >18 >20 >22 >24 >26 >30 |0-14 14-18 18-22 22-28 28+".split()).to_string(index=False))
