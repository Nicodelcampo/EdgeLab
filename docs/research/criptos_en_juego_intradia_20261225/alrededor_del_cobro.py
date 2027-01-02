import sys; sys.path.insert(0,'/home/user/EdgeLab/docs/research/criptos_en_juego_intradia_20261225')
from base import *
out=[]
for b in bloques({'ELEGIR'}):
    uni=(b.rk<=100)
    lr=np.zeros_like(b.O); lr[:-1]=b.Of[1:]/b.O[:-1]-1
    m=np.nanmean(np.where(uni,lr,np.nan),1)[:,None]
    ab=np.nan_to_num(lr-m)
    nz=b.F!=0; prev=pd.DataFrame(np.where(nz,b.F,np.nan)).ffill().shift(1).values
    i,j=np.nonzero(nz&(b.rk<=150)&(np.abs(b.F)>=3e-4)); k=(i>=20)&(i<b.N-36)&(b.g[i]=='ELEGIR'); i,j=i[k],j[k]
    w=np.stack([ab[i+h,j] for h in range(-16,33)],1)
    out.append(pd.DataFrame(w,columns=range(-16,33)).assign(f=b.F[i,j],p=prev[i,j],d=b.dia[i]))
q=pd.concat(out); q.to_pickle(TMP/'ev.pkl')
pd.set_option('display.width',250)
def fila(n,k):
    x=q[k]; c=x[list(range(-16,33))].mean()*1e4
    return dict(n=n,ev=len(x),dias=x.d.nunique(),fund=-x.f.mean()*1e4,**{'-4a-2h':c[-16:-9].sum() if 0 else c.loc[-16:-9].sum(),'-2a-1h':c.loc[-8:-5].sum(),'-60a-15m':c.loc[-4:-2].sum(),'-15a0':c.loc[-1],'0a15':c.loc[0],'15a30':c.loc[1],'30a60':c.loc[2:3].sum(),'1a2h':c.loc[4:7].sum(),'2a4h':c.loc[8:15].sum(),'4a8h':c.loc[16:31].sum()})
R=[]
for y,k in (('todo',True),('<=22',q.d<19358),('23+',q.d>=19358)):
    for lo,hi in ((-1,-15e-4),(-15e-4,-8e-4),(-8e-4,-3e-4),(3e-4,8e-4),(8e-4,1)):
        R.append(fila(f'{y} f[{lo*1e4:.0f},{hi*1e4:.0f}]',k&(q.f>lo)&(q.f<=hi) if lo<0 else k&(q.f>=lo)&(q.f<hi)))
print(pd.DataFrame(R).round(1).to_string(index=False))
