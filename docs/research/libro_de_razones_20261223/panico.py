"""Regla unica: cuantas razones de caida (0-10) x cuantas de miedo (0-5). Sin elegir parejas."""
from mide import *
MI=['VOL curva invertida V','VOL VIX lejos de su media V','VOL VVIX en panico N','VOL prima paga V','VOL cierre del VIX en maximo N']
CL['IND5']=['ES','NQ','YM','RTY','EMD']; pd.set_option('display.width',230)
def tt(v): return v.mean()/v.std()*len(v)**.5 if len(v)>15 and v.std()>0 else np.nan
D,bl,S,Y,ok=clase('IND'); _,_,_,Yb,_=clase('IND','g'); a=D//10000; ca=(S[:,:,[i for i,b in enumerate(bl) if b[:3]=='REV']]>0).sum(2); mi=(S[:,:,[bl.index(x) for x in MI]]>0).sum(2)
def mide(q,j,KP=KS[:20],Y=Y,Yb=Yb,ok=ok):
    f=lambda q,Y:(q*Y[:,:,j,0]).sum(0); q0=q&ok; act=q0.any(0); n=q0.sum(); p=f(q0,Y); br=f(q0,Yb).sum()/n; z=[]
    for k in KP: r=np.roll(q,k,1)&ok; z.append(f(r,Yb).sum()/max(r.sum(),1))
    return dict(dias=int(act.sum()),ops=int(n),bruto=br,neto=p.sum()/n,t=tt(p[act]),z=(br-np.mean(z))/np.std(z),t_12_18=tt(p[act&(a>=2012)&(a<2019)]),t19=tt(p[act&(a>=2019)]),t22=tt(p[act&(a>=2022)]))
if __name__=='__main__':
    R=[]
    for f in('noche','sesion','lim_noche','dia','sesion_objetivo'):
        j=FO.index(f)
        for nom,q in {'caida>=1 sin miedo':(ca>=1)&(mi==0),'caida>=3 sin miedo':(ca>=3)&(mi==0),'miedo>=1 sin caida':(ca==0)&(mi>=1),'miedo>=2 sin caida':(ca==0)&(mi>=2),**{f'caida>={c} miedo>={v}':(ca>=c)&(mi>=v) for c in(1,2,3,4,5) for v in(1,2,3)}}.items():
            if (q&ok).any(0).sum()>=30: R.append(dict(forma=f,regla=nom,**mide(q,j)))
    r=pd.DataFrame(R); print(r.round(3).to_string(index=False))
    q=(ca>=2)&(mi>=1); 
    for f in('noche','sesion'):
        j=FO.index(f); print(f,'por mercado',{m:(round(float((q&ok)[i].sum()/len(np.unique(D[ok[i]]//100))),1),round(float((Y[i,:,j,0]*(q&ok)[i]).sum()/(q&ok)[i].sum()),3),round(tt(Y[i,(q&ok)[i],j,0]),1)) for i,m in enumerate(CL['IND'])}); p=((q&ok)*Y[:,:,j,0]).sum(0); print('  suma ATR por anio',{int(y):round(float(p[a==y].sum()),1) for y in np.unique(a)})
    for c in('EUR','JAP'):
        D2,b2,S2,Y2,o2=clase(c); _,_,_,G2,_=clase(c,'g'); c2=(S2[:,:,[i for i,b in enumerate(b2) if b[:3]=='REV']]>0).sum(2); m2=(S2[:,:,[b2.index(x) for x in MI]]>0).sum(2); a=D2//10000
        for f in('noche','sesion','lim_noche','dia'): print(c,f,{k:round(float(v),3) for k,v in mide((c2>=2)&(m2>=1),FO.index(f),Y=Y2,Yb=G2,ok=o2).items()})
