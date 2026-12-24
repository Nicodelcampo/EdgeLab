"""Tabla conjunta cada 30 min (02:00-14:00 NY): retornos de los 35 mercados a 15, 60 y 240 min y ayer, y puntas propias. Decide con lo cerrado en el minuto h; ejecuta en h+1."""
from ideas import *; from ideas import AQ
H=np.arange(t('0200'),t('1400')+1,30); LI=[m for m in TODOS if m!='COTTONCMDUSX']
OB=['XAUUSD','EURUSD','GBPUSD','USDJPY','EURJPY','GBPJPY','AUDJPY','AUDUSD','USDCHF','DEUIDXEUR','FRAIDXEUR','GBRIDXGBP','JPNIDXJPY','USA500IDXUSD','USATECHIDXUSD','LIGHTCMDUSD','BRENTCMDUSD','XAGUSD']
B=Dk('EURUSD').ses; F=[]; N=[]; Y={}; C={}
def al(X,V):
    p=np.clip(np.searchsorted(X.ses,B),0,X.n-1); ok=X.ses[p]==B; V=np.asarray(V,float)[p]; V[~ok]=np.nan; return V
def nz(v):
    d=pd.DataFrame(v); r=d.shift(1).rolling(60,min_periods=20); return ((d-r.mean())/r.std()).to_numpy()
for m in LI:
    X=Dk(m); at_=X.atr[:,None]; P=X.P
    for k in(15,60,240): F.append(al(X,(P[:,H]-P[:,np.maximum(H-k,0)])/at_)); N.append(f'{m}|{k}')
    F.append(np.repeat(al(X,X.prev(X.r))[:,None],len(H),1)); N.append(f'{m}|ayer')
    if m not in OB: continue
    for h in(60,120): Y[(m,h)]=al(X,(P[:,np.minimum(H+1+h,X.fin)]-P[:,H+1])/at_)
    C[m]=al(X,np.stack([(1.25*X.sp[:,min((q+1)//15,91)]+.00006*P[:,0])/X.atr for q in H],1))
    if m not in VO: continue
    cb_=np.nancumsum(X.G[:,:,5],1); cs=np.nancumsum(X.G[:,:,6],1); b=cb_[:,H-1]-cb_[:,H-31]; s=cs[:,H-1]-cs[:,H-31]; mv=np.clip((P[:,H]-P[:,H-30])/at_,-1,1)
    des_=nz((b-s)/np.maximum(b+s,1e-9)); act=nz(np.log1p(b+s)); spr=nz(np.stack([np.nanmean(X.G[:,q-30:q,4],1) for q in H],1))
    for n,v in(('desb',des_),('actxmov',act*mv),('sprxmov',spr*mv)): F.append(al(X,v)); N.append(f'{m}|{n}')
F=np.clip(np.nan_to_num(np.stack(F,2)),-5,5).astype('float32'); pd.to_pickle(dict(F=F,N=N,Y=Y,C=C,ses=B,H=H,OB=OB),f'{AQ}/rasgos.pkl'); print(F.shape)
