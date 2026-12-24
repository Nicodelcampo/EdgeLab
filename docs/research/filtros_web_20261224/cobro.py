"""Que agrega la previa a la cartera y al cobro: T+R+Z solo o con los otros 11 modulos, filtrados o no. Igual volatilidad anual, ventaja a la mitad y entera."""
from prueba import *; from edgelab.propfirm import cuenta as Q
z=PN('NQ'); ses=z.X.ses; D=modulos(); F=filtros('NQ'); N=np.flatnonzero(z.ok&(ses>=20180000)); N=N[mascara_a5_desc(ses[N])]; j=np.searchsorted(ses[N],D.ses); i=np.searchsorted(ses,D.ses); s=D.s.to_numpy(); y=D.y.to_numpy(); p=F['previa_0830'][0][i]*s>0; n=z.noche[i]*s>.1; a=np.nan_to_num(pc(z.toq))[i]>.5; T=D.m.isin(['T','R','Z']).to_numpy(); ex=examen(ses[N]); PL=Q.planes()
sr=lambda q:np.bincount(j[q],y[q],len(N)); S=lambda g:round(g.mean()/g.std()*252**.5,2); base=sr(T); O={'T+R+Z':(T,None),'otros 11':(~T,None),'otros 11, previa':(~T&p,None),'otros 11, 2 de 3 (ayer, noche, previa)':(~T&((a*1+n+p)>=2),None)}; V=['V'] ; O['V']=(D.m.eq('V').to_numpy(),0); O['V, previa']=(D.m.eq('V').to_numpy()&p,0)
R={}
for k,(q,_) in O.items():
    g=sr(q); R[k]=g; w=g/g.std()
    if k!='T+R+Z':
        for f in(.25,.5,1): R[f'T+R+Z + {f} x {k}']=base/base.std()+f*w
rng=np.random.default_rng(5); m=np.array(ses[N]//100); print('dias',len(N),'meses',len(np.unique(m)))
for k,g in R.items():
    o=[]
    if k=='T+R+Z' or k.startswith('T+R+Z + 0.5'):
        g1=g/g.std()/252**.5
        for pl in('FTMO_DOS_PASOS','LUCID_FLEX_50K'):
            if pl not in PL: continue
            for v in(.08,.12):
                for f in(1,.5): r=Q.resumir(Q.correr((g1-(1-f)*g1.mean())*v,np.minimum(g1*v*1.0,0),PL[pl],caminos=3000,dias=504),252); o.append(f"{pl[:5]} v{v} x{f}: {r['p_retiro12']:.2f}/{r['neto12']}")
    print(f"{k:58s} Sh {S(g)} taller {S(g[~ex])} examen {S(g[ex])} corr {np.corrcoef(base,g)[0,1]:+.2f} dias/mes {(g!=0).mean()*21:.1f} "+' | '.join(o))
print([k for k in PL][:40])
