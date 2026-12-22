import pandas as pd,numpy as np
D='E:/EdgeLab-turnos/modulos/'; F=[];Y={};S={}
from edgelab.holdout import a5_bloque
def solo_desc(*F): return np.array([all(a5_bloque(int(x))=="DESC" for x in t) for t in zip(*F)],bool)  # mascara_a5_limpia deja pasar REP
cal=pd.bdate_range('2018-01-01','2026-09-30').strftime('%Y%m%d').astype(int).values; cal=cal[np.asarray(solo_desc(cal,cal))]
def sh(x): return x.mean()/x.std()*252**.5 if x.std()>0 else np.nan
for k in 'R Z T Q N O C V F P E A20 S W A1'.split():
    d=pd.read_pickle(D+k+'.pkl')
    if not len(d): F.append(dict(m=k,n=0)); continue
    w=d.qty/d.qty.max() if k in('P','F','C','V','O','Z','A20') else pd.Series(1.,d.index)
    g=d.assign(p=d.neto*w,b=d.bruto*w,a=d.azar*w,ent=d.entry_time_utc); 
    s=g.groupby('fecha').p.sum().reindex(cal,fill_value=0.); S[k]=s; v=(g.b-g.a).dropna()
    dd=v.groupby(g.fecha).sum(); an=cal//10000; r=s[an>=2024]
    F.append(dict(m=k,n=g.ent.nunique(),mes=g.ent.nunique()/(len(cal)/21),bruto=np.average(d.bruto,weights=w),neto=np.average(d.neto,weights=w),azar=np.average(d.azar.fillna(0),weights=w),t_neto=s.mean()/s.std()*len(s)**.5,t_vs_azar=dd.mean()/dd.std()*len(dd)**.5,Sh=sh(s),Sh18_23=sh(s[an<2024]),Sh24=sh(r),noche=d['ne'].mean(),largo=(d.side>0).mean()))
    Y[k]=s.groupby(an).sum()
pd.set_option('display.width',220); print(pd.DataFrame(F).round(2).to_string(index=False)); Y=pd.DataFrame(Y); print((Y/100).round(1).to_string()); print('dias DESC',len(cal)); S=pd.DataFrame(S); print(S.corr().round(2).to_string())
print('--- V sobre R+T+Z')
v=S.V.values; X=np.c_[np.ones(len(S)),S[['R','T','Z']].values]; b,*_=np.linalg.lstsq(X,v,rcond=None); e=v-X@b; se=np.sqrt(np.diag(np.linalg.inv(X.T@X))*(e@e)/(len(v)-4)); print('alfa bps/dia',b[0].round(2),'t',(b[0]/se[0]).round(2),'betas',b[1:].round(2))
z=S/S.std(); a=z[['R','T','Z']].mean(axis=1); c=z[['R','T','Z','V']].mean(axis=1); an=cal//10000
for n,q in (('RTZ',a),('RTZ+V',c)): print(n,'Sh',round(sh(q),2),'18-23',round(sh(q[an<2024]),2),'24+',round(sh(q[an>=2024]),2))
for k in 'RTZV':
    d=pd.read_pickle(D+k+'.pkl'); s=d.groupby('fecha').neto.sum().sort_values(ascending=False); print(k,'neto por op con costo x2',round((d.neto-d.costo).mean(),2),'| sin los 10 mejores dias',round((d.neto.sum()-s.head(10).sum())/len(d),2),'| largos',round(d.neto[d.side>0].mean(),2),'cortos',round(d.neto[d.side<0].mean(),2))
