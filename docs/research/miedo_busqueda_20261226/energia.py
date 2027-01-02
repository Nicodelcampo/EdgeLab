"""La reversión de energía como se operaría: stops, meses, dólares por contrato, y qué suma a la ruptura del Nasdaq con contexto. Uso: PYTHONPATH=. python energia.py <nq.pkl de miedo_y_meseta_20261225/nq.py>"""
import sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,"docs/research/auditoria_canasta_propia_20261225")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
from mec import ejec
t=lambda x:x.mean()/x.std()*len(x)**.5; PV=dict(CL=1000,NG=10000); K={}; F=[]; USD={}
for m,mi in (("CL","MCL"),("NG","NG")):
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); K[m]=M,u
    print(m,"rango medio desde 2023 en USD por contrato grande",round(np.nanmean(u[M.ses>=20230000])*PV[m]),"| costo/rango desde 2020",round(np.nanmean((costo_puntos(mi,"base")/u)[M.ses>=20200000]),4),mi)
def dia(st,th=.75,p=.7,ent=571,sal=955):
    A=[]; o=0
    for m,mi in (("CL","MCL"),("NG","NG")):
        M,u=K[m]; d=Q.ayer_al_reves(M,th); v=Q.volatilidad_propia(M,p); q=d["activa"]&d["valida"]&v["activa"]&v["valida"]; g=ejec(M.O,M.H,M.L,M.C,u,np.full(len(u),ent+360,np.int64),np.where(q,d["lado"],0.).astype(float),st,sal+360)-costo_puntos(mi,"base")/u; ok=np.isfinite(u); A.append(pd.Series(np.nan_to_num(g[ok]),M.ses[ok])); o+=np.isfinite(g[ok]).sum()
    return pd.concat(A,axis=1).fillna(0).sum(axis=1).sort_index(),o
for st in (9.,1.,.75,.5,.35,.25):
    x,o=dia(st); a=x[x!=0]; F.append((st,o,x.sum()/o,t(a),x[x.index<20200000].sum()/max((x[x.index<20200000]!=0).sum(),1),a[a.index>=20200000].mean(),a.min(),x.mean()/x.std()*252**.5))
print(pd.DataFrame(F,columns="stop ops neto_op t antes20 desde20 peor_dia sharpe".split()).round(3).to_string(index=False))
x=np.mean([dia(.5,th,p)[0] for th in (.5,.75,1.) for p in (.6,.7,.8)],0); i=dia(.5)[0].index; en=pd.Series(x,i); G,N,V=pd.read_pickle(sys.argv[1]); nq=pd.DataFrame({k:v for k,v in N.items() if k[1]=="NQ" and k[0][0]=="ruptura" and k[0][4]=="contexto"}).fillna(0).mean(axis=1)
D=pd.concat([nq,en],axis=1,keys=["nq","en"]).fillna(0); D=D[D.index>=20200000]; sh=lambda z:z.mean()/z.std()*252**.5; print("desde 2020: correlación diaria",round(D.nq.corr(D.en),3),"| Sharpe NQ",round(sh(D.nq),2),"energía (media de 9 variantes)",round(sh(D.en),2)); me=D.copy(); me.index=pd.PeriodIndex(D.index.astype(str).str[:6],freq="M"); me=me.groupby(level=0).sum(); print("correlación mensual",round(me.nq.corr(me.en),3),"meses con energía",round((me.en!=0).mean(),2))
for w in (.25,.5,1.): z=D.nq/D.nq.std()+w*D.en/D.en.std(); print("  peso de riesgo de energía",w,"Sharpe",round(sh(z),2),"| con media ventaja de energía",round(sh(z-w*D.en.mean()/2/D.en.std()),2),"| sin ventaja",round(sh(z-w*D.en.mean()/D.en.std()),2))
