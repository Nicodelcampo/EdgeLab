"""¿Un mercado anticipa a otro a escala de horas? Lista fija escrita antes de medir. El signo es el del mecanismo; si el dato va al revés se ve como bruto negativo.
Señal: movimiento/ancho de 20 sesiones de la fuente (dos bonos: su media), activa si pasa de `th` desvíos de sus 60 sesiones previas. Uso: PYTHONPATH=. python cruces.py <precios.pkl>"""
import sys,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk.fichas import costo_puntos
P=pd.read_pickle(sys.argv[1]); IDX=("ES","NQ","YM","RTY"); CON=dict(ES="MES",NQ="MNQ",YM="MYM",RTY="M2K",GC="MGC",CL="MCL"); V=dict(noche=("p1805","u565","p571"),manana=("p571","u660","p661"))
CO={m:costo_puntos(CON.get(m,m),"base")/P[m].u for m in P}; mov=lambda m,v:(P[m][V[v][1]]-P[m][V[v][0]])/P[m].u
def resta(a,b,v): return mov(a,v)-mov(b,v)
def media(ms,v): return pd.concat([mov(m,v) for m in ms],axis=1).mean(axis=1,skipna=False)
# nombre: (señal, [(mercado, signo)], ventanas). En rotación son dos patas: vende la que lideró y compra la rezagada.
F={"bonos->indices (tasa: bono baja, indice baja)":(lambda v:media(("ZN","ZB"),v),[(m,1) for m in IDX],0),
   "bonos->NQ":(lambda v:media(("ZN","ZB"),v),[("NQ",1)],0),
   "CL->indices (demanda)":(lambda v:mov("CL",v),[(m,1) for m in IDX],0),"CL->6E (dolar)":(lambda v:mov("CL",v),[("6E",1)],0),
   "rotacion NQ-ES 2 patas":(lambda v:resta("NQ","ES",v),[("NQ",-1),("ES",1)],1),"rotacion NQ-RTY 2 patas":(lambda v:resta("NQ","RTY",v),[("NQ",-1),("RTY",1)],1),
   "GC->indices (refugio)":(lambda v:mov("GC",v),[(m,-1) for m in IDX],0),"ZN->indices (refugio)":(lambda v:mov("ZN",v),[(m,-1) for m in IDX],0),
   "ES->GC (refugio)":(lambda v:mov("ES",v),[("GC",-1)],0),"ES->ZN (refugio)":(lambda v:mov("ES",v),[("ZN",-1)],0)}
def corre(f,v,sal,th,reg,propia=False):
    fs,ts,_=F[f]; x=fs(v).dropna(); sd=x.rolling(60,min_periods=30).std().shift(1); x=x[np.abs(x)>th*sd]; s=np.sign(x); B=[];C=[]
    for m,sg in ts:
        p=P[m].reindex(x.index); q={"todo":p.u>0,"alta":p.alta==1,"baja":p.alta==0,"vix>22":p.vix>22,"vix<=22":p.vix<=22}[reg]
        lado=s*sg if not propia else np.sign(mov(m,v).reindex(x.index)); b=lado*(p[sal]-p[V[v][2]])/p.u; b=b.where(q); B.append(b); C.append(CO[m].reindex(x.index).where(b.notna()))
    B,C=pd.concat(B,axis=1),pd.concat(C,axis=1)
    if F[f][2]: ok=B.notna().all(axis=1); B,C=B[ok],C[ok]
    ok=B.notna().any(axis=1); return B[ok].mean(axis=1),C[ok].mean(axis=1),int(B.notna().sum().sum())
t=lambda z:z.mean()/z.std()*len(z)**.5 if len(z)>5 else np.nan
if __name__=="__main__":
    L=[];S=[]
    for f in F:
        for v in ("manana",) if F[f][2] else V:
            for sal in ("p720","p955"):
                for th in (.5,1.):
                    for reg in ("todo","alta","baja","vix>22","vix<=22"):
                        b,c,o=corre(f,v,sal,th,reg)
                        if len(b)<60: continue
                        n=b-c; i=n.index.to_numpy(); a=i<20200000; h=i<np.median(i); L.append((f,v,sal,th,reg,len(b),o,b.mean(),t(b),n.mean(),t(n),(-b-c).mean(),n[a].mean(),n[~a].mean(),n[h].mean(),n[~h].mean(),n.sort_values()[:-10].mean())); S.append((b,c))
    I=pd.DataFrame(L,columns="cruce ventana sale umbral regimen dias ops bruto t_b neto t_n neto_inv antes20 desde20 mitad1 mitad2 sin10".split()); pd.set_option("display.width",250); pd.set_option("display.max_rows",500)
    print("casillas",len(I),"| netas positivas",(I.neto>0).mean().round(3),"| t neto>2:",(I.t_n>2).sum(),"| |t bruto|>2:",(I.t_b.abs()>2).sum(),"| máximo |t bruto|:",I.t_b.abs().max().round(2),I.loc[I.t_b.abs().idxmax(),["cruce","ventana","sale","umbral","regimen","t_b"]].tolist())
    rng=np.random.default_rng(7); ms=pd.period_range("2006-01","2026-09",freq="M").strftime("%Y%m"); pos={k:j for j,k in enumerate(ms)}; K=len(ms); G=[]
    for b,c in S: j=np.array([pos[str(d)[:6]] for d in b.index]); G.append((np.bincount(j,b,K),np.bincount(j,b*c,K),c.sum(),(b*b).sum(),(c*c).sum(),len(b)))
    MB,MX=np.array([g[0] for g in G]),np.array([g[1] for g in G]); sc,bb,cc,n=(np.array([g[k] for g in G]) for k in (2,3,4,5)); tt=lambda s1,s2:s1/n/np.sqrt((s2-s1*s1/n)/(n-1))*n**.5; Z=[]; W=[]
    for _ in range(2000):
        e=rng.choice([-1,1],K); sb=MB@e; y=tt(sb,bb); w=tt(sb-sc,bb-2*(MX@e)+cc); Z.append((np.abs(y).max(),(np.abs(y)>2).sum(),w.max(),(w>2).sum())); W.append(y)
    Z=np.array(Z); print("placebo signo por mes: max|t b| med y 95%",np.quantile(Z[:,0],[.5,.95]).round(2),"| |t b|>2 med y 95%",np.quantile(Z[:,1],[.5,.95]),"| max t neto",np.quantile(Z[:,2],[.5,.95]).round(2),"| t n>2",np.quantile(Z[:,3],[.5,.95])); W=np.array(W); I["p_plac"]=(np.sum(W>=I.t_b.to_numpy(),0)+1)/2001
    print(I.sort_values("t_n",ascending=False).head(15).round(3).to_string(index=False)); print("\nAl revés del mecanismo:"); I["t_inv"]=[t(-b-c) for b,c in S]; print(I.sort_values("t_inv",ascending=False).head(10).round(3).to_string(index=False))
    print("\nFAMILIA (media de umbrales y salidas)"); print(I.groupby(["cruce","ventana","regimen"],sort=False)[["dias","bruto","t_b","neto","antes20","desde20","neto_inv"]].mean().round(3).to_string())
