"""Precio cada 30 minutos (18:00 = 0 ... 47 = 17:30) por sesion: cierre del minuto anterior al nodo y apertura 5 minutos despues (entrada)."""
import sys,numpy as np,pandas as pd; G='E:/EdgeLab-turnos/flujo_20261222/cien/m1/'; q={}
for m in sys.argv[2:]:
    A=np.load(G+m+'.npy',mmap_mode='r'); s=np.load(G+m+'_ses.npy'); n=A.shape[1]; C=pd.DataFrame(A[:,:,3]).ffill(axis=1).to_numpy(); O=pd.DataFrame(A[:,:,0]).bfill(axis=1,limit=30).to_numpy(); j=np.arange(48)*30; j=j[j<n]
    c=np.c_[O[:,5],C[:,j[1:]-1]]; e=O[:,np.minimum(j+1,n-1)]; e[:,0]=O[:,5]; q[m]=dict(ses=s,c=c.astype('f8'),e=e.astype('f8')); print(m,c.shape,flush=True)
pd.to_pickle(q,f'n{sys.argv[1]}.pkl')
