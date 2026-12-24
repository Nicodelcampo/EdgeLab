"""Igual que busca_ctx pero solo NQ y guardando el neto diario (con y sin contexto) para medir canasta, meses comunes y solape con el ORB."""
import sys,time; sys.path[:0]=['E:/EdgeLab-sistema','E:/EdgeLab-turnos/flujo_20261222/tres']; from base3 import *; from edgelab.forja import conjunto as c; from edgelab.forja.panel import jugar,senales,sortear,FAMILIAS; from edgelab import costos as K
w=int(sys.argv[1]); z=c.Mesa('E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas',solo=('NQ',)); p=PN('NQ'); x=z.Z['NQ']; ses=x.P.B.ses
u=pd.Series(np.arange(len(p.X.ses)),p.X.ses).reindex(ses); k0=u.notna().to_numpy(); ii=u[k0].astype(int).to_numpy(); a=np.zeros(len(ses)); a[k0]=(np.nan_to_num(pc(p.toq))>.5).astype(int)[ii]+(np.nan_to_num(pc(p.dvix),nan=1)<.6)[ii]; n=np.zeros(len(ses)); n[k0]=np.nan_to_num(p.noche)[ii]; cm=K.friccion_rt_puntos('NQ','base')
us=(x.P.B.parte>0)&(ses>=20180101); D=np.flatnonzero(us); pos=np.full(len(ses),-1); pos[D]=np.arange(len(D)); et=np.isin(ses[D]//100,z.taller); g=np.random.default_rng([w,177]); t0=time.time(); M=[]; V=[]; i=0
while time.time()-t0<float(sys.argv[2]):
    q=sortear(FAMILIAS[(i+w*7)%len(FAMILIAS)],g); r=c.GIROS[i%6]; i+=1
    for giro in (0,r):
        d,k,s,G,_=jugar(x.P,q,us,senales(x.P,q),x.fuente(giro))
        for l in (1,-1):
            o=a[d]+(l*s*n[d]>.1)>=2
            if o.sum()<240: continue
            net=l*G-cm/x.P.atr[d]; f=np.zeros((2,len(D)),'float32'); np.add.at(f[0],pos[d[o]],net[o]); np.add.at(f[1],pos[d[~o]],net[~o]); V.append(f); M.append((i*3+w,giro,str(q),q.get('fam',q.get('f')),l,int(o.sum()),int((~o).sum()),float((l*s[o]).mean())))
np.savez_compressed(f'E:/EdgeLab-turnos/forja/bctx2_{w}.npz',V=np.array(V),ses=ses[D],et=et); pd.DataFrame(M,columns='id giro q fam l n nsin largo'.split()).to_pickle(f'E:/EdgeLab-turnos/forja/bctx2_{w}.pkl'); print(w,i,len(M))
