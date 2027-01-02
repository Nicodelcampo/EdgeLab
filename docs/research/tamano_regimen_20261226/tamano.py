"""¿Tamaño fijo en ATR o variable? Familia entera de ruptura del Nasdaq con contexto (56 variantes, mismo peso). Uso: PYTHONPATH=. python tamano.py <nq.pkl de miedo_y_meseta_20261225/nq.py>
w = tamaño relativo a la base. Base (w=1): contratos = riesgo en USD / ATR en USD, o sea ya inverso a la volatilidad en dólares. Lista escrita antes de medir."""
import sys,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.holdout import a5_bloque
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
G,N,V=pd.read_pickle(sys.argv[1]); assert all(a5_bloque(int(d))=="DESC" for d in V.index)
fam=lambda X,c:pd.DataFrame({k:v for k,v in X.items() if k[1]=="NQ" and k[0][0]=="ruptura" and k[0][4]==c})
M=Q.cargar("NQ"); assert (M.ses==V.index).all(); h,l=M.rango(Q.M0,1019); u5=pd.Series(Q.media_previa(np.where(h>l,h-l,np.nan),M.contigua,5,3),V.index); del M
u=costo_puntos("MNQ","base")/V.costo; rp=V.rango_pct; pct=rp.rolling(250,min_periods=100).rank(pct=True)  # todo conocido antes de abrir: ATR de sesiones previas y VIX de la víspera
W=pd.DataFrame({"base_ATR":1.+0*u,"contrato_fijo":u,"nominal_fijo":rp,"menos_si_vol_alta":1/rp,"VIX_en_vez_de_ATR":rp/V.vix,"ATR5_en_vez_de_ATR20":u/u5,
 "mas_con_vol_propia_alta":np.where(pct>.7,1.5,.5),"mitad_con_VIX>22":np.where(V.vix>22,.5,1.),"mas_con_VIX>22":np.where(V.vix>22,1.5,.5)},V.index)
ok=rp.notna(); W=W[ok]; print("huecos rellenados con la mediana:",W.isna().sum()[lambda x:x>0].to_dict()); W=W.fillna(W.median())
sh=lambda x:x.mean(0)/x.std(0,ddof=1)*252**.5; R=list(W)[1:]; rng=np.random.default_rng(7)
def perm(n,b=20):  # bloques de 20 sesiones en otro orden, con corrimiento al azar
    i=np.roll(np.arange(n),rng.integers(n)); B=[i[j:j+b] for j in range(0,n,b)]; return np.concatenate([B[j] for j in rng.permutation(len(B))])
def boot(n,b=20): s=rng.integers(0,n,n//b+1); return ((s[:,None]+np.arange(b))%n).ravel()[:n]
def lee(y,g,o,w,titulo,nulo=2000):
    n=len(y); A=w.to_numpy(); act=o>0; A=A/A[act].mean(0); Y=y.to_numpy()[:,None]*A; s=sh(Y); sg=sh(g.to_numpy()[:,None]*A); sd=Y.std(0)
    Z=Y/sd*sd[0]; dd=(np.maximum.accumulate(np.vstack([0*Z[:1],Z.cumsum(0)]),0)[1:]-Z.cumsum(0)).max(0); orden=np.argsort(-y.to_numpy())[:10]; q=np.ones(n,bool); q[orden]=False
    P=np.array([sh(y.to_numpy()[:,None]*A[perm(n)]) for _ in range(nulo)])-s[0]; d=s-s[0]; B=np.array([(lambda z:z-z[0])(sh(Y[boot(n)])) for _ in range(nulo)])
    T=pd.DataFrame(dict(neto_op=Y.sum(0)/o.sum(),bruto_op=(g.to_numpy()[:,None]*A).sum(0)/o.sum(),t=s/252**.5*n**.5,sharpe=s,sharpe_bruto=sg,dif=d,ic_lo=np.percentile(B,5,0),ic_hi=np.percentile(B,95,0),p_perm=(P>=d-1e-9).mean(0),gan_sobre_caida=Z.sum(0)/dd,sharpe_sin10=sh(Y[q])),list(w))
    print(f"\n{titulo}: sesiones {n}, días con operación {act.sum()}, operaciones/variante {o.sum():.0f} | p del mejor de {len(R)} corregido {(P[:,1:].max(1)>=d[1:].max()).mean():.3f}"); print(T.round(3).to_string()); return s
for c in ("contexto","todo"):
    n0,g0=fam(N,c)[ok],fam(G,c)[ok]; y,g,o=n0.fillna(0).mean(axis=1),g0.fillna(0).mean(axis=1),n0.notna().mean(axis=1); i=y.index; S={}
    for nom,q in (("2020-2022",(i>=20200000)&(i<20230000)),("2023-2026",i>=20230000),("desde 2020",i>=20200000),("antes de 2020",i<20200000)): S[nom]=pd.Series(lee(y[q],g[q],o[q],W[q],f"{c} {nom}",2000 if c=="contexto" else 300),W.columns)
    a,b=S["2020-2022"],S["2023-2026"]
    for x,z,t in ((a,b,"elige 2020-22, lee 2023+"),(b,a,"elige 2023+, lee 2020-22")): m=x[R].idxmax(); print(f"{c} {t}: {m} (elegida {x[m]-x.iloc[0]:+.2f}) lee {z[m]-z.iloc[0]:+.2f} Sharpe {z[m]:.2f} contra base {z.iloc[0]:.2f}")
    print("orden de las reglas entre mitades (Spearman)",round((a-a.iloc[0])[R].rank().corr((b-b.iloc[0])[R].rank()),2))
n0=fam(N,"contexto"); q=ok&(V.index>=20230000); st=np.array([k[0][5] for k in n0]); print("\nenteros de MNQ (2 USD/punto) desde 2023: Sharpe de la familia, y riesgo medio por operación en USD")
for r in (200,400,800,1600): k=np.maximum(np.round(r/(np.outer(u[q],st)*2)),0); x=(n0[q].to_numpy()*k*u[q].to_numpy()[:,None]*2); z=np.where(np.isfinite(x),k*np.outer(u[q],st)*2,np.nan); e=n0[q].to_numpy()*r/st; print(r,"exacto",round(sh(np.nan_to_num(e).mean(1)),2),"redondeado",round(sh(np.nan_to_num(x).mean(1)),2),"riesgo real",round(np.nanmean(z)),"días que quedan en 0 contratos",round(np.mean(z[np.isfinite(z)]==0),2))
print("riesgo de 1 MNQ en USD por stop, mediana desde 2023:",{s:round(float(np.nanmedian(u[q])*s*2)) for s in (.15,.25,.4,.6)}); print("correlación de |resultado| con log(VIX) y log(rango_pct), días con operación desde 2020:",[round(np.corrcoef(abs(n0[ok].fillna(0).mean(axis=1))[lambda s:(s.index>=20200000)&(s>0)],np.log(v[ok])[lambda s:(s.index>=20200000)&(n0[ok].fillna(0).mean(axis=1)!=0)])[0,1],3) for v in (V.vix.ffill(),rp)])
