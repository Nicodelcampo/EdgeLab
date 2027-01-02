import sys; sys.path.insert(0,'/home/user/EdgeLab/docs/research/criptos_en_juego_intradia_20261225')
from con_stop import *
bl=list(bloques({'ELEGIR'})); di=dias_de({'ELEGIR'}); R=[]
for hh,lb,u,h in ((2,16,2,32),(2,16,1.5,32),(2,16,1,32),(1,16,2,32),(2,8,2,32),(1,8,2,32),(3,16,2,32),(2,16,2,48),(2,16,2.5,32)):
    q=operaciones(['ELEGIR'],hh,lb,u,h,bl=bl); R.append(dict(v=(hh,lb//4,u,h//4),st='no',**ficha3(q,recorrido(q),di)))
    for k in (1,2): 
        z=frenar(q,bl,k=k,h=h); R.append(dict(v=(hh,lb//4,u,h//4),st=k,**ficha3(z,recorrido(z),di)))
q=operaciones(['ELEGIR'],2,16,2,32,bl=bl); sb=recorrido(q); print('sb',pd.Series(sb).quantile([.1,.5,.9]).round(3).tolist())
k=q.rv>=2.5; R.append(dict(v='rv>=2.5',st='no',**ficha3(q[k].reset_index(drop=True),sb[k],di)))
R=pd.DataFrame(R); R.to_csv(AQUI/'VOLATILIDAD_ELEGIR.csv',index=False,float_format='%.3f')
pd.set_option('display.width',250); print(R.round(2).to_string(index=False))
