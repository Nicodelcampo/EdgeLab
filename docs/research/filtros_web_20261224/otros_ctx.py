"""El mismo contexto (2 de 3) donde no se eligio: NQ 2008-2017; ES, YM, RTY en las dos epocas. ORB 15+60 con salida VWAP. Contra 0 contexto corrido entre fechas DESC de la misma epoca."""
import sys,time,pickle; from it2 import *; from edgelab.holdout import mascara_a5_desc; w=int(sys.argv[1]); g=np.random.default_rng(200+w); OUT={}
casos=[[('NQ',0)],[('ES',0),('ES',1)],[('YM',0),('YM',1),('RTY',0),('RTY',1)]][w]
for m,ep in casos:
    z=PN(m); ses=z.X.ses; I=np.flatnonzero(z.ok&((ses>=20180101) if ep else (ses<20180101))); assert mascara_a5_desc(ses[I]).all(); N=len(I); cm=cmini(m); F=[np.nan_to_num(pc(z.toq))>.5,np.nan_to_num(pc(z.dvix),nan=1)<.6,np.nan_to_num(z.noche)]
    def corr(k):
        o=[f.copy() for f in F]
        for j in range(3): o[j][I]=F[j][np.roll(I,k)]
        return o
    def arma(f,mini=2):
        orb1.ctxn=lambda Z,lado:f[0].astype(int)[:,None]+f[1].astype(int)[:,None]+(lado*f[2][:,None]>.1)
        x=una([orb1.corre([m],ns=(n,),cmin=mini,salvw=True) for n in (3,12)]); x=x[np.isin(x.ses,ses[I])]; n=(x.g-cm/z.at[x.d.to_numpy(int)]).to_numpy(); a=np.bincount(np.searchsorted(ses[I],x.ses),n,N); return [len(x),x.g.mean(),n.mean(),a.mean()/a.std()*252**.5]
    t=time.time(); R=[arma(F),arma(F,0)]
    while time.time()-t<(110 if w else 45)/len(casos): R.append(arma(corr(int(g.integers(5,N-5)))))
    OUT[m,ep]=R
[print(m,'2018+' if e else '2008-17','ops',r[0][0],'bruto con/sin',round(r[0][1],3),round(r[1][1],3),'neto',round(r[0][2],3),'Sh',round(r[0][3],2),'p bruto',round((1+sum(q[1]>=r[0][1] for q in r[2:]))/(len(r)-1),3),'de',len(r)-2) for (m,e),r in OUT.items()]
