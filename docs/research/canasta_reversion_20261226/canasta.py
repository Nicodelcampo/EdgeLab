"""Canasta REVERSION_DE_DIA + DEVUELVE + CAIDA_FUERTE con VIX>22 en ES NQ YM RTY, 09:31 a 15:55, costo de micro. Sólo DESC. Uso: PYTHONPATH=. python canasta.py <nq.pkl>"""
import sys,gc,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.holdout import a5_bloque
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
PV=dict(ES=("MES",5),NQ=("MNQ",2),YM=("MYM",.5),RTY=("M2K",5)); SE=("REVERSION_DE_DIA","DEVUELVE","CAIDA_FUERTE"); C3=("REV","DEV","CAI")
F=[]
for m,(mi,pv) in PV.items():
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); g=M.ultimo(955)-M.primera(M.O,571,5); d=pd.DataFrame(dict(f=M.ses,m=m,b=g/u,c=costo_puntos(mi,"base")/u,usd=pv*u,on=Q.miedo(M)["activa"]))
    for k,s in zip(C3,SE): q=Q.SENALES[s].funcion(M,**(Q.SENALES[s].parametros or {})); d[k]=np.where(q["activa"]&q["valida"],q["lado"],0.)
    F.append(d[np.isfinite(d.b)&np.isfinite(d.c)]); del M; gc.collect()
X=pd.concat(F,ignore_index=True); assert all(a5_bloque(int(f))=="DESC" for f in X.f.unique()); DIAS=np.sort(X.f.unique()); on=X.groupby("f").on.max().reindex(DIAS).to_numpy()
V=X[list(C3)].to_numpy(); s=V.sum(1); X["n"]=np.abs(s)
P={"REVERSION sola":V[:,0],"DEVUELVE sola":V[:,1],"DEVUELVE compras":np.maximum(V[:,1],0),"CAIDA sola":V[:,2],"canasta, una posicion":np.sign(s),"canasta, tamaño por votos":s,"canasta, 2 o mas votos":np.sign(s)*(np.abs(s)>=2),"canasta, solo compras":np.maximum(np.sign(s),0),"PLACEBO compra siempre con VIX>22":np.ones(len(X))}
sh=lambda x:x.mean()/x.std()*252**.5; t=lambda x:x.mean()/x.std()*len(x)**.5; dd=lambda x:(x.cumsum()-x.cumsum().cummax().clip(lower=0)).min()
def dia(p,fil=True,usd=False):
    p=p*(X.on.to_numpy() if fil else 1); return ((p*X.b-np.abs(p)*X.c)*(X.usd if usd else .25)).groupby(X.f).sum().reindex(DIAS),p
def linea(n,p,fil=True):
    x,q=dia(p,fil); w=np.abs(q); r=q*X.b-w*X.c; a=x[x!=0]; o=(w>0).sum(); us=dia(p,fil,True)[0]; v=X.f>=20200000
    f=lambda k:r[k].sum()/w[k].sum(); y=x[x.index>=20200000]; z=x[x.index<20200000]; s10=x.drop(x.nlargest(10).index)
    return dict(regla=n,ops=o,dias=len(a),ops_mes=o/len(DIAS)*21,bruto=(q*X.b).sum()/w.sum(),neto=f(w>=0),t=t(a),sharpe=sh(x),sh_antes=sh(z),sh_desde20=sh(y),neto_antes=f(~v),neto_d20=f(v),t_d20=t(y[y!=0]),caida=dd(x),caida_en_desvios=dd(x)/x.std(),sin10=s10.sum()/x.sum(),usd_op=us.sum()/w.sum(),caida_usd=dd(us),peor_dia_usd=us.min())
pd.set_option("display.width",250,"display.max_columns",40)
print("sesiones DESC",len(DIAS),DIAS[0],DIAS[-1],"| con VIX>22",round(on.mean(),2)); T=pd.DataFrame([linea(n,p) for n,p in P.items()]+[linea(n+" SIN FILTRO",P[n],False) for n in list(P)[:6]+[list(P)[-1]]]).round(3)
print(T.iloc[:,:11].to_string(index=False)); print(T.iloc[:,[0]+list(range(11,19))].to_string(index=False))
Z=X[X.on]; A=Z[list(C3)]!=0
print("\nsolapamiento con VIX>22 (fila: % de sus operaciones que también da la columna)"); print(pd.DataFrame({b:[(A[a]&A[b]).sum()/A[a].sum()*100 for a in C3] for b in C3},index=C3).round(0))
print("señales opuestas",int(((Z.DEV*Z.CAI)<0).sum())); W=pd.concat([dia(P[k])[0] for k in ("REVERSION sola","DEVUELVE sola","CAIDA sola")],axis=1,keys=C3); print("correlación diaria",W.corr().round(2).to_string())
print("\npor combinación exacta: ops, neto por op, días, t por día"); Z=Z.assign(r=np.sign(Z[list(C3)].sum(axis=1))*Z.b-Z.c)
for k,g in Z.groupby(list(C3)):
    if any(k) and sum(k): d=g.groupby("f").r.mean(); print(k,len(g),round(g.r.mean(),3),len(d),round(t(d),1))
print("por votos netos:",{int(k):(len(g),round(g.r.mean(),3),round(t(g.groupby('f').r.mean()),1)) for k,g in Z[Z.n>0].groupby("n")})
r=np.random.default_rng(7); me=pd.Series(DIAS//100,index=DIAS); G=[np.flatnonzero(me==k) for k in me.unique()]; B=[np.concatenate([G[i] for i in r.integers(0,len(G),len(G))]) for _ in range(2000)]
print("\ndiferencia de Sharpe contra cada una (sorteo por meses, 90 %)")
for a in ("canasta, una posicion","canasta, tamaño por votos","canasta, 2 o mas votos"):
    for b in ("REVERSION sola","DEVUELVE sola","CAIDA sola","PLACEBO compra siempre con VIX>22")+(("canasta, una posicion",) if a!="canasta, una posicion" else ()):
        x,y=dia(P[a])[0],dia(P[b])[0]; h=[sh(x.to_numpy()[i])-sh(y.to_numpy()[i]) for i in B]; print(f"{a:28} - {b:34} {sh(x)-sh(y):+.2f} [{np.percentile(h,5):+.2f} {np.percentile(h,95):+.2f}]")
print("\ncontrol: mismas rachas de VIX corridas a otras fechas (todos los corrimientos de 60 días o más)")
for n in list(P)[:-1]:
    p=P[n]; y=dia(p,False)[0].to_numpy(); w=pd.Series(np.abs(p)).groupby(X.f).sum().reindex(DIAS).to_numpy()/4; e=lambda m:((y*m).sum()/(w*m).sum(),sh(y*m)); o=e(on); K=np.array([e(np.roll(on,k)) for k in range(60,len(on)-60)]); print(f"{n:28} neto {o[0]:+.3f} control {np.nanmean(K[:,0]):+.3f} p {(1+(K[:,0]>=o[0]).sum())/(len(K)+1):.3f} | Sharpe {o[1]:.2f} control {np.nanmean(K[:,1]):.2f} p {(1+(K[:,1]>=o[1]).sum())/(len(K)+1):.3f}")
_,N,_=pd.read_pickle(sys.argv[1]); nq=pd.DataFrame({k:v for k,v in N.items() if k[1]=="NQ" and k[0][0]=="ruptura" and k[0][4]=="contexto"}).fillna(0).mean(axis=1)
print("\njunto a la ruptura del Nasdaq con contexto, desde 2020 (y antes); sesiones comunes")
for n in ("DEVUELVE sola","REVERSION sola","canasta, una posicion","canasta, tamaño por votos"):
    for et,l in (("desde 2020",lambda i:i>=20200000),("antes",lambda i:i<20200000)):
        J=pd.concat([nq,dia(P[n])[0]],axis=1,keys=["a","b"]); J=J[l(J.index)].fillna(0); a,b=J.a/J.a.std(),J.b/J.b.std(); am=J[J.b!=0]; print(f"{n:26} {et:10} n {len(J)} corr {a.corr(b):+.2f} (días con reversión {am.a.corr(am.b):+.2f}) Sharpe ruptura {sh(a):.2f} reversión {sh(b):.2f} | juntas a riesgo 0,25/0,5/1: "+" ".join(f"{sh(a+k*b):.2f}" for k in (.25,.5,1))+f" | con media ventaja a 0,5: {sh(a+.5*(b-b.mean()/2)):.2f} | caída en desvíos: ruptura {dd(a):.0f} juntas 0,5 {dd(a+.5*b)/(a+.5*b).std():.0f}")
x=dia(P["canasta, una posicion"])[0]; print("\ncanasta por año (suma en ATR/4, días)",{int(k):(round(v.sum(),2),int((v!=0).sum())) for k,v in x.groupby(x.index//10000)})
print("\nremate: la canasta sin los días-mercado de REVERSION, y qué pesa 2025")
for n,p in (("canasta sin REVERSION",np.sign(s)*(V[:,0]==0)),("REVERSION sola",V[:,0])): q=linea(n,p); print({k:round(v,3) if not isinstance(v,str) else v for k,v in q.items() if k in ("regla","ops","dias","neto","t","sharpe","sh_antes","sh_desde20","neto_d20","t_d20")})
x=dia(V[:,0])[0]; y=x[x.index>=20200000]; print("REVERSION desde 2020: días por año",{int(k):(int((v!=0).sum()),round(v.sum(),2)) for k,v in y.groupby(y.index//10000)},"tres mejores días",y.nlargest(3).round(2).to_dict())
for q in ("todo","sin 2025"):
    J=pd.concat([nq,x],axis=1,keys=["a","b"]); J=J[J.index>=20200000].fillna(0); J=J[J.index//10000!=2025] if q!="todo" else J; a,b=J.a/J.a.std(),J.b/J.b.std(); d=[]; mm=J.index//100; g=[np.flatnonzero(mm==k) for k in np.unique(mm)]; z=(a+.5*b).to_numpy(); a=a.to_numpy()
    for _ in range(2000): i=np.concatenate([g[k] for k in r.integers(0,len(g),len(g))]); d.append(sh(z[i])-sh(a[i]))
    print(q,"ruptura",round(sh(a),2),"REVERSION",round(sh(b),2),"juntas a 0,5",round(sh(z),2),"mejora, 90 %",np.percentile(d,[5,95]).round(2))
