"""Corte propio del dia: al tocar -c se cierra todo (se pierde c*1,1). Riesgo distinto en evaluacion y en cuenta fondeada se deja para despues."""
import sys; a=sys.argv; cs=a[1:]; src=open('ftmo_sim.py',encoding='utf8').read().split('B=Q_.planes()')[0]; sys.argv=['x']; import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(src)
B=Q_.planes()['FTMO_DOS_PASOS']; BP={'5/10+5':B,'3/10+6':dict(B,objetivos=[.1,.06],dia=.03)}
for n in cs:
    c=W[n]; w={z:1/D[z][0].std() for z in c}; g=sum(D[z][0]*w[z] for z in c); l=np.minimum(sum(D[z][1]*w[z] for z in c),g); mu,sd=g.mean(),g.std()*252**.5; O=[]
    for bn,b in BP.items():
        for ct in((9,.03,.04) if bn[0]=='5' else (9,.02,.025)):
            for v in(.08,.1,.12,.15,.2,.25,.3):
                k=v/sd; r={}
                for fr,fn in((1,'med'),(.5,'mit'),(0,'cero')):
                    gg=(g-(1-fr)*mu)*k; ll=np.minimum(l-(1-fr)*mu,0)*k; t_=ll<=-ct; gg=np.where(t_,-1.1*ct,gg); ll=np.where(t_,-1.1*ct,ll); z=Q_.resumir(Q_.correr(gg,ll,b,caminos=2500,dias=504),252); r[fn]=z; r[fn+'_mu']=gg.mean()/gg.std()*252**.5
                O.append(dict(plan=bn,corte=ct if ct<1 else '-',vol=v,Sh_mit=r['mit_mu'],**{f'{q}_{f}':r[f][k2] for f in('med','mit','cero') for q,k2 in(('P12','p_retiro12'),('meses','meses_primer_retiro'),('n12','neto12'),('n24','neto24'),('ev24','evals24'))}))
    O=pd.DataFrame(O); O.to_pickle(f'corte_{n}.pkl'); m=O.loc[O.groupby(['plan','corte'],sort=False).n12_mit.idxmax()]; print('\n##',n,'mejor volatilidad por plan y corte, elegida con la mitad de la ventaja'); print(m.drop(columns=['meses_cero','ev24_cero','ev24_med']).round(2).to_string(index=False))
