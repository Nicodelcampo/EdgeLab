import pickle, numpy as np, pandas as pd
from pathlib import Path
A=Path(__file__).parent; P=pickle.load(open(A/"_cry.pkl","rb")); rng=np.random.default_rng(4); sh=lambda z:round(z.mean()/z.std()*365**.5,2)
def run(anc=570,k=2.,sal=1020,look=14,costo=12e-4,lado=1,stop=True,lo=None,atr=0,ci=False,ult=60,usar=(0,1),consec=True):
    out=[]
    for s,O,C in [P[i] for i in usar]:
        d=O.index; CC=lambda m:C[m-1]; ts=list(range(anc+60,sal-ult+1,30)); M=pd.DataFrame({m:CC(m)/O[anc]-1 for m in ts}); full=M.reindex(pd.date_range(d[0],d[-1])); Vv=full.abs().rolling(look,min_periods=look).mean().shift(1).reindex(d)
        z=(lado*M>k*Vv) if lo is None else ((lado*M>lo[0]*Vv)&(lado*M<=lo[1]*Vv)); on=z.any(axis=1); first=z.idxmax(axis=1)
        for q in d[on]:
            m=first[q]+atr; e=O.at[q,m]; x=O.at[q,sal]; ms=sal
            if stop:
                for mm in range(m+15,sal+1,15):
                    if lado*(C.at[q,mm-1]-O.at[q,anc])<0: x=O.at[q,mm]; ms=mm; break
            if np.isfinite(e) and np.isfinite(x): 
                off=(pd.Timestamp(q).tz_localize("America/New_York")+pd.Timedelta(hours=12)).utcoffset().total_seconds()/60; fu=int((ms-off)//480-(m-off)//480) if lado>0 else 0
                out.append((q,s,m,lado*(x/e-1),lado*(x/e-1)-costo-fu*1e-4))
    return pd.DataFrame(out,columns="d s m b n".split())
D=P[0][1].index
def med(o,q,n=2):
    p=o.groupby("d").n.sum().reindex(D,fill_value=0)/n; m=p.groupby(p.index.to_period("M")).sum(); top=m.sort_values().index[-3:]; y=p.groupby(p.index.year).sum(); b=np.array([rng.choice(m.to_numpy(),len(m)).mean() for _ in range(4000)])
    print(f"{q:36s} n{len(o)} dias{o.d.nunique()} bruto{o.b.mean()*1e4:7.1f} neto{o.n.mean()*1e4:7.1f} Sh{sh(p)} 22+{sh(p[p.index.year>=2022])} 24+{sh(p[p.index.year>=2024])} sin3 {sh(p[~p.index.to_period('M').isin(top)])} p{(1+(b<=0).sum())/4001:.4f} t{p.mean()/p.std()*len(p)**.5:.2f} anios {(y>0).sum()}/{len(y)}"); return p
b=run(); p=med(b,"BASE"); y=b.n; print({k:round(v*100,1) for k,v in p.groupby(p.index.year).sum().items()},"por moneda",b.groupby("s").n.mean().mul(1e4).round(1).to_dict(),"mediana pb",round(y.median()*1e4,1),"acierto",round((y>0).mean(),2),"sin 10 mejores pb",round(y.sort_values()[:-10].mean()*1e4,1)); we=pd.DatetimeIndex(b.d).dayofweek>=5; print("finde",round(y[we].mean()*1e4,1),we.sum(),"semana",round(y[~we].mean()*1e4,1))
for k in (dict(k=1.5),dict(k=1.),dict(k=2.5),dict(anc=540),dict(anc=600),dict(anc=660),dict(sal=960),dict(sal=990),dict(sal=1080),dict(look=7),dict(look=28),dict(stop=False),dict(atr=15),dict(atr=60),dict(lado=-1),dict(costo=20e-4),dict(costo=30e-4),dict(lo=(.3,1.)),dict(lo=(1.,1.5)),dict(lo=(1.5,2.)),dict(usar=(0,)),dict(usar=(1,))): med(run(**k),str(k),len(k.get("usar",(0,1))))
# control: comprado a las mismas horas todos los dias, y dias alcistas del mes (tendencia)
for (s,O,C) in P:
    r=(O[1020]/O[660]-1); print(s,"11:00-17:00 todos los dias bruto pb",round(r.mean()*1e4,1)); 
    g=b[b.s==s].set_index("d"); c0=O[570]; tr=(c0/c0.shift(5)-1); hi=tr>0; print("   senal con tendencia 5d + / -",round(g.n[hi.reindex(g.index)].mean()*1e4,1),round(g.n[~hi.reindex(g.index)].mean()*1e4,1))
# placebo: misma hora de entrada, stop al -distancia de la regla (dist propia), dias al azar
S={s:(O,C) for s,O,C in P}; ob=p.mean()/p.std()*365**.5; z=[]; zb=[]; arr={s:(O.to_numpy(),C.to_numpy()) for s,(O,C) in S.items()}; c0=540
info=[]
for q,s,m in b[["d","s","m"]].itertuples(index=False): O=S[s][0]; info.append((s,m,O.at[q,m]/O.at[q,570]-1))
for _ in range(400):
    dd=np.zeros(len(D)); bb=[]
    for s,m,di in info:
        i=rng.integers(len(D)); O,C=arr[s]; e=O[i,m-c0]; lv=e/(1+di); t=np.arange(m+15,1021,15); w=np.flatnonzero(C[i,t-1-c0]<lv); x=O[i,(t[w[0]] if len(w) else 1020)-c0]; g=x/e-1; bb.append(g); dd[i]+=(g-12e-4)/2
    z.append(dd.mean()/dd.std()*365**.5); zb.append(np.mean(bb))
print("placebo dias al azar con stop propio: bruto pb",round(np.nanmean(zb)*1e4,1),"p",(1+np.nansum(np.array(z)>=ob))/401)
