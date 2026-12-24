import numpy as np, pandas as pd, json
from pathlib import Path
from edgelab import costos
from edgelab.holdout import a5_bloque
from edgelab.calendario_fomc import anuncios
A=Path(__file__).parent; rng=np.random.default_rng(3); MIC={"ES":"MES","NQ":"MNQ","YM":"MYM","RTY":"M2K","GC":"MGC"}
T={s:pd.read_parquet(A/f"_{s}.parquet").set_index("f") for s in "6J GC SI HG 6E 6B ES NQ YM RTY".split()}
c=lambda s,k="base":costos.friccion_rt_puntos(MIC.get(s,s),k)
def pv(t,x):
    y=x.shift(1).astype(float); y[~t.cont]=np.nan; return y
def res(R,act,n=None,q=""):
    """R: DataFrame fecha x mercado neto (nan=no operable); act bool. 1R por dia repartido en n."""
    n=n or R.shape[1]; a=act&R.notna(); d=R.where(a,0).fillna(0).sum(axis=1)/n; m=d.groupby(d.index//100).sum(); x=R.where(a).stack(); sh=lambda z:z.mean()/z.std()*12**.5 if z.std()>0 else np.nan
    b=np.array([rng.choice(m.to_numpy(),len(m)).mean() for _ in range(4000)]); dd=a.any(axis=1); y=d.groupby(d.index//10000).sum(); y=y[y!=0]
    r=dict(n=len(x),dias=int(dd.sum()),dm=round(dd.sum()/len(m),2),neto=round(x.mean(),4),neto22=round(x[x.index.get_level_values(0)>=20220101].mean(),4),sh=round(sh(m),2),sh22=round(sh(m[m.index>=202201]),2),sin3=round(sh(m.sort_values()[:-3]),2),p=round((1+(b<=0).sum())/4001,4),anios=f"{(y>0).sum()}/{len(y)}",resto=round(R.where(~act).stack().mean(),4))
    print(f"{q:42s}",r); return d,m
def placebo(R,act,reps=1000):
    a=act.to_numpy(); v=R.fillna(0).to_numpy(); h=R.notna().to_numpy(); o=v[a&h].mean(); z=[v[np.roll(a,int(k),0)&h].mean() for k in rng.integers(10,len(a)-10,reps)]; print("   placebo corrido media",round(np.mean(z),4),"p",(1+sum(np.array(z)>=o))/(reps+1))
I=["ES","NQ","YM","RTY"]
def tab(f,ss): return pd.DataFrame({s:f(s,T[s]) for s in ss}).sort_index()
def ibs(t): return pv(t,(t["p15:55"]-t.L)/(t.H-t.L))
IB=tab(lambda s,t:ibs(t),I); IR=tab(lambda s,t:((t["x15:55_1.5_1"]-t["p18:30"]-c(s))/(1.5*t.atr)).where(t.limpia),I)
print("== IBS10 ref"); idx,im=res(IR,IB<.1,q="IBS10")
corr=lambda m:round(pd.concat([m,im],axis=1).corr().iloc[0,1],2)
print("== POSCIERRE")
def Rv(a,b,adv="base",st=None):
    def g(s,t):
        x=(t["p"+b] if st is None else t[f"x{b}_{st}_1"])-t["p"+a]; return ((x-c(s,adv))/t.atr/(st or 1)).where(t.limpia)
    return tab(g,I)
X=lambda a,b:tab(lambda s,t:pv(t,((t["p"+b]-t["p"+a])/t.atr).where(~t.emp)),I)
x=X("15:55","16:45"); R=Rv("18:30","09:25"); act=x<-.12; act=act.reindex(R.index)
d,m=res(R,act,q="BASE 0925"); print("  bruto",round(tab(lambda s,t:((t["p09:25"]-t["p18:30"])/t.atr).where(t.limpia),I).where(act).stack().mean(),4),"por mercado",R.where(act).mean().round(3).to_dict(),"corr ibs",corr(m)); placebo(R,act)
print("  por epoca",{k:round(R.where(act).loc[a:b].stack().mean(),4) for k,a,b in (("06-10",0,20101231),("11-15",20110101,20151231),("16-19",20160101,20191231),("20-21",20200101,20211231),("22-26",20220101,20270101))})
res(Rv("18:30","09:25","adverso"),act,q="adverso"); res(Rv("18:30","09:25",st=1.),act,q="stop1"); res(Rv("18:30","12:00"),act,q="sal 12:00"); res(Rv("18:30","08:20"),act,q="sal 08:20"); res(Rv("18:30","15:55"),act,q="sal 15:55"); res(Rv("20:00","09:25"),act,q="entra 20:00")
for a,b in (("15:55","16:10"),("16:00","16:45"),("16:10","16:45"),("15:55","16:30"),("15:50","16:45")): 
    for u in ((.08,.12,.2) if (a,b)==("15:50","16:45") else (.12,)): res(R,X(a,b)<-u,q=f"senal {a}-{b} u{u}")
for u in (.05,.08,.16,.2,.3): res(R,x<-u,q=f"u{u}")
res(R,x>.12,q="suba igual (control)"); res(R,x.notna(),q="todos los dias"); res(R,act&(IB>=.3),q="base con IBS>=.3"); res(R,act&(IB<.3),q="base con IBS<.3"); res(R,(IB<.3)&~act,q="IBS<.3 sin senal"); res(R,(IB<.1),q="IBS<.1 a 0925")
n4=act.sum(axis=1); one=R.where(act); print("  dias con k mercados",n4[n4>0].value_counts().to_dict(),"neto por k",{k:round(one[n4==k].stack().mean(),4) for k in (1,2,3,4)})
C=pd.concat([im,m],axis=1).fillna(0); C=C/C.std(); sh=lambda z:round(z.mean()/z.std()*12**.5,2); print("  IBS solo",sh(C[0]),"combo",sh(C.sum(axis=1)),"22+",sh(C[0][C.index>=202201]),sh(C.sum(axis=1)[C.index>=202201]))
dy=(R.where(act,0).fillna(0).sum(axis=1)/4); top=dy.sort_values(); print("  sin 10 mejores dias, suma total",round(dy.sum(),2),"->",round(top[:-10].sum(),2)); dw=pd.to_datetime(R.index.astype(str)).dayofweek; print("  dow",{k:round(R.where(act)[dw==k].stack().mean(),3) for k in range(5)})
print("== FOMC"); G=["GC","SI","HG","6E","6B","6J"]; F6=set(anuncios())
def fomc(a="13:55",b="15:55",sal="08:20",st=1.,ev=F6,adv="base",mk=G):
    RR,AC={},{}
    for s in mk:
        t=T[s]; r=pv(t,t["p"+b]-t["p"+a]); g=pv(t,pd.Series(t.index.isin(list(ev)),index=t.index).astype(float))==1; up=t[f"x{sal}_{st}_1"]-t["p18:30"]; dn=t["p18:30"]-t[f"x{sal}_{st}_-1"]; y=np.where(r>0,up,dn); ok=t.limpia&r.notna()&(r!=0)
        RR[s]=((pd.Series(y,index=t.index)-c(s,adv))/(st*t.atr)).where(ok); AC[s]=g
    RR=pd.DataFrame(RR).sort_index(); return RR,pd.DataFrame(AC).reindex(RR.index).fillna(False).astype(bool)
R6,a6=fomc(); d6,m6=res(R6,a6,q="NOCHE FOMC"); print("  por mercado",R6.where(a6).mean().round(3).to_dict(),"corr ibs",corr(m6)); placebo(R6,a6)
xx=R6.where(a6).mean(axis=1).dropna(); print("  noches",len(xx),"media",round(xx.mean(),3),"t",round(xx.mean()/xx.std()*len(xx)**.5,2),"mediana",round(xx.median(),3),"acierto",round((xx>0).mean(),2),"sin 5 mejores",round(xx.sort_values()[:-5].mean(),3),"sin 10",round(xx.sort_values()[:-10].mean(),3)); print("  epocas",{k:(len(xx.loc[a:b]),round(xx.loc[a:b].mean(),3)) for k,a,b in (("06-10",0,20101231),("11-14",20110101,20141231),("15-18",20150101,20181231),("19-21",20190101,20211231),("22-26",20220101,20270101))})
for k in (dict(adv="adverso"),dict(sal="09:25"),dict(sal="15:55"),dict(b="14:45"),dict(b="16:45"),dict(st=.75),dict(st=1.5),dict(mk=["GC","SI","HG"]),dict(mk=["6E","6B","6J"]),dict(mk=["GC","6E"]),dict(mk=I),dict(a="09:30")): r,a=fomc(**k); res(r,a,q=str(k))
for lag in (1,-1): # dia habil siguiente/anterior como evento falso
    f=sorted(T["6E"].index); ev={f[i+lag] for i,v in enumerate(f[:-1]) if v in F6 and i+lag>=0}; r,a=fomc(ev=ev); res(r,a,q=f"evento corrido {lag:+d} sesion")
# lado: es largo o corto?
sg={s:np.sign(pv(T[s],T[s]["p15:55"]-T[s]["p13:55"])) for s in G}; S=pd.DataFrame(sg).reindex(R6.index); print("  largos",round(R6.where(a6&(S>0)).stack().mean(),3),"cortos",round(R6.where(a6&(S<0)).stack().mean(),3))
print("== YEN")
a=pd.read_parquet("E:/EdgeLab-rev1206/data/m1nt8/cboe_volatility_daily.parquet",columns=["vix_close","vix9d_close"]); b=pd.read_parquet("E:/DatosNuevos_EdgeLab/cboe_vol_surface/vol_surface_daily_pre20261001.parquet",columns=["VIX3M","VVIX"])
for q in (a,b): q.index=pd.to_datetime(q.index).tz_localize(None).normalize()
v=a.join(b); v=v[(v.index>="2006-01-01")&v.vix_close.notna()].sort_index(); v["f"]=v.index.strftime("%Y%m%d").astype(int); v["desc"]=[a5_bloque(x)=="DESC" for x in v.f]; tr=(v.desc!=v.desc.shift()).cumsum(); v=v[v.desc]; tr=tr[v.index]
def sen(e=1.,w=6,u=.8,n=250,cur=("A","B","C","D"),primero=True):
    X=dict(A=v.vix9d_close/v.vix_close,B=v.vix_close/v.VIX3M,C=v.vix_close,D=v.VVIX); out={}
    for k in cur:
        x=X[k]; z=x.dropna(); zz=z.to_numpy(); q=np.full(len(zz),np.nan)
        for i in range(120,len(zz)): q[i]=(zz[max(0,i-n):i]<zz[i]).mean()
        q=pd.Series(q,index=z.index).reindex(x.index); roll=lambda y:y.groupby(tr).transform(lambda s:s.rolling(w).max()); P=roll(x); dr=np.log(x/P); th=-(.05 if k in "AB" else .1)*e; pr=dr.groupby(tr).shift(1); r=(roll(q)>u)&(dr<th)&((pr>=th) if primero else True); out[k]=r.astype(float).where(roll(q).notna()&pr.notna())
    o=pd.DataFrame(out); return o
def ses(x,idx):
    fd=v.f.to_numpy(); k=np.searchsorted(fd,idx)-1; t=pd.to_datetime(idx.astype(str)); tt=pd.to_datetime(fd[np.maximum(k,0)].astype(str)); return pd.Series(np.where((k>=0)&((t-tt).days<=4),x.to_numpy()[np.maximum(k,0)],np.nan),index=idx)
def yen(s="6J",sal="15:55",st=1.,o=None,lado=1,adv="base",ex=None):
    o=sen() if o is None else o; al=o.max(axis=1); al=al.where(o["C"].notna()) if "C" in o else al; t=T[s]; z=ses(al,t.index.to_numpy()); r=((lado*(t[f"x{sal}_{st}_{lado}"]-t["p18:30"])-c(s,adv)-.1*costos.tick_size(MIC.get(s,s)))/(st*t.atr)).where(t.limpia&z.notna()); return r.to_frame(s),(z>0).to_frame(s)
R,ac=yen(); dj,mj=res(R,ac,q="YEN BASE"); print("  corr ibs",corr(mj)); placebo(R,ac); y=R.where(ac).iloc[:,0].dropna(); print("  t",round(y.mean()/y.std()*len(y)**.5,2),"mediana",round(y.median(),3),"acierto",round((y>0).mean(),2),"sin10",round(y.sort_values()[:-10].mean(),3),"epocas",{k:(len(y.loc[a:b]),round(y.loc[a:b].mean(),3)) for k,a,b in (("06-10",0,20101231),("11-14",20110101,20141231),("15-18",20150101,20181231),("19-21",20190101,20211231),("22-26",20220101,20270101))})
for cu in "ABCD": res(*yen(o=sen(cur=(cu,))),q=f"curva {cu}")
for k in (dict(e=.6),dict(e=1.4),dict(e=1.6),dict(u=.7),dict(u=.9),dict(w=4),dict(w=8),dict(n=120+30),dict(n=500),dict(primero=False)): res(*yen(o=sen(**k)),q=str(k))
for k in (dict(sal="09:25"),dict(sal="08:20"),dict(st=.75),dict(st=1.5),dict(adv="adverso"),dict(lado=-1)): res(*yen(**k),q=str(k))
for s in ("6E","6B","GC","SI","HG"): res(*yen(s=s),q=f"otro {s}")
hv=ses((lambda q:q)(sen()["C"]),T["6J"].index.to_numpy())
z=v.vix_close.to_numpy(); q=np.array([np.nan]*120+[(z[max(0,i-250):i]<z[i]).mean() for i in range(120,len(z))]); QV=ses(pd.Series(q),T["6J"].index.to_numpy()); Rj=R
res(Rj,((QV>.8)&~ac["6J"]).to_frame("6J"),q="VIX alto sin disparo (control)"); mx=ses(pd.Series(q).rolling(6).max(),T["6J"].index.to_numpy()); res(Rj,((mx>.8)&~ac["6J"]).to_frame("6J"),q="hubo pico en 6 dias sin disparo")
rj=T["6J"]; prev=pv(rj,(rj["p15:55"]-rj["p18:30"])/rj.atr); print("  mov del yen el dia de la senal (ATR)",round(prev[ac["6J"]].mean(),3)); dw=pd.to_datetime(y.index.astype(str)).dayofweek; print("  dow",y.groupby(dw).mean().round(3).to_dict())
