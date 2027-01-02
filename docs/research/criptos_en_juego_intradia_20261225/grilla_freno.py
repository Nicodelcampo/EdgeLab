import sys; sys.path.insert(0,'/home/user/EdgeLab/docs/research/criptos_en_juego_intradia_20261225')
from con_stop import *
bl=list(bloques({'ELEGIR'})); di=dias_de({'ELEGIR'}); R=[]
for u in (1.5,2,2.5):
    q=operaciones(['ELEGIR'],2,16,u,32,bl=bl)
    R.append(dict(u=u,v='sin freno',**ficha2(q,di)))
    for k in (.5,.75,1,1.5,2): R.append(dict(u=u,v=f'freno {k}d',**ficha2(frenar(q,bl,k=k),di)))
    for p in (.05,.1): R.append(dict(u=u,v=f'freno {p}',**ficha2(frenar(q,bl,pct=p),di)))
    if u==2:
        for o in (.5,1): R.append(dict(u=u,v=f'freno 1d obj {o}',**ficha2(frenar(q,bl,k=1,obj=o),di)))
R=pd.DataFrame(R); R.to_csv(AQUI/'FRENO_ELEGIR.csv',index=False,float_format='%.3f')
pd.set_option('display.width',250); print(R.round(2).to_string(index=False))
