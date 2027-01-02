"""Controles: ¿es el viernes de Deribit o cualquier día y hora?, ¿es el lunes del Nasdaq o el azar?, y ¿la ruptura de apertura es la misma ventaja que la ruptura del Nasdaq ya anotada? Uso: PYTHONPATH=. python remate.py <salida de indices.py> <salida de miedo_y_meseta_20261225/nq.py>"""
import sys,glob,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab import holdout
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
rng=np.random.default_rng(7); tt=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>9 else np.nan
OO={}
for k in ("BTCUSDT","ETHUSDT","SOLUSDT"):
    d=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"data/cripto_1h_desc/{k}_*.parquet"))]).sort_index(); d=d[~d.index.duplicated()]; O=d.o[[holdout.a5_bloque(int(x))=="DESC" for x in d.index.strftime("%Y%m%d")]].asfreq("h"); O.index=O.index.tz_localize(None) if O.index.tz else O.index; OO[k]=O
def fam(h0,cuales=tuple(OO)):
    """Familia de 12 variantes (previa 1/2 h, umbral 0/0,5/1 %, salida 4/6 h), por fecha: suma y cantidad."""
    s,n=[],[]
    for k in cuales:
        O=OO[k]; q=O.index.hour==h0
        for p in (1,2):
            r=O/O.shift(p)-1
            for th in (0,.005,.01):
                for h in (4,6): g=(-np.sign(r)*(O.shift(-h)/O-1))[q&(r.abs()>th)].dropna(); g.index=g.index.normalize(); s.append(g); n.append(g*0+1)
    a,b=pd.concat(s,axis=1).fillna(0).sum(axis=1),pd.concat(n,axis=1).fillna(0).sum(axis=1); return a*1e4,b
m=lambda a,b,q:a[q].sum()/b[q].sum(); T=np.full((7,24),np.nan)
for h in range(24):
    a,b=fam(h)
    for w in range(7): T[w,h]=m(a,b,a.index.dayofweek==w)
v=T[4,8]; print("familia Deribit viernes 08 UTC, bruto pb",round(v,1),"| puesto entre 168 combinaciones de día y hora:",int((T>v).sum()+1),"| viernes, otras horas media",round(np.nanmean(np.delete(T[4],8)),1),"| 08 UTC por día lun-dom",T[:,8].round(1))
a,b=fam(8); f=a.index.dayofweek==4; al=np.array([m(a,b,rng.permutation(f)) for _ in range(4000)]); print("p contra días al azar",round((al>=v).mean(),4)); dd=a.index[f]; ult=pd.Series(dd.day+7>dd.days_in_month,dd).reindex(a.index,fill_value=False).to_numpy()
print("último viernes",round(m(a,b,ult),1),"n",int(ult.sum()),"| otros viernes",round(m(a,b,f&~ult),1)); print("por año",{int(y):round(m(a,b,f&(a.index.year==y)),1) for y in sorted(set(a.index.year))}); z=a[f]; print("sin los 10 mejores viernes",round((z.sum()-z.nlargest(10).sum())/b[f].sum(),1),"de",len(z)); print("por moneda",{k:round(m(*fam(8,(k,)),fam(8,(k,))[0].index.dayofweek==4),1) for k in OO})
for m_ in ("NQ","ES"):
    M=Q.cargar(m_); u=np.asarray(Q.ancho_sesion(M),float); x=(M.primera(M.O,955,3)-M.primera(M.O,571,3)-costo_puntos("M"+m_ if m_!="ES" else "MES","base"))/u; d=pd.Series(x,pd.to_datetime(M.ses.astype(str))).dropna(); w=d.index.dayofweek; print(m_,"09:31-15:55 comprado neto por día",{i:(round(d[w==i].mean(),3),round(tt(d[w==i]),1)) for i in range(5)},"| lunes 2006-13, 14-19, 20+",[round(d[(w==0)&(d.index.year>=p)&(d.index.year<=q)].mean(),3) for p,q in ((2006,2013),(2014,2019),(2020,2026))])
    if m_=="NQ":
        lu=d[w==0]; per=np.array([d.sample(len(lu),random_state=int(i)).mean() for i in range(2000)]); print("p del lunes contra días al azar",(per>=lu.mean()).mean(),"(por 5 días elegibles)")
        lado=np.sign(M.primera(M.O,600,3)-M.primera(M.O,570,3)); base=pd.Series(lado*(M.primera(M.O,955,3)-M.primera(M.O,600,3))/u,M.ses)
SAL=pd.read_pickle(sys.argv[1])
G,N_,V_=pd.read_pickle(sys.argv[2]); COST=costo_puntos("MNQ","base"); ya={c:pd.DataFrame({k[0]:v for k,v in G.items() if k[1]=="NQ" and k[0][0]=="ruptura" and k[0][4]==c}).fillna(0).mean(axis=1) for c in sorted({k[0][4] for k in G if k[0][0]=="ruptura"})}  # nq.pkl de miedo_y_meseta_20261225/nq.py
r=SAL["ruido","NQ"][0].mean(axis=1); ap=SAL["apertura","NQ"][0].mean(axis=1); re=SAL["apertura","ES"][0].mean(axis=1); K=r.index>=20200000
print("correlación diaria desde 2020: ruido~apertura",round(r[K].corr(ap[K]),2),"| apertura NQ~ES",round(ap[K].corr(re.reindex(ap.index).fillna(0)[K]),2),"| apertura NQ~rumbo 09:30-10:00",round(ap[K].corr(base.reindex(ap.index)[K]),2))
for nom,q in (("ruido",r),("apertura",ap)):
    print(nom,"contra la ruptura del Nasdaq ya anotada, desde 2020:",{c:round(q[K].corr(x.reindex(q.index).fillna(0)[K]),2) for c,x in ya.items()},"| media diaria sola",round(q[K].mean(),4))
    for c,x in ya.items(): X=x.reindex(q.index).fillna(0)[K]; Y=q[K]; be=Y.cov(X)/X.var(); e=Y-be*X; print("   lo que agrega sobre",c,": media",round(e.mean(),4),"t",round(tt(e),2))
