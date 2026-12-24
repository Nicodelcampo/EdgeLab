from panico import *; import itertools
RV=[b for b in bl if b[:3]=='REV']; iR=[bl.index(b) for b in RV]; iM=[bl.index(b) for b in MI]; jS=FO.index('sesion'); jN=FO.index('noche'); m=ok.any(0)
def res(q,j=jS): p=((q&ok)*Y[:,:,j,0]).sum(0); u=(q&ok).any(0); n=(q&ok).sum(); return p,u,n
base=(ca>=3)&(mi>=2); p,u,n=res(base); print('base: dias',u.sum(),'por mes %.1f'%(u.sum()/len(np.unique(D[m]//100))),'neto/op %.3f t %.2f'%(p.sum()/n,tt(p[u])),'acierto dias %.2f'%(p[u]>0).mean(),'| sin 5 mejores dias t %.2f'%tt(np.sort(p[u])[:-5]),'| sin 10: %.2f'%tt(np.sort(p[u])[:-10]))
print('quitando una razon de caida:',{b[4:22]:round(tt(res(((S[:,:,[i for i in iR if i!=k]]>0).sum(2)>=3)&(mi>=2))[0][res(((S[:,:,[i for i in iR if i!=k]]>0).sum(2)>=3)&(mi>=2))[1]]),2) for k,b in zip(iR,RV)})
print('quitando una de miedo:',{b[4:22]:round(tt((lambda r:r[0][r[1]])(res((ca>=3)&((S[:,:,[i for i in iM if i!=k]]>0).sum(2)>=2)))),2) for k,b in zip(iM,MI)})
print('atrasando la senal (dias): ',{k:round(tt((lambda r:r[0][r[1]])(res(np.roll(base,k,1)))),2) for k in(-3,-2,1,2,3,4,5)})
prop=p[u].sum(); q=[]
for s in range(4000): pass
B0=np.zeros(3000); rng=np.random.default_rng(3); idx=np.where(m)[0]; al=((ok)*Y[:,:,jS,0]).sum(0)/np.maximum(ok.sum(0),1); real=(p/np.maximum((base&ok).sum(0),1))[u].mean(); print('al azar mismos dias por anio: p',np.mean([al[np.concatenate([rng.choice(idx[a[idx]==y],(u&(a==y)).sum(),replace=False) for y in np.unique(a[u])])].mean()>=real for _ in range(3000)]))
# cartera
d=pd.read_pickle('../equipo/patas.pkl'); d['y']=d.g-d.c; W=d.pivot_table(index='ses',columns='regla',values='y',aggfunc='sum').reindex(D).fillna(0); 
W['PANICO']=p/4; W['PANICO_noche']=res(base,jN)[0]/4; dosis=np.clip(ca-2,0,4)*np.clip(mi-1,0,3)*base/3.; W['PANICO_dosis']=((dosis*ok)*Y[:,:,jS,0]).sum(0)/4; W['IBS']=W[['IBS10_noche_y_dia','IBS20_noche_y_dia']].sum(1); k=m&(D>=20180101); W=W[k]; an=D[k]//10000
sh=lambda x:x.mean()/x.std()*252**.5
N=W/W.std(); T=N.FS_T+N.FS_R+N.FS_Z; T/=T.std(); print('desde 2018, dias DESC',len(W)); 
for c in('PANICO','PANICO_noche','PANICO_dosis','IBS','CREDITO'):
    x=N[c]; print(c,'Sharpe %.2f'%sh(x),'corr con TRZ %.2f'%np.corrcoef(x,T)[0,1],'| TRZ solo %.2f'%sh(T),{w:round(sh((1-w)*T+w*x),2) for w in(.15,.25,.35)},'| peor mes TRZ/combo',round(T.groupby(W.index//100).sum().min(),1),round((.75*T+.25*x).groupby(W.index//100).sum().min()/(.75*T+.25*x).std(),1),'| por anio',[round(sh(x[an==y]),1) for y in range(2018,2027)])
full=pd.Series(p/4,D)[m]; print('PANICO Sharpe toda la historia DESC %.2f'%sh(full),'2020+ %.2f'%sh(full[full.index>=20200101]))
o=pd.DataFrame(dict(ses=D,ES=(base&ok)[0])); print('ultimas señales DESC ES',o.ses[o.ES].tail(8).tolist())
