from cartera import *; import cartera
B=X.copy(); rng=np.random.default_rng(5); o={m:[] for m in('contraida+corr','fijo')}
for k in range(12):
    Z=B.copy()
    for c in Z: v=Z[c].to_numpy(copy=True); nz=np.isfinite(v)&(v!=0); v[nz]*=rng.choice([-1,1],nz.sum()); Z[c]=v
    cartera.X=Z
    for m in o: o[m].append(sh(wf(m,None if m!='fijo' else ['FS_T','FS_R','FS_Z'])))
print('signo al azar, sin costo:',{m:(np.round(np.mean(v),2),np.round(np.max(v),2)) for m,v in o.items()}); cartera.X=B
for q in(['FS_T','FS_R','FS_Z'],[c for c in X if c not in('FS_T','FS_R','FS_Z')]): y=wf('contraida+corr',q); print(q[:3],len(q),'Sharpe',round(sh(y),2),'2023+',round(sh(y[y.index>20230000]),2))
