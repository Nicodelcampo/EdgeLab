"""Controles de las candidatas del mapa: al revés del día de ayer con volatilidad propia alta (energía y los demás) y al revés del último rato de ayer en divisas, con pares que no participaron. Uso: PYTHONPATH=. python remate.py"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab import holdout
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
CON=dict(NQ="MNQ",ES="MES",YM="MYM",RTY="M2K",GC="MGC",SI="SIL"); t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>9 and x.std()>0 else np.nan; rng=np.random.default_rng(11); G=dict(energia=("CL","NG"),indices=("NQ","ES","YM","RTY"),metales=("GC","SI","HG"),bonos=("ZN","ZB"),divisas=("6E","6B")); D={}
def rasgos(M):
    u=np.asarray(Q.ancho_sesion(M),float); r=u/M.previo(M.ultimo(955)); return u,pd.Series(r).rolling(250,min_periods=100).rank(pct=True).to_numpy()
for ms in G.values():
    for m in ms:
        M=Q.cargar(m); u,p=rasgos(M); D[m]=dict(ses=M.ses,u=u,p=p,c=costo_puntos(CON.get(m,m),"base")/u,P={h:M.primera(M.O,h,5) for h in (-355,-354,120,500,501,571,572,630,631,720,721,930,955)},dia=M.previo(M.ultimo(955)-M.primera(M.O,571,5)),fin=M.previo(M.ultimo(955)-M.ultimo(930))); del M
def serie(ms,rasgo,e,s,th,q,lado=0,tarde=0,regimen=None,extra=0.):
    L=[]
    for m in ms:
        d=D[m]; x=d[rasgo]/d["u"]; sd=pd.Series(x).rolling(60,min_periods=30).std().shift(1).to_numpy(); r=d["p"]>q if regimen is None else regimen(d); y=(d["P"][s]-d["P"][e+tarde])/d["u"]; o=(np.abs(x)>th*sd)&r&np.isfinite(y)&np.isfinite(d["c"])&((np.sign(-x)==lado) if lado else True); L.append(pd.Series((-np.sign(x)*y-d["c"]*(1+extra))[o],d["ses"][o]))
    return L
def linea(nom,L):
    x=pd.concat(L,axis=1).mean(axis=1).sort_index(); o=sum(map(len,L)); a=pd.concat(L); y=x.groupby(x.index//10000).sum(); d=lambda q:round(x[q].mean(),3) if q.sum()>9 else None; i=x.index
    print(f"{nom:46s} ops {o:5d} dias {len(x):5d} neto/op {a.mean():+.3f} por dia {x.mean():+.3f} t {t(x):+.2f} | hasta 2013 {d(i<20140000)} 14-19 {d((i>=20140000)&(i<20200000))} 20+ {d(i>=20200000)} 23+ {d(i>=20230000)} | años {int((y>0).sum())}/{len(y)} | sin 10 {((x.sum()-x.nlargest(10).sum())/len(x)):+.3f}",flush=True); return x
print("A. Al revés del día de ayer, volatilidad propia alta"); base={}
for g,ms in G.items(): base[g]=linea(g+" 09:31-15:55 th.75 p.7",serie(ms,"dia",571,955,.75,.7))
for m in G["energia"]: linea("  "+m,serie((m,),"dia",571,955,.75,.7))
E=G["energia"]
for nom,k in {"volatilidad baja (control)":dict(regimen=lambda d:d["p"]<=.7),"sin filtro":dict(q=-1),"solo compras":dict(lado=1),"solo ventas":dict(lado=-1),"1 minuto tarde":dict(tarde=1),"costo doble":dict(extra=1.)}.items(): a=dict(q=.7); a.update(k); a.setdefault("q",.7); linea("  energia "+nom,serie(E,"dia",571,955,.75,**a))
V=[]
for e in (120,500,571,630,720):
    for th in (0,.25,.5,.75,1,1.25):
        for q in (.5,.6,.7,.8,.9): L=serie(E,"dia",e,955,th,q); x=pd.concat(L,axis=1).mean(axis=1); V.append((e,th,q,len(x),x.mean(),t(x),x[x.index>=20200000].mean(),x[x.index<20200000].mean()))
V=pd.DataFrame(V,columns="entra umbral perc dias neto t desde20 antes20".split()); print("vecinas",len(V),"ganan",(V.neto>0).mean().round(2),"| media",V.neto.mean().round(3),"| ganan antes y después",((V.desde20>0)&(V.antes20>0)).mean().round(2)); print(V.groupby("perc")[["neto","desde20","antes20"]].mean().round(3).T.to_string()); print(V.groupby("umbral")[["neto","desde20","antes20"]].mean().round(3).T.to_string()); print(V.groupby("entra")[["neto","desde20","antes20"]].mean().round(3).T.to_string())
v0=base["energia"].mean(); A=[]
for _ in range(400):
    k=int(rng.integers(260,3000)); L=serie(E,"dia",571,955,.75,.7,regimen=lambda d:np.roll(d["p"],k)>.7); A.append(pd.concat(L,axis=1).mean(axis=1).mean())
print("mismas rachas de volatilidad en otras fechas: media",round(np.mean(A),3),"p",round(np.mean(np.array(A)>=v0),3))
print("B. Al revés del último rato de ayer (15:30-15:55), volatilidad propia alta")
for g,ms in G.items(): linea(g+" 18:05-12:00 th1 p.7",serie(ms,"fin",-355,720,1,.7)); linea(g+" 09:31-15:55 th1 p.7",serie(ms,"fin",571,955,1,.7))
linea("  divisas 1 minuto tarde",serie(G["divisas"],"fin",-355,720,1,.7,tarde=1)); linea("  divisas volatilidad baja",serie(G["divisas"],"fin",-355,720,1,0,regimen=lambda d:d["p"]<=.7))
def par(k):
    d=pd.read_parquet(f"data/dukascopy_m1/{k}.parquet"); tz=pd.to_datetime(d.time_utc_ns.to_numpy(np.int64),unit="ns",utc=True).tz_convert("America/New_York").tz_localize(None); ses=(tz+pd.Timedelta(hours=6)).normalize(); f=(ses.year*10000+ses.month*100+ses.day).to_numpy(); bl={x:holdout.a5_bloque(int(x))=="DESC" for x in np.unique(f) if not holdout.es_holdout_trade_date(int(x))}; q=np.array([bl.get(x,False) for x in f]); m=((tz-ses)/pd.Timedelta("1min")).to_numpy().astype(int); d=d[q]; d=pd.DataFrame(dict(f=f[q],m=m[q],o=(d.bid_open+d.ask_open)/2,c=(d.bid_close+d.ask_close)/2,h=(d.bid_high+d.ask_high)/2,l=(d.bid_low+d.ask_low)/2,s=d.ask_open-d.bid_open)); d=d[(d.m<1019)&(pd.to_datetime(d.f.astype(str)).dt.dayofweek<5)]; g=d.groupby("f"); u0=g.h.max()-g.l.min(); u0=u0[g.size()>600]; w=lambda c,a,b,z:getattr(d[(d.m>=a)&(d.m<b)].groupby("f")[c],z)().reindex(u0.index); fe=pd.to_datetime(u0.index.astype(str)); ct=np.r_[False,(np.diff(fe)/np.timedelta64(1,"D"))<=4]; u=u0.shift(1).rolling(20,min_periods=10).mean(); prev=lambda x:x.shift(1).where(ct); cie=w("c",900,955,"last"); fin=prev(cie-w("c",900,930,"last"))/u; p=(u/prev(cie)).rolling(250,min_periods=100).rank(pct=True); sd=fin.rolling(60,min_periods=30).std().shift(1); y=(w("o",720,726,"first")-w("o",-355,-349,"first"))/u; c=(w("s",-355,-349,"first")+w("s",720,726,"first"))/2/u; return fin,sd,p,y,c
B,H=[],[]
for k in ("AUDUSD_m1_jforex","USDCHF_m1_jforex","USDJPY_m1","EURUSD_m1_jforex","GBPUSD_m1_jforex"):
    fin,sd,p,y,c=par(k); o=(fin.abs()>sd)&(p>.7)&y.notna(); z=(-np.sign(fin)*y)[o]; print(f"   {k[:6]} contado: ops {len(z)} bruto {z.mean():+.3f} t {t(z):+.2f} neto con spread real {(z-c[o]).mean():+.3f} | desde {z.index.min()}"); (B if k[:3] in ("AUD","USD") else H).append(z-c[o])
linea("  tres pares que no participaron, neto",B)
