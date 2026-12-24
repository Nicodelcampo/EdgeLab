"""Las 35 reglas vivas x las razones: operar la regla solo cuando la razon apunta al mismo lado (ACUERDO), solo al otro (CONTRA) o cuando esta apagada (SIN). Hacia adelante y contra 16 calendarios corridos."""
import pandas as pd,numpy as np
d=pd.read_pickle('../equipo/patas.pkl'); B=pd.read_pickle('bloques.pkl'); d=d[(d.regla!='REFUGIO_TRAS_SALTO_VIX')&d.m.isin(B)].copy(); d['y']=d.g-d.c; KS=[int(k) for k in np.random.default_rng(11).choice(np.arange(7,330),16,replace=False)]
D=np.unique(d.ses); a=D//10000; di=np.searchsorted(D,d.ses); RG=sorted(d.regla.unique()); razon=list(dict.fromkeys(b for m in B for b in B[m]))
def senal(k):
    o=np.zeros((len(d),len(razon)),'int8'); m=d.m.to_numpy(); s=d.ses.to_numpy()
    for q in np.unique(m):
        x=B[q].reindex(columns=razon,fill_value=0); i=np.where(m==q)[0]; j=np.searchsorted(x.index.to_numpy(),s[i]); o[i]=np.roll(x.to_numpy(),k,0)[np.clip(j,0,len(x)-1)]
    return o*np.sign(d.lado.to_numpy())[:,None].astype('int8')
y=d.y.to_numpy(); rg=np.searchsorted(RG,d.regla)
def tabla(k):       # dia x (regla, razon, modo)
    S=senal(k); o=np.zeros((len(D),len(RG),len(razon),2),'f4'); 
    for j,v in enumerate((1,-1)): 
        for b in range(len(razon)): i=S[:,b]==v; np.add.at(o[:,:,b,j],(di[i],rg[i]),y[i])
    return o
base=np.zeros((len(D),len(RG)),'f4'); np.add.at(base,(di,rg),y)
def t_(q): n=(q!=0).sum(0); m=q.sum(0)/np.maximum(n,1); v=np.sqrt(np.maximum((q**2).sum(0)/np.maximum(n,1)-m*m,1e-9)); return n,m,v,np.where(n>=40,m/v*np.sqrt(np.maximum(n,1)),0)
sh=lambda x:x.mean()/x.std()*252**.5 if x.std()>0 else 0
def adelante(o,top):
    Q=np.concatenate([o.reshape(len(D),-1),base],1) ; r=np.zeros(len(D))
    for Y in range(2016,2027):
        h=a<Y; b=a==Y; n,m,v,t=t_(Q[h]); w=np.argsort(-t)[:top]; w=w[t[w]>1.]; r[b]=(Q[b][:,w]/v[w]).sum(1)/top
    return r
O=tabla(0); PL=[tabla(k) for k in KS]; n,m,v,t=t_(O); Z=np.array([(p.sum(0)/np.maximum((p!=0).sum(0),1)) for p in PL]); z=(m-Z.mean(0))/Z.std(0); ok=n>=60; print('cruces',int(ok.sum()),'t>2',int((t[ok]>2).sum()),'placebo',np.mean([(t_(p)[3][(p!=0).sum(0)>=60]>2).sum() for p in PL]),'| t>3',int((t[ok]>3).sum()),'placebo',np.mean([(t_(p)[3][(p!=0).sum(0)>=60]>3).sum() for p in PL]),'| z>2',int((z[ok]>2).sum()),'esp',round(.023*ok.sum()))
N=D>=20160101
for top in(10,30,80): p=[sh(adelante(x,top)[N]) for x in PL]; r=adelante(O,top); print('mejores',top,'Sharpe %+.2f 2021+ %+.2f | placebo %+.2f max %+.2f'%(sh(r[N]),sh(r[D>=20210101]),np.mean(p),np.max(p)))
R=[(RG[i],razon[b],('ACUERDO','CONTRA')[j],n[i,b,j],m[i,b,j],t[i,b,j],z[i,b,j],t_(base[:,i:i+1])[3][0],t_(O[a>=2020][:,i,b,j][:,None])[3][0]) for i,b,j in zip(*np.where(ok))]; r=pd.DataFrame(R,columns='regla razon modo dias neto t z t_regla t20'.split()); r.to_pickle('cruces.pkl'); pd.set_option('display.width',220)
print(r[~r.regla.str.contains('FS_[TRZ]$')].sort_values('t',ascending=False).round(2).head(25).to_string(index=False))
g=r.assign(gr=r.razon.str[:3]).groupby(['modo','gr']).z.agg(['mean','size']); print(g.round(2).T.to_string())
