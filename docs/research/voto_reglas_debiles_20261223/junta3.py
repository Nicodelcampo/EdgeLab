"""Una regla y a lo sumo una condicion, en 16 mercados a la vez. Se elige por bruto conjunto (cada clase pesa igual) en taller; se mira en examen, y el neto por mercado."""
import sys,time,pickle,numpy as np; sys.path.insert(0,'E:/EdgeLab-sistema')
from edgelab.forja.carrera import *; from edgelab.forja.datos import CLASE; from edgelab.forja.mando import MICRO; from edgelab import costos
sem=int(sys.argv[1]); seg=float(sys.argv[2]); T0=time.time(); or_,ca='E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas'; CASA=dict(IDX='NY',MET='COMEX',ENE='COMEX',BON='COMEX',FX='LON')
B={x:Base(x,or_,ca) for x in MERCADOS}; vx=vix(or_); Z={m:Pista(Panel(B[m],VENTANAS[CASA[CLASE[m]]],B,vx),costos.friccion_rt_puntos(MICRO.get(m,m),'base'),5) for m in MERCADOS}
Y=np.unique(np.concatenate([B[m].ses[B[m].parte>0]//100 for m in MERCADOS])); tall=np.unique(np.concatenate([z.meses for z in Z.values()])); et=np.isin(Y,tall); CL=sorted(set(CLASE.values())); NC=1+4*NF
if sem==1: print('costo en ATR:',{m:round(float(np.nanmedian(z.costo[(z.P.B.parte>0)&(z.P.B.ses>20180000)])),3) for m,z in Z.items()})
def corre(q,r,pl=0.):
    ops=[]; G=np.zeros((len(CL),len(Y),NC)); Nn=np.zeros((len(MERCADOS),NC)); Ne=np.zeros((len(MERCADOS),2,NC)); 
    for a,(m,z) in enumerate(Z.items()):
        d,k,s,g,p=jugar(z.P,q,z.P.B.parte>0,senales(z.P,q),z.fuente(r)); C=condiciones(p); g=g+pl*C[:,9]; n=g-z.costo[d]; ym=np.searchsorted(Y,z.ym[d]); e=z.ex[d]; ops.append((d,g,z.costo[d],C,k)); o=np.argsort(ym,kind='stable'); u,i=np.unique(ym[o],return_index=True); c=CL.index(CLASE[m]); nm=sum(CLASE[x]==CLASE[m] for x in MERCADOS)
        if len(u): G[c,u]+=np.add.reduceat((C*g[:,None])[o],i,0)/nm
        Nn[a]=C[~e].sum(0)
        for l,w in enumerate((~e,e)): Ne[a,l]=(C[w]*n[w,None]).sum(0)/np.maximum(C[w].sum(0),1)
    U=G.sum(0); N=Nn.sum(0); t=lambda X:X.mean(0)/np.maximum(X.std(0,ddof=1),1e-9)*len(X)**.5
    tt=np.where(N>=30*len(tall),ajustada(t(U[et]),len(tall)),0); i=int(np.abs(tt).argmax()); s=float(np.sign(tt[i]))      # el lado contrario tambien vale: es la regla al reves
    ser=None
    if abs(tt[i])>=2.5: ser={m:(z.P.B.ses[o[0]][o[3][:,i]>0].astype('int32'),(s*o[1][o[3][:,i]>0]).astype('float32'),o[2][o[3][:,i]>0].astype('float32'),o[4][o[3][:,i]>0].astype('int16')) for (m,z),o in zip(Z.items(),ops)}
    return dict(ser=ser,t=float(abs(tt[i])),s=s,cond=nombre(i),ops=float(N[i]/len(tall)),ex=float(s*t(U[~et])[i]),t0=float(tt[0]),ex0=float(t(U[~et])[0]),clases=(s*t(G[:,et,i].T)).round(1).tolist(),clases_ex=(s*t(G[:,~et,i].T)).round(1).tolist(),neto=Ne[:,:,i].round(3).tolist(),opm=(Nn[:,i]/len(tall)).round(1).tolist())
g=np.random.default_rng([sem,79]); O=[]; i=0
while time.time()-T0<seg:
    q=sortear(FAMILIAS[(i*3+sem)%len(FAMILIAS)],g); r=int((47,109,151,211,307,401)[i%6]); i+=1
    for n,a in (('real',dict(r=0)),('falso',dict(r=r))): O.append(dict(n=n,q=q,**corre(q,**a)))
pickle.dump(O,open(f'junta3_{sem}.pkl','wb')); print(sem,i)
