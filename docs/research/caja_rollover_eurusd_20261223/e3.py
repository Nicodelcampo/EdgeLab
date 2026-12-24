"""Etapa 3: tabla de noches. Ilusion visual (mirado despues) contra prediccion (sabido al aceptar), y contexto conocido al aceptar."""
from e1 import *
DD=['cierre afuera','15 min seguidos','120 min seguidos','50% tiempo a 2h','80% tiempo a 2h','50% tiempo a 5h','vol afuera 2.0 caja']
def tabla(z,h):
    t0,kk=z.cajas(1320,reloj='UTC',vida=1140) if h=='UTC' else z.cajas(h*60,vida=1140); C=z.C; O=[]
    for d in DD:
        T,S,H,W=acepta(z.A,t0,z.atr[kk],60,360,*DEF[d]); a=z.atr[kk]; al=(H-W)/a; e=t0+60
        r=pd.Series(al).rolling(60,min_periods=20).rank(pct=True).to_numpy(); q=T>=0
        fin=C[e+719]; dentro=(fin<=H)&(fin>=W); lado=np.where(fin>H,1,np.where(fin<W,-1,0))
        ex=np.array([ (z.A[x:x+720,1].max()-h_)/a_ if s>0 else (w-z.A[x:x+720,2].min())/a_ for x,h_,w,a_,s in zip(e,H,W,a,S)])
        O.append(pd.DataFrame(dict(d=d,fec=z.fec[kk],parte=z.parte[kk],S=S,min=T-e,alto=al,alto_p=r,ext=ex,igual=lado==S,dentro=dentro,g60=S*(C[T+60]-C[T])/a,g180=S*(C[T+180]-C[T])/a,g360=S*(C[T+360]-C[T])/a,g720=S*(C[T+720]-C[T])/a,
            ayer=S*(C[t0]-C[np.maximum(t0-1440,0)])/a,sem=S*(C[t0]-C[np.maximum(t0-7200,0)])/a,ny=S*(C[t0]-C[np.maximum(t0-480,0)])/a,sp=z.A[T,4]/a,inv=z.ny[t0]==-300))[q])
    return pd.concat(O).assign(caja=str(h),p=z.p)
if __name__=='__main__':
    for p in sys.argv[1:]:
        z=Par(p); pd.concat([tabla(z,h) for h in ([*range(24),'UTC'] if p=='EURUSD' else [0,1,'UTC']) if len(z.cajas(1320,'UTC' and 60,'UTC',1140)[0] if h=='UTC' else z.cajas(h*60,vida=1140)[0])>300]).to_pickle(f'e3_{p}.pkl')
