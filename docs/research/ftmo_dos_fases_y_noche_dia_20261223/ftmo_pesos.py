"""TRZ con las patas nuevas a peso chico, y con el plan de un paso. Corte propio 4 % (2,5 % en planes de 3 %)."""
import sys; src=open('ftmo_sim.py',encoding='utf8').read().split('B=Q_.planes()')[0]; import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(src)
BP=Q_.planes(); fs=['FS_T','FS_R','FS_Z']; sw=['IBSm','ND']; s1=['IBSm_1s','ND_1s']
def ser(pw): g=sum(D[z][0]*q/D[z][0].std() for z,q in pw.items()); return g,np.minimum(sum(D[z][1]*q/D[z][0].std() for z,q in pw.items()),g)
K={'TRZ':{z:1 for z in fs},**{f'TRZ+swing x{q}':{**{z:1 for z in fs},**{z:q for z in sw}} for q in(.15,.3,.5)},**{f'TRZ+1sesion x{q}':{**{z:1 for z in fs},**{z:q for z in s1}} for q in(.15,.3,.5)},'TRZ+ORB x.3':{**{z:1 for z in fs},'ORB':.3},'TRZ+todo x.2':{**{z:1 for z in fs},**{z:.2 for z in sw+['ORB']}}}
for bn,ct,v in(('FTMO_DOS_PASOS',9,.15),('FTMO_DOS_PASOS',.04,.2),('FTMO_SWING_PAISES',.025,.15),('FTMO_UN_PASO',.025,.15)):
    print('\n##',bn,'corte',ct,'vol',v)
    for n,pw in K.items():
        g,l=ser(pw); mu,sd=g.mean(),g.std()*252**.5; k=v/sd; m=pd.Series(g).groupby(me).sum(); o=f'{n:20s} Sh {m.mean()/m.std()*12**.5:4.2f}'
        for fr in(1,.5,0):
            gg=(g-(1-fr)*mu)*k; ll=np.minimum(l-(1-fr)*mu,0)*k; t_=ll<=-ct; gg=np.where(t_,-1.1*ct,gg); ll=np.where(t_,-1.1*ct,ll); z=Q_.resumir(Q_.correr(gg,ll,BP[bn],caminos=8000,dias=504),252); o+=f" | {fr}: P12 {z['p_retiro12']:.2f} mes {z['meses_primer_retiro']} n12 {z['neto12']:6d} n24 {z['neto24']:6d} ev {z['evals24']}"
        print(o,flush=True)
g,l=ser(K['TRZ']); y=pd.Series(g,FE[k_] if False else None) ; f=FE[(DES)&(FE>=20180101)]; print(pd.Series(g/g.std()).groupby(f//10000).agg(lambda z:z.mean()/z.std()*252**.5).round(2).to_dict())
