"""Disparos nuevos de la forja solo en dias con 2 de 3 contextos, netos con costo de mini, indices, 2018+. Falso: la misma regla con señales de otra sesion, pero el mismo contexto del dia propio: mide si el disparo agrega algo sobre el contexto."""
import sys,time,json,zlib; sys.path[:0]=['E:/EdgeLab-sistema','E:/EdgeLab-turnos/flujo_20261222/tres']; from base3 import *; import os; from edgelab.forja import conjunto as c; from edgelab.forja.panel import jugar,senales,sortear,FAMILIAS; from edgelab import costos as K
w=int(sys.argv[1]); ms=('NQ','ES','YM','RTY'); z=c.Mesa('E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas',solo=ms); X={}
for m in ms:
    p=PN(m); u=pd.Series(np.arange(len(p.X.ses)),p.X.ses).reindex(z.Z[m].P.B.ses); k=u.notna().to_numpy(); i=u[k].astype(int).to_numpy(); q=np.zeros(len(k)); q[k]=(np.nan_to_num(pc(p.toq))>.5).astype(int)[i]+(np.nan_to_num(pc(p.dvix),nan=1)<.6)[i]; n=np.zeros(len(k)); n[k]=np.nan_to_num(p.noche)[i]; X[m]=(q,n,K.friccion_rt_puntos(m,'base'))
Y=z.Y[z.Y>=201800]; et=np.isin(Y,z.taller); g=np.random.default_rng([w,77]); t0=time.time(); L=[]; i=0
def tt(v): s=v.std(ddof=1); return v.mean()/s*len(v)**.5 if s>0 else 0.
while time.time()-t0<float(sys.argv[2]):
    q=sortear(FAMILIAS[(i+w*7)%len(FAMILIAS)],g); r=c.GIROS[i%6]; i+=1
    for giro in (0,r):
        R={1:[],-1:[]}
        for m in ms:
            x=z.Z[m]; ses=x.P.B.ses; d,k,s,G,p=jugar(x.P,q,(x.P.B.parte>0)&(ses>=20180101),senales(x.P,q),x.fuente(giro)); a,n,cm=X[m]
            for l in (1,-1): o=a[d]+(l*s*n[d]>.1)>=2; R[l].append((m,d[o],l*G[o]-cm/x.P.atr[d[o]],l*G[o],ses[d[o]]//100,k[o]))
        for l in (1,-1):
            for nom,sel in (('4',R[l]),('NQ',R[l][:1])):
                ym=np.concatenate([e[4] for e in sel]); v=np.concatenate([e[2] for e in sel]); b=np.concatenate([e[3] for e in sel])
                if len(v)<240*len(sel): continue
                M=np.zeros(len(Y)); np.add.at(M,np.searchsorted(Y,ym),v); e1=np.isin(ym,Y[et]); L.append(dict(giro=giro,q=q,l=l,uni=nom,t=tt(M[et]),ex=tt(M[~et]),nt=v[e1].mean(),ne=v[~e1].mean(),be=b[~e1].mean(),ops=len(v)/len(Y)/len(sel),h=zlib.crc32(np.concatenate([np.r_[e[1],e[5]] for e in sel]).tobytes())))
pd.DataFrame(L).to_pickle(f'E:/EdgeLab-turnos/forja/bctx_{w}.pkl'); print(w,'reglas',i,'filas',len(L))
