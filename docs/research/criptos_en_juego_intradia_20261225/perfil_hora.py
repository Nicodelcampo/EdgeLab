import sys; sys.path.insert(0,'/home/user/EdgeLab/docs/research/criptos_en_juego_intradia_20261225')
from base import *
from medir_familias import quintiles
R=[]
for b in bloques({'ELEGIR'}):
    fin=((b.dia+3)%7)>=5
    A={h:adelante(b,h)[0] for h in (4,16,32)}
    uni=b.rk<=100
    for lb in (4,8,16):
        r=atras(b,lb)
        for hh in range(24):
            i=np.flatnonzero((b.hora==hh)&(b.g=='ELEGIR')); i=i[i+32<b.N]
            for q in (.2,.05):
                s=-quintiles(r[i],uni[i],q)
                for h,a in A.items():
                    x=np.nan_to_num(a[i])*s; n=(s!=0).sum(1)
                    ok=n>0
                    R.append(pd.DataFrame(dict(lb=lb//4,hh=hh,q=q,h=h//4,d=b.dia[i][ok],f=fin[i][ok],x=1e4*x.sum(1)[ok]/n[ok])))
q=pd.concat(R); q.to_pickle(TMP/'rev.pkl')
def tt(v): return v.mean()/(v.std()/len(v)**.5)
for f in (True,False):
  for qq in (.2,.05):
    w=q[(q.f==f)&(q.q==qq)]
    m=w.groupby(['hh','lb','h']).x.agg(['mean',tt]).unstack(['lb','h'])
    print('finde' if f else 'semana','cola',qq); print(m['mean'].round(0).astype(int).to_string() if qq==.05 or f else ''); 
    print((m['tt'][[(2,4),(2,8),(1,8),(4,8)]]).round(1).T.to_string())
