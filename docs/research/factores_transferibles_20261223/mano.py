"""Las 24 propuestas a mano, con factores, para que la matriz tambien las itere."""
from p1 import *; from factores import fac
if __name__=='__main__':
    L=[]
    for k,(por,mk,f,fam_) in F.items():
        o=junta(filas(mk,f,())); o['regla']='P_'+k; L.append(o)
    d=pd.concat(L,ignore_index=True); d['ent']=d.e; d['ex']=d.ex.astype(bool); X=pd.concat([fac(d[d.m==i],i) for i in d.m.unique()]).sort_index(); pd.concat([d[['regla','m','ses','g','c','lado','e','ent','s','ex']],X],axis=1).to_pickle(AQ+'/mano.pkl'); print(len(d))
