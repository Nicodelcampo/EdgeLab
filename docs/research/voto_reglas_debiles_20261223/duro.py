"""Control duro del filtro: mismas reglas reales, señales de otra sesion (12 giros). Por modulo y mitad."""
import pickle,sys,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.forja import conjunto as c; from edgelab.forja.datos import particion; from edgelab.holdout import a5_bloque
z=c.Mesa('E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas',solo=('NQ',)); x=z.Z['NQ']; ses=x.P.B.ses; I={int(s):i for i,s in enumerate(ses)}; IX={c.nombre(k):k for k in range(c.NC)}
R=[dict(q=w['q'],j=IX[w['cond']],s=w['s'],giro=0) for f in (1,2,3) for w in pickle.load(open(f'junta3_{f}.pkl','rb')) if w['t']>=3 and w['n']=='real']
L=[]
for k in 'A1 A20 C E F N P Q R S T V W'.split():
    y=pickle.load(open(f'E:/EdgeLab-turnos/modulos/{k}.pkl','rb')); y=y[y.fecha.map(lambda f:a5_bloque(int(f))=='DESC')]; t=pd.to_datetime(y.entry_time_utc).dt.tz_localize('UTC').dt.tz_convert('America/New_York'); b=(t.dt.hour*60+t.dt.minute-570)//5; ok=(b>=1)&(b<78)&y.fecha.isin(I); y,b=y[ok],b[ok]
    L.append(pd.DataFrame(dict(mod=k,d=y.fecha.astype(int).to_numpy(),i=y.fecha.astype(int).map(I).to_numpy(),b=b.to_numpy(),lado=y.side.to_numpy(),nz=(y.neto/y.neto.std()).to_numpy())))
D=pd.concat(L); D['p']=particion(D.d.to_numpy()); D['nm']=D.nz-D.groupby(['mod','p']).nz.transform('mean'); D=D[D.p>0]
def dif(H,m):
    v=H[D.i,D.b]*D.lado.to_numpy(); s=np.sign(v)*(np.abs(v)>=.5); o=[]
    for p in (1,2):
        q=(m&(D.p==p)).to_numpy(); u=pd.Series(s[q]*D.nm.to_numpy()[q]).groupby(D.d.to_numpy()[q]).sum(); o.append(round(float(u.mean()/u.std()*len(u)**.5),2))
    return o,s
todo=D['mod']!=''; H=c.voto(x,R); r0,s=dif(H,todo); D['v']=s; print('REAL t taller, examen',r0,'sin W',dif(H,D['mod']!='W')[0],'sin T V ORB-like',dif(H,~D['mod'].isin(['T','V']))[0])
P=[dif(c.voto(x,R,g),todo)[0] for g in (23,47,71,109,131,151,181,211,257,307,353,401)]; print('GIROS',P); a=np.array(P); print('media',a.mean(0).round(2),'desvio',a.std(0).round(2))
print(D[D.p==2].groupby(['mod','v']).nz.agg(['size','mean']).unstack().round(2).to_string()); print(D[D.p==1].groupby(['mod','v']).nz.agg(['size','mean']).unstack().round(2).to_string())
pickle.dump(dict(D=D),open('duro.pkl','wb'))
