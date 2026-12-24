"""Junta operaciones del generador con el lugar de cada factor dentro de su regla (distribucion del taller)."""
from vara import *; import glob; from stats import FN,MES
def go():
    fs=sorted(glob.glob(AQ+'/gen_*.pkl')); D=[]; RR=[[],[],[],[]]
    for f in fs:
        d=pd.read_pickle(f); Q=pd.read_pickle(f.replace('gen_','genp_')); row=pd.Categorical(d.regla+'|'+d.m); c=row.codes.astype(int); od=np.argsort(c,kind='stable'); ct=np.searchsorted(c[od],np.arange(len(row.categories)+1)); ta=~d.ex.to_numpy(bool)
        for h,src in enumerate([d]+[Q[r] for r in Q]):
            V=src[FN].to_numpy('float32'); O=np.zeros_like(V)
            for r in range(len(ct)-1):
                ix=od[ct[r]:ct[r+1]]; 
                for j in range(V.shape[1]):
                    x=V[ix,j]; s=np.sort(x[ta[ix]&np.isfinite(x)])
                    if len(s)>=60: O[ix,j]=np.where(np.isfinite(x),(np.searchsorted(s,x,'left')+np.searchsorted(s,x,'right'))/2/len(s)-.5,0)
            RR[h].append(O)
        D.append(d[['regla','m','ses','g','c','lado','e','s','mfe','mae','ex']].assign(fila=d.regla+'|'+d.m))
    pd.concat(D,ignore_index=True).to_pickle(AQ+'/O.pkl'); [np.save(f'{AQ}/R{h}.npy',np.concatenate(q)) for h,q in enumerate(RR)]
if __name__=='__main__': go()
