from base import *
N,X=[],[]
for s in SY:
    M=cargar(s); u=atr(M); ok=~M.empalme; c=S.c2_vz(M); on=c['activa']; va=c['valida']
    p1=M.primera(M.O,565,5)
    for h,nm in ((-355,'18:05'),(-240,'20:00'),(180,'03:00')):
        p0=M.primera(M.O,h,10); lo,_=None,None
        W=M.L[:,M.col(h):M.col(565)]; mn=np.nanmin(np.where(np.isfinite(W),W,np.inf),1)
        for st in (None,1.5):
            sal=p1 if st is None else np.where(mn<=p0-st*u,p0-st*u,p1)
            b=(sal/p0-1)*1e4; q=va&np.isfinite(b)&np.isfinite(u)
            N.append(pd.DataFrame(dict(f=M.ses[q],s=s,v=f'{nm} stop {st}',on=on[q],bruto=b[q],neto=(b-fr(s)/p0*1e4)[q])))
    H,L=M.H[:,M.col(570):M.col(960)],M.L[:,M.col(570):M.col(960)]; hay=np.isfinite(H).sum(1)>300
    hh=np.where(np.isfinite(H),H,-np.inf).argmax(1)+570; ll=np.where(np.isfinite(L),L,np.inf).argmin(1)+570
    ib=np.where(hay,S._ibs(M,'ultima'),np.nan); pi,ph,pl=M.previo(ib),M.previo(np.where(hay,hh,np.nan)),M.previo(np.where(hay,ll,np.nan))
    a,z=M.primera(M.O,570,5),M.primera(M.O,955,5); r=(z/a-1)*1e4; co=fr(s)/a*1e4
    for nm,q,lado in (('min temprano (vende)',(pi<.3)&(pl<900),-1),('min tardio (compra)',(pi<.3)&(pl>=900),1),('max temprano (compra)',(pi>.7)&(ph<900),1),('max tardio (vende)',(pi>.7)&(ph>=900),-1)):
        q=q&np.isfinite(r); X.append(pd.DataFrame(dict(f=M.ses[q],s=s,v=nm,bruto=lado*r[q],neto=lado*r[q]-co[q])))
    q=np.isfinite(r); X.append(pd.DataFrame(dict(f=M.ses[q],s=s,v='CONTROL siempre largo',bruto=r[q],neto=r[q]-co[q]))); del M
N,X=pd.concat(N),pd.concat(X); N.to_pickle('noche.pkl'); X.to_pickle('extremo.pkl')
print('== NOCHE')
for v,d in N.groupby('v',sort=False): print(v,'ON  ',fila(d[d.on])); print(v,'TODA',fila(d))
print('== EXTREMO')
for v,d in X.groupby('v',sort=False): print(v,fila(d))
k=X[~X.v.str.startswith('CONTROL')]; print('COMPUESTA',fila(k))
for s in SY: print(s,fila(k[k.s==s]))
