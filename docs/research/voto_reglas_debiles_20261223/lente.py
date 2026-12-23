"""El voto como filtro de entrada de modulos que ya operan (NQ, NY). Solo DESC; examen = meses que no eligieron las reglas."""
import pickle,sys,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.forja.datos import particion; from edgelab.holdout import a5_bloque
z=next(o for o in (pickle.load(open(f'voto_{w}.pkl','rb')) for w in range(3)) if 'NQ' in o)['NQ']; I={int(s):i for i,s in enumerate(z['ses'])}; L=[]
for k in 'A1 A20 C E F N O P Q R S T V W Z'.split():
    x=pickle.load(open(f'E:/EdgeLab-turnos/modulos/{k}.pkl','rb')); x=x[x.fecha.map(lambda f:a5_bloque(int(f))=='DESC')]; t=pd.to_datetime(x.entry_time_utc).dt.tz_localize('UTC').dt.tz_convert('America/New_York'); b=(t.dt.hour*60+t.dt.minute-570)//5; ok=(b>=1)&(b<78)&x.fecha.isin(I); x,b=x[ok],b[ok]
    if len(x)<40: continue
    i=x.fecha.astype(int).map(I).to_numpy(); r=dict(mod=k,d=x.fecha.astype(int).to_numpy(),lado=x.side.to_numpy(),neto=x.neto.to_numpy(),bruto=x.bruto.to_numpy())
    for n in('real','falso'):
        for j,u in enumerate((3,3.5,4)): H=z['H'][n][j]; e=np.sqrt(np.nanmean(H[z['parte']==1]**2)); r[f'{n}{u}']=H[i,b.to_numpy()]/e*x.side.to_numpy()
    y=pd.DataFrame(r); y['nz']=y.neto/y.neto.std(); y['parte']=particion(y.d.to_numpy()); L.append(y)
D=pd.concat(L); print('ops',D.groupby(['parte','mod']).size().unstack().to_string())
def f(y,c,u):
    a,b=y[y[c]>=u],y[y[c]<=-u]; o=[]
    for q in(a,b): s=q.groupby(q.d).nz.sum(); o+=[len(q),round(q.nz.mean(),3),round(s.mean()/s.std()*len(s)**.5,2) if len(s)>5 else None]
    v=(np.sign(y[c])*(y[c].abs()>=u)*y.nz).groupby(y.d).sum(); return o+['dif t',round(v.mean()/v.std()*len(v)**.5,2)]
for p,n in((1,'taller'),(2,'EXAMEN')):
    y=D[D.parte==p]; print(n,'todas',len(y),round(y.nz.mean(),3))
    for c in('real3','real3.5','real4','falso3','falso3.5','falso4'):
        for u in(.5,1.): print('  ',c,u,'a favor [n, neto en desvios, t] / en contra',f(y,c,u))
y=D[D.parte==2]; print(y.assign(q=np.where(y['real3']>=.5,'favor',np.where(y['real3']<=-.5,'contra','nada'))).groupby(['mod','q']).nz.agg(['size','mean']).unstack().round(2).to_string())
