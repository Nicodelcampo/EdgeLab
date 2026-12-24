"""ORB y V con contexto (2 de 3) con el reloj viejo o el corregido. Solo DESC, sin placebo salvo 60 corrimientos."""
import sys,os; sys.path[:0]=['E:/EdgeLab-turnos/flujo_20261222/tres']; from it2 import *; from edgelab.holdout import mascara_a5_desc
def corre(m,a,b,npl):
    z=PN(m); ses=z.X.ses; I=np.flatnonzero(z.ok&(ses>=a)&(ses<b)&mascara_a5_desc(ses)); cm=cmini(m); N=len(I); F=[np.nan_to_num(pc(z.toq))>.5,np.nan_to_num(pc(z.dvix),nan=1)<.6,np.nan_to_num(z.noche)]
    def arma(k,mini=2):
        f=[q.copy() for q in F]
        for j in range(3): f[j][I]=F[j][np.roll(I,k)]
        def c(Z,lado): return sum((f[j].astype(int)[:,None] if j<2 else (lado*f[2][:,None]>.1).astype(int)) for j in range(3))
        orb1.ctxn=c; o=una([orb(ns=(n,),cmin=mini) for n in (3,12)]); v=sv(lambda Z:(sum((f[j].astype(int) if j<2 else (f[2]>.1).astype(int)) for j in range(3))>=mini)); r=[]
        for x in (o,v): x=x[np.isin(x.ses,ses[I])]; n=(x.g-cm/z.at[x.d.to_numpy(int)]); u=np.bincount(np.searchsorted(ses[I],x.ses),n,N); r+=[len(x),round(n.mean(),4),round(u.mean()/u.std()*252**.5,2)]
        return r
    r=arma(0); g=np.random.default_rng(3); pl=np.array([arma(int(k)) for k in g.integers(5,N-5,npl)]) if npl else None
    print(os.environ.get('RELOJ_VIEJO') and 'viejo' or 'bueno',m,a,'ORB 2de3',r[:3],'V 2de3',r[3:],'sin filtro',arma(0,0),'placebo Sh ORB/V',(pl[:,[2,5]].mean(0).round(2),'supera al real',(pl[:,2]>=r[2]).mean().round(3),(pl[:,5]>=r[5]).mean().round(3)) if npl else '',flush=True)
if sys.argv[1]=='mod': pass
else: corre(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))
