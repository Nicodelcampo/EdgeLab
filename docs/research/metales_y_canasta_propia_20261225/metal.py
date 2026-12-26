"""Metales: profundizar 'seguir a Asia' (plata, cobre, confirmación, salidas) y tres ideas nuevas. Lista cerrada antes de medir. Unidad: rango medio de 20 sesiones."""
import os,sys,warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
from mec import ejec,t
MIC=dict(GC="MGC",SI="SIL",HG="MHG"); MM={m:Q.cargar(m) for m in (*MIC,"ES","6E")}; U={m:np.asarray(Q.ancho_sesion(M),float) for m,M in MM.items()}
def mov(m,a,b):
    M=MM[m]; return pd.Series((M.ultimo(b,b-15)-M.primera(M.O,a,5))/U[m],index=M.ses)
def corre(m,ent,lado,fin,k=.75,tarde=0):
    M=MM[m]; s=pd.Series(lado).reindex(M.ses).fillna(0).to_numpy(float); e=(np.broadcast_to(ent,len(s))+360+tarde).astype(np.int64); g=ejec(M.O,M.H,M.L,M.C,U[m],e,s,k,fin+360)
    c=costo_puntos(MIC[m],"base",e-360,np.full(len(s),fin)); return pd.DataFrame(dict(g=g,n=g-c/U[m],s=s),index=M.ses).dropna()
R={}; hh=lambda x:f"{x//60:02d}:{x%60:02d}"
def asia(m):
    M=MM[m]; mi=Q.minuto_en_zona(M,"15:00","Asia/Shanghai"); W=np.array([M.O[i,k:k+5] for i,k in enumerate(mi+360)]); ok=np.isfinite(W); p=np.where(ok.any(1),W[np.arange(len(W)),ok.argmax(1)],np.nan); return pd.Series((p-M.primera(M.O,-300,5))/U[m],index=M.ses),mi+5
A={m:asia(m)[0] for m in MM}
for m in MIC:
    x=A[m]; ent=asia(m)[1]; otro=A["SI" if m!="SI" else "GC"].reindex(x.index); eu=A["6E"].reindex(x.index)
    for th in (.2,.3,.45):
        for cn,c in (("sola",True),("con otro metal",np.sign(otro)==np.sign(x)),("con euro",np.sign(eu)==np.sign(x))):
            for f in (500,810,990): R["A sigue Asia",f"{th} {cn} hasta {hh(f)}",m]=(ent,np.sign(x)*(abs(x)>th)*c,f)
    lo=mov(m,180,500); no=mov(m,-300,180); suma=lo+no
    for f in (810,990):
        R["B Asia y Londres iguales, sigue 08:21",f">0.5 hasta {hh(f)}",m]=(501,np.sign(suma)*((np.sign(lo)==np.sign(no))&(abs(suma)>.5)),f); R["B Londres deshizo Asia, sigue Londres",f">0.3 hasta {hh(f)}",m]=(501,np.sign(lo)*((np.sign(lo)!=np.sign(no))&(abs(lo)>.3)),f)
    dia=mov(m,-355,810)
    for th in (.6,.9):
        for l,nm in ((1,"sigue"),(-1,"en contra")): R[f"C dia grande a las 13:30, {nm}",f">{th} hasta 16:30",m]=(811,l*np.sign(dia)*(abs(dia)>th),990)
    es=mov("ES",570,690).reindex(x.index); prop=mov(m,570,690)
    for th in (.4,):
        R["D bolsa cae fuerte y el metal sube: comprar",f">{th} hasta 16:30",m]=(691,((es<-th)&(prop>0)).astype(float),990); R["D bolsa cae fuerte y el metal cae: vender",f">{th} hasta 16:30",m]=(691,-((es<-th)&(prop<0)).astype(float),990)
if __name__=="__main__":
    print("reglas",len(R)); Z={k:corre(k[2],*v) for k,v in R.items()}; F=[]; orb=pd.read_csv("docs/research/canasta_propia_intradia_20261225/SERIE_DIARIA_ORB.csv").set_index("fecha").neto
    v=lambda m,a:((MM[m].ses>=a)&np.isfinite(U[m])).sum()/21
    for (fam,var,m),z in Z.items():
        B=z.index>=20190101; y=z.index//10000; F.append((fam,var,m,len(z)/v(m,0),z.g.mean(),z.n.mean(),t(z.n),t(z.n[y%2==0]),t(z.n[y%2==1]),z.n[~B].mean(),z.n[B].mean(),t(z.n[B]),t(z.n[B&(z.s>0)]),t(z.n[B&(z.s<0)]),z.n[B].corr(orb.reindex(z.index).fillna(0)[B])))
    T=pd.DataFrame(F,columns="familia variante metal ops_mes bruto neto t t_par t_impar neto_hasta18 neto_19 t_19 t_compra19 t_venta19 corr_ORB".split()); T.to_csv(os.path.dirname(os.path.abspath(__file__))+"/metal.csv",index=False); pd.set_option("display.width",260); pd.set_option("display.max_colwidth",60)
    print(T[T.familia.str[0]!="A"].round(3).to_string(index=False)); a=T[T.familia.str[0]=="A"]; print(a.sort_values("t",ascending=False).head(22).round(3).to_string(index=False))
    a=a.assign(conf=a.variante.str.extract(r" (.*) hasta")[0],sal=a.variante.str[-5:],th=a.variante.str.split().str[0]); print(a.groupby(["metal","conf"])[["neto","t","neto_19","t_19"]].mean().round(3)); print(a.groupby(["metal","sal"])[["neto","t","neto_19","t_19"]].mean().round(3)); print(a.groupby(["metal","th"])[["neto","t","neto_19","t_19"]].mean().round(3))
    # elección cruzada y azar por cambio de signo de cada día
    r=np.random.default_rng(3); dias=np.unique(np.concatenate([z.index for z in Z.values()])); ix=[np.searchsorted(dias,z.index) for z in Z.values()]; zs=list(Z.values()); mejor=np.array([max(t((z.g*0+z.g*sg[i])-(z.g-z.n)) for z,i in zip(zs,ix) if len(z)>15) for sg in (r.choice([-1.,1.],len(dias)) for _ in range(120))]); print("mejor t real",round(T.t.max(),2),"azar mediana/95%",np.quantile(mejor,[.5,.95]).round(2),"p",(mejor>=T.t.max()).mean())
    for a_,b_ in (("t_par","t_impar"),("t_impar","t_par")): i=T[a_].idxmax(); print("elige",a_,T.loc[i,["familia","variante","metal",a_,b_]].tolist())
