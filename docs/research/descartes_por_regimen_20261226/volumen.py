"""Contra la víspera de volumen extremo: vecinas, control sin volumen y cortes. Uso: PYTHONPATH=. python volumen.py medir <mercados> ; … leer"""
import sys,glob,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
MIC=dict(NQ="MNQ",ES="MES",YM="MYM",RTY="M2K",GC="MGC",SI="SIL",CL="MCL"); TMP="/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad/ag/descartes_por_regimen/"
if sys.argv[1]=="medir":
    for m in sys.argv[2].split(","):
        M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); pv=M.previo; V=np.nansum(M.V[:,:1380],1); V[V==0]=np.nan; rel=V/pd.Series(V).rolling(20,min_periods=10).mean().shift(1).to_numpy(); P=lambda t:M.primera(M.O,t,5)
        D=dict(m=m,ses=M.ses,rel=pv(rel),ret=pv((M.ultimo(955)-P(-355))/u),c=costo_puntos(MIC.get(m,m),"base")/u,g=(P(955)-P(571))/u,tarde=(P(955)-P(576))/u,noche=(P(955)-P(-355))/u)
        for p in(.6,.7,.8): v=Q.volatilidad_propia(M,p); D[f"v{p}"]=np.where(v["valida"],v["activa"]*1.,np.nan)
        pd.DataFrame(D).to_pickle(TMP+"vol_"+m+".pq"); print(m,flush=True); del M
    sys.exit()
d=pd.concat([pd.read_pickle(f) for f in glob.glob(TMP+"vol_*.pq")]).dropna(subset=["rel","ret","g","v0.7"]); G=dict(ES="ind",NQ="ind",YM="ind",RTY="ind",GC="met",SI="met",HG="met",CL="ene",NG="ene",ZN="bono"); d["cl"]=d.m.map(G).fillna("fx"); lad=-np.sign(d.ret)
def fila(n,q,col="g",k=1):
    z=d[q]; y=lad[q]*z[col]-k*z.c; x=y.groupby(z.ses).mean(); a=x[x.index<20200000]; b=x[x.index>=20200000]; t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>9 else np.nan
    return dict(corte=n,ops=len(z),dias=len(x),bruto=(lad[q]*z[col]).mean(),neto_op=y.mean(),neto_dia=x.mean(),t=t(x),antes20=a.mean(),t_a=t(a),desde20=b.mean(),t_d=t(b),sin10=x.sort_values().iloc[:-10].mean())
al=d["v0.7"]==1; mov=d.ret.abs()>.3; vo=d.rel>1.6; F=[fila("regla",al&mov&vo),fila("vol baja",~al&mov&vo),fila("alta, sin volumen (<1,3)",al&mov&(d.rel<1.3)),fila("costo doble",al&mov&vo,k=2),fila("5 min tarde",al&mov&vo,"tarde"),fila("desde 18:05",al&mov&vo,"noche"),fila("compras",al&mov&vo&(lad>0)),fila("ventas",al&mov&vo&(lad<0))]
for c in ("ind","met","ene","bono","fx"): F.append(fila("solo "+c,al&mov&vo&(d.cl==c)))
F.append(fila("sin energia",al&mov&vo&(d.cl!="ene"))); V=[fila(f"vol>{p} rel>{r} mov>{w}",(d[f"v{p}"]==1)&(d.rel>r)&(d.ret.abs()>w)) for p in(.6,.7,.8) for r in(1.3,1.5,1.6,1.8,2.) for w in(.2,.3,.5)]
F=pd.DataFrame(F+V).round(3); F.to_csv(__file__.replace(".py",".csv"),index=False); pd.set_option("display.width",220); print(F.to_string(index=False)); v=F.iloc[14:]; print("vecinas",len(v),"ganan",(v.neto_dia>0).sum(),"media",v.neto_dia.mean().round(3),"ganan antes y despues",((v.antes20>0)&(v.desde20>0)).sum())
