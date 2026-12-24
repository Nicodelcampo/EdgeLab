from iterar import *; from math import erf
Ph=lambda x:.5*(1+erf(x/2**.5))
if __name__=='__main__':
    d=base_ops(); plan=pd.read_pickle(AQ+'/plan.pkl'); T=pd.read_pickle(AQ+'/iter_taller.pkl'); E=medir_plan(d,plan,True); E.to_pickle(AQ+'/iter_examen.pkl'); pd.set_option('display.width',250); print('EXAMEN'); print(resumen(E).round(4).to_string())
    K=['canasta','v','quien']; J=T.merge(E,on=K,suffixes=('_t','_e')); raz=(61/83)**.5; print('\nI1 retencion del t bruto y neto, I2 % netas positivas, por grupo elegido en el taller (neto t>1)')
    for (v,q),g in J.groupby(['v','quien']):
        s=g[g.t_t>1]; print(v,q,'elegidas',len(s),'| t neto taller',round(s.t_t.mean(),2),'examen',round(s.t_e.mean(),2),'retencion',round(s.t_e.mean()/raz/s.t_t.mean(),2) if len(s) else '','| netas positivas',round((s.neto_e>0).mean(),2) if len(s) else '','| retencion del bruto (todas)',round(g.bruto_e.mean()/g.bruto_t.mean(),2))
    b=J[J.v=='V1'].set_index('canasta'); print('\nI3 mejora sobre V1 (neto por op)')
    for v in('V2','V3'):
        for q in('matriz','propio','azar'): g=J[(J.v==v)&(J.quien==q)].set_index('canasta'); i=g.index; dt=(g.neto_t-b.neto_t[i]); de_=(g.neto_e-b.neto_e[i]); print(v,q,'taller',round(dt.mean(),4),'examen',round(de_.mean(),4),'queda',f'{de_.mean()/dt.mean():.0%}' if abs(dt.mean())>.002 else '-','mejoran',f'{(de_>0).mean():.0%}')
    g=J[J.quien.isin(['matriz','-'])]; p=np.array([Ph(.4*x) if x==x else .3 for x in g.t_t]); y=(g.neto_e>0).to_numpy(); print('\nI6 Brier de la matriz (p=Phi(0,4 t)):',round(((p-y)**2).mean(),3),'| decir siempre la media',round(y.mean()*(1-y.mean()),3),'| decir siempre 50 %: 0.25; calibracion',[(round(p[k].mean(),2),round(y[k].mean(),2),int(k.sum())) for k in(p<.2,(p>=.2)&(p<.5),(p>=.5)&(p<.7),p>=.7)])
    x=J[(J.quien=='matriz')&(J.v=='V3')].sort_values('t_t',ascending=False).head(28); print(x[['canasta','n_t','mes_t','bruto_t','neto_t','t_t','n_e','mes_e','bruto_e','neto_e','t_e','t_b_e','t20_e']].round(3).to_string())
    for n in('P_',): m=J[J.canasta.str.startswith(n)]; print('a mano',m.groupby(['v','quien'])[['bruto_t','neto_t','bruto_e','neto_e','t_e']].mean().round(4).to_string())
