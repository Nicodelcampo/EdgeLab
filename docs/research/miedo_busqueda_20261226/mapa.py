"""Mapa hora por hora de reversión y continuación, partido por miedo. 192 pares formación-tenencia × 2 umbrales × 4 regímenes × 5 grupos de mercados. Escrito antes de medir.
Control: signos al azar por mes (el mejor de todo el mapa) y elegir en años impares para leer en pares, y al revés. Uso: PYTHONPATH=. python mapa.py <salida.pkl>"""
import sys,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
GR=dict(indices=("NQ","ES","YM","RTY"),metales=("GC","SI","HG"),energia=("CL","NG"),bonos=("ZN","ZB"),divisas=("6E","6B")); CON=dict(NQ="MNQ",ES="MES",YM="MYM",RTY="M2K",GC="MGC",SI="SIL")
HS=[-355,120,500,571,630,720,840,930,955]; MES=pd.period_range("2006-01","2026-09",freq="M"); pos={str(p).replace("-",""):i for i,p in enumerate(MES)}; vix=Q._cboe()["vix_close"].dropna(); R={}
for g,ms in GR.items():
    for m in ms:
        M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); c=costo_puntos(CON.get(m,m),"base")/u; mes=np.array([pos[str(s)[:6]] for s in M.ses]); P={h:M.primera(M.O,h,5) for h in HS}; U={h:M.ultimo(h,max(h-30,-360)) for h in HS[1:]}; U[HS[0]]=P[HS[0]]
        vx=Q._de_la_vispera(M,vix); pr=pd.Series(u/M.previo(M.ultimo(955))).rolling(250,min_periods=100).rank(pct=True).to_numpy(); RG={"VIX>22":vx>22,"VIX<=22":vx<=22,"propio alto":pr>.7,"propio bajo":pr<=.7}
        ay={"ayer dia":M.previo(U[955]-P[571]),"ayer 15:30-15:55":M.previo(U[955]-U[930]),"noche previa":P[HS[0]]-M.previo(U[955])}
        for j,b in enumerate(HS[:-1]):
            F={**ay,**{f"{a}>{b}":U[b]-P[a] for a in HS[:j]}}
            for fn,f in F.items():
                x=f/u; sd=pd.Series(x).rolling(60,min_periods=30).std().shift(1).to_numpy()
                for k in HS[j+1:]:
                    y=(P[k]-P[b])/u
                    for th in (.5,1.):
                        op=(np.abs(x)>th*sd)&np.isfinite(y)&np.isfinite(c); z=np.sign(x)*y
                        for rn,q in RG.items():
                            o=op&q; B,N,K=R.setdefault((g,fn,b,k,th,rn),[np.zeros(len(MES)) for _ in range(3)]); B+=np.bincount(mes[o],z[o],len(MES)); N+=np.bincount(mes[o],minlength=len(MES)); K+=np.bincount(mes[o],c[o],len(MES))
        del M
K=list(R); B,N,C=(np.array([R[k][i] for k in K]) for i in range(3)); pd.to_pickle((K,B,N,C,MES),sys.argv[1]); I=pd.DataFrame(K,columns="grupo forma entra sale umbral regimen".split()); n=N.sum(1); tt=lambda X:X.mean(1)/np.where(X.std(1)>0,X.std(1),np.nan)*X.shape[1]**.5
I["ops"]=n; I["bruto"]=B.sum(1)/n; I["t"]=tt(B); s=np.sign(I.bruto.to_numpy()); NT=s[:,None]*B-C; I["neto"]=NT.sum(1)/n; I["tn"]=tt(NT); ok=(n>=150); print("celdas",len(I),"con 150 ops",int(ok.sum()))
an=np.array([p.year for p in MES]); im=an%2==1; I["neto20"]=NT[:,an>=2020].sum(1)/np.maximum(N[:,an>=2020].sum(1),1); rng=np.random.default_rng(5); E=np.sqrt((B[ok]**2).sum(1)); mx=np.array([np.abs((B[ok]*rng.choice([-1,1],len(MES))).sum(1)/E).max() for _ in range(1000)]); t0=np.abs(B[ok].sum(1)/E); print("máximo |t| del mapa",t0.max().round(2),"| azar: mediana y 95 %",np.quantile(mx,[.5,.95]).round(2))
pd.set_option("display.width",220)
for r in RG:
    q=ok&(I.regimen==r).to_numpy(); print(r,"celdas",q.sum(),"| netas positivas",(I.neto[q]>0).mean().round(3),"| t neto>2",(I.tn[q]>2).sum(),"| correlación de t bruto impares-pares",np.corrcoef(tt(B[q][:,im]),tt(B[q][:,~im]))[0,1].round(3))
    for g in GR:
        w=q&(I.grupo==g).to_numpy(); L=[]
        for a,b in ((im,~im),(~im,im)):
            sa=np.sign(B[w][:,a].sum(1)); na=sa[:,None]*B[w]-C[w]; ta=tt(na[:,a]); top=np.argsort(-np.nan_to_num(ta,nan=-9))[:15]; L.append((na[top][:,b].sum()/max(N[w][top][:,b].sum(),1),tt(na[top][:,b].sum(0)[None])[0]))
        print("   ",g,"15 elegidas en una mitad, neto en la otra:",[(round(x,3),round(y,1)) for x,y in L])
print(I[ok].sort_values("tn",ascending=False).head(40).round(3).to_string(index=False))
