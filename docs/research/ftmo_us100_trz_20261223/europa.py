"""Senal noche arriba/dia abajo en la canasta de EE.UU.; se compra Europa. Hora de entrada, salida, tenencia, mercado, y que agrega contra comprar EE.UU. el mismo dia."""
import io,contextlib,sys; sys.argv=['x']
src=open('masops.py',encoding='utf8').read().split('V_={')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
def met(M): m=np.zeros(len(U)); k=np.isfinite(M).any(0); z=np.where(k,np.nansum(M,0),0); np.add.at(m,IU[DES],z[DES]); return m
q=lambda m:m.mean()/(m.std(ddof=1)+1e-9)*12**.5
MK=['D_DEUIDXEUR','D_FRAIDXEUR','D_GBRIDXGBP']; print('Europa disponible',EU)
SWB=dict(D_DEUIDXEUR=2.0,D_FRAIDXEUR=2.0,D_GBRIDXGBP=-3.0,ES=2.2,NQ=2.3,YM=2.5,RTY=2.0)
def pr(m,j,ent):
    z=ND[m]; i=np.searchsorted(FE,z['ses']); ok=(i<N)&(FE[np.minimum(i,N-1)]==z['ses']); r=np.full(N,np.nan); r[i[ok]]=z['e' if ent else 'c'][ok][:,j]; x=X[m]; return r-(x.e.fin.to_numpy(float)-x.fin)
def ret(m,je,js,k):
    """compra en el nodo je de la sesion siguiente, vende en el nodo js de la sesion siguiente+k-1"""
    a=np.r_[pr(m,je,1)[1:],np.nan]; b=pr(m,js,0); b=np.r_[b[k:],np.full(k,np.nan)]; i=MS.index(m); r=(b-a)/ATf[i]-KO[i]/ATf[i]; d=np.zeros(N,bool); d[:-k]=DES[k:]; r[~(d&DES)]=np.nan; r[~OK[i]]=np.nan; return r
H={0:'18:05',16:'02:00',18:'03:00',20:'04:00',31:'09:30'}; S={35:'11:30',44:'16:00'}
sg=lambda u:((mn>u)&(md<-u),~(mn>u)&(md<-u)); R=[]
def fl(E,Ec,f,pl=30):
    a=lambda E:met(np.where(E,f,np.nan)); m=a(E); p=[q(a(np.roll(mn>.3,int(k))&(md<-.3))) for k in rg.integers(60,N-60,pl)]; k=E&np.isfinite(f).any(0); z=np.where(E,f,np.nan)
    return dict(dias=k.sum()/len(U),neto=np.nanmean(z),ctl=np.nanmean(np.where(Ec,f,np.nan)),Sh=q(m),Sh18=q(m[R18]),ta=t(m[ET]),ex=t(m[~ET]),p=np.mean(np.array(p)>=q(m)))
A,Ac=sg(.3)
for je in H:
    for js in S:
        for k in(1,2,3,4):
            if k==1 and js<=je: continue
            f=np.array([ret(m,je,js,k) for m in MK])/len(MK); R.append(dict(entra=H[je],sale=S[js],ses=k,**fl(A,Ac,f)))
D=pd.DataFrame(R); D[['neto','ctl']]*=len(MK); print('canasta de 3, senal .3/.3, riesgo repartido'); print(D.round(2).to_string(index=False))
print('\npor mercado, 18:05/03:00, 2 y 3 sesiones, salida 16:00')
for m in EU:
    if m not in ND: print('sin nodos',m); continue
    for je in(0,18):
        for k in(2,3): f=ret(m,je,44,k)[None]; print(f'{m:14s} {H[je]} {k}',{a:round(float(b),2) for a,b in fl(A,Ac,f).items()},'swap ATR',round(SWB.get(m,2)*1e-4*np.nanmedian(X[m].px/X[m].atr)*k*1.4,3))
print('\nagrega algo a EE.UU.? misma senal, 2 ses, 18:05-16:00'); u=np.nanmean([ret(m,0,44,2) for m in['ES','NQ','YM','RTY']],0); e_=np.nanmean([ret(m,0,44,2) for m in MK],0); k=A&np.isfinite(u)&np.isfinite(e_); print('n',k.sum(),'corr por operacion',np.corrcoef(u[k],e_[k])[0,1].round(2))
for w in(0,.25,.5,.75,1): z=np.where(k,(1-w)*u+w*e_,np.nan)[None]; m=met(z); print('peso Europa',w,'Sh',q(m).round(2),'18+',q(m[R18]).round(2),'t',t(m[ET]).round(1),t(m[~ET]).round(1))
rs=e_-u; print('Europa menos EE.UU. neto',np.nanmean(rs[k]).round(3)); b=np.polyfit(u[k],e_[k],1); print('Europa ajustada por EE.UU.: alfa',b[1].round(3),'beta',b[0].round(2))
print('\npor anio (2 ses, canasta Europa)',pd.Series(e_[k]).groupby(FE[k]//10000).agg(['count','mean']).round(2).T.to_string())
de=np.nanmean([di[MS.index(m)] for m in MK],0); ne=np.nanmean([no[MS.index(m)] for m in MK],0)
for n,c in {'Europa tambien cayo en el dia':de<-.2,'Europa no cayo':de>=-.2,'noche de Europa arriba':ne>.1,'noche de Europa no':ne<=.1,'miedo (VIX +10%)':np.nan_to_num(vx/mov(vx,10))>=1.1,'sin miedo':np.nan_to_num(vx/mov(vx,10))<1.1}.items(): z=np.where(k&c,e_,np.nan)[None]; print(f'{n:32s} ops {np.isfinite(z).sum():3d} neto {np.nanmean(z):.2f} mitades {t(met(z)[ET]):.1f} {t(met(z)[~ET]):.1f}')
