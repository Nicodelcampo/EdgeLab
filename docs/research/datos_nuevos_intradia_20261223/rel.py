"""Valor relativo intradia de dos patas con los datos nuevos: brecha = suma de retornos de A - beta x B desde la apertura, medida contra su desvio habitual.
Entra cuando la brecha pasa z0 (contra: vuelve; a favor: sigue), sale al cruzar z1, por tiempo o al cierre. Costo de las DOS patas. beta y desvio: solo 60 dias previos."""
import os,sys; from ideas import *; from ideas import AQ
PA=[('DEUIDXEUR','FRAIDXEUR'),('DEUIDXEUR','EUSIDXEUR'),('FRAIDXEUR','EUSIDXEUR'),('NLDIDXEUR','EUSIDXEUR'),('ESPIDXEUR','EUSIDXEUR'),('CHEIDXCHF','EUSIDXEUR'),('GBRIDXGBP','DEUIDXEUR'),('GBRIDXGBP','FRAIDXEUR'),('BRENTCMDUSD','LIGHTCMDUSD'),('DIESELCMDUSD','LIGHTCMDUSD'),('DIESELCMDUSD','BRENTCMDUSD'),('XAUUSD','XAGUSD'),('XPTCMDUSD','XAUUSD'),('XPTCMDUSD','XPDCMDUSD'),('COPPERCMDUSD','XAGUSD'),('BUNDTREUR','UKGILTTRGBP'),('BUNDTREUR','USTBONDTRUSD'),('USA500IDXUSD','USATECHIDXUSD'),('DEUIDXEUR','USA500IDXUSD'),('EURUSD','GBPUSD'),('AUDUSD','NZDUSD'),('EURJPY','GBPJPY'),('AUDJPY','USA500IDXUSD'),('EURUSD','USDCHF'),('USDCAD','LIGHTCMDUSD'),('DOLLARIDXUSD','EURUSD'),('XAUUSD','USDJPY'),('JPNIDXJPY','USA500IDXUSD')]
@nb.njit(cache=True)
def opera(Z,Pa,Pb,be,ok,z0,z1,sen,tmax,paso):       # Z brecha normalizada; retorno de la cartera en unidades de precio relativo
    o=[]
    for d in range(Z.shape[0]):
        if not ok[d]: continue
        pos=0; j=0
        for k in range(30,Z.shape[1]-2,paso):
            z=Z[d,k]
            if z!=z: continue
            if pos==0 and abs(z)>z0 and k<Z.shape[1]-32: pos=-sen*(1 if z>0 else -1); j=k; lado=1 if z>0 else -1
            elif pos!=0 and ((sen>0 and lado*z<z1) or (sen<0 and lado*z<z0*.5) or k-j>=tmax or k>=Z.shape[1]-2-paso):
                a=np.log(Pa[d,k+1]/Pa[d,j+1])-be[d]*np.log(Pb[d,k+1]/Pb[d,j+1]); o.append((d,pos*a,j,k)); pos=0
    return o
def par(a,b):
    X,Y=D(a),D(b); s=np.intersect1d(X.ses,Y.ses); ia,ib=np.searchsorted(X.ses,s),np.searchsorted(Y.ses,s); q=pd.to_datetime(s.astype(str)); i0=max(X.ini,Y.ini,t('0200') if a!='JPNIDXJPY' else t('1905')); i1=min(X.fin,Y.fin,t('1555'))
    Pa,Pb=X.P[ia,i0:i1+1],Y.P[ib,i0:i1+1]; ra,rb=[np.diff(np.log(P[:,::15]),axis=1) for P in(Pa,Pb)]
    cab,cbb=pd.Series((ra*rb).sum(1)),pd.Series((rb*rb).sum(1)); be=(cab.rolling(60,min_periods=30).sum()/cbb.rolling(60,min_periods=30).sum()).shift(1).to_numpy()
    H=np.log(Pa/Pa[:,:1])-be[:,None]*np.log(Pb/Pb[:,:1]); g=H[:,::15]; sd_=pd.DataFrame(g).pow(2).rolling(60,min_periods=30).mean().shift(1).pow(.5).to_numpy(); sdm=np.repeat(sd_,15,axis=1)[:,:H.shape[1]]; Z=H/np.maximum(sdm,1e-9)
    ok=holdout.mascara_a5_desc(s)&np.isfinite(be); spa=X.sp[ia][:,i0//15:],; ca=1.25*X.sp[ia]/X.P[ia,:1]+.00006; cb_=1.25*Y.sp[ib]/Y.P[ib,:1]+.00006; tot=pd.Series(np.abs(H[:,-1])).rolling(60,min_periods=30).mean().shift(1).to_numpy()
    return s,Z,Pa,Pb,be,ok,ca,cb_,i0,tot
VAR=[(z0,z1,sen,tm) for z0 in(1.5,2.,2.5) for z1,tm in((.5,120),(0.,400)) for sen in(1,-1)]
if __name__=='__main__':
    o={}
    for a,b in PA[int(sys.argv[1])::int(sys.argv[2])]:
        s,Z,Pa,Pb,be,ok,ca,cb_,i0,tot=par(a,b); f=np.isfinite(tot)&(tot>0)
        for v in VAR:
            q=opera(Z,Pa,Pb,np.nan_to_num(be),ok&f,*v,5)
            if len(q)<30: continue
            q=np.array(q); d=q[:,0].astype(int); j=np.clip((q[:,2].astype(int)+i0)//15,0,91); c=ca[d,j]+np.abs(be[d])*cb_[d,j]; k=np.isfinite(c); o[(a,b)+v]=pd.DataFrame(dict(s=s[d],g=q[:,1]/tot[d],c=c/tot[d],dur=q[:,3]-q[:,2]))[k]
        print(a,b,'beta %.2f'%np.nanmedian(be),end=' | ',flush=True)
    pd.to_pickle(o,f'{AQ}/rel_{sys.argv[1]}.pkl')
