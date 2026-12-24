from iterar import *; from pan5 import *
if __name__=='__main__':
    pd.set_option('display.width',250); T=pd.read_pickle(AQ+'/iter_taller.pkl'); E=pd.read_pickle(AQ+'/iter_examen.pkl'); J=T.merge(E,on=['canasta','v','quien'],suffixes=('_t','_e'))
    print('I2/I7: positivas netas en las dos mitades, por cada 100'); print(J.assign(dos=(J.neto_t>0)&(J.neto_e>0),fuerte=(J.t_t>1)&(J.t_e>1)).groupby(['v','quien'])[['dos','fuerte']].mean().mul(100).round(1).to_string())
    v=pd.read_pickle(AQ+'/viejas.pkl'); r=(61/83)**.5
    for a,b in((1,6),(1.65,6)): q=v[(v.ta>a)&(v.ta<b)]; print(f'viejas con t taller entre {a} y {b}: n {len(q)}, retencion mediana {(q.ex/r/q.ta).median():.2f}, positivas {(q.ex>0).mean():.0%}, campanias {q.index.get_level_values(0).nunique()}')
    d=base_ops(); S=dict(canastas(d)); pl={x['canasta']:x for x in pd.read_pickle(AQ+'/plan.pkl')}
    print('\nsobrevivientes de la matriz (neto>0 y t>0,3 en las dos): V1 contra V3 en todo DESC, por tramo')
    c=J[(J.quien=='matriz')&(J.neto_t>0)&(J.neto_e>0)&(J.t_e>.3)&(J.t_t>.3)]; o=[]
    for n,ve in zip(c.canasta,c.v):
        s=S[n]; ta=~s.ex.to_numpy(); f=pl[n]['matriz'][:3 if ve=='V3' else 1]; k=selec(s,ta,[a for a,_ in f],[b for _,b in f],1/3 if ve=='V3' else .5); a,b=med(s,144),med(s[k],144); x=med(s[~k],144); o.append(dict(c=n,v=ve,mes1=a[1],neto1=a[3],t1=a[4],mes=b[1],neto=b[3],t=b[4],t20=b[6],neto_resto=x[3],por_mes1=a[1]*a[3],por_mes=b[1]*b[3],f=' '.join(('+' if h>0 else '-')+g for g,h in f)))
    print(pd.DataFrame(o).sort_values('t').round(3).to_string())
    # materias: factores que coinciden en las dos mitades
    print('\nmaterias: volumen alto, empuje, banda y rango chico ayer; cuantos de 4 acompanian'); g=pd.concat([pd.read_pickle(f'{AQ}/gen_{i}.pkl') for i in('CL','GC','HG','SI')]); g=g[g.regla.isin(['orb30|cierre','orb60|cierre','banda1.5|cierre','pull_vwap|cierre','orb5|cierre','vela_volumen|cierre'])].copy()
    n=0
    for f,s_,u in(('vol_rel',1,1.15),('empuje_30m',1,.15),('banda_ruido',1,1.),('rango_ayer',-1,-.95)): n=n+(s_*g[f]>u).astype(int)
    g['n']=n; g['net']=g.g-g.c; g['ex']=g.ex.astype(bool)
    print(g.groupby(['ex','n']).agg(ops=('g','size'),bruto=('g','mean'),neto=('net','mean'),costo=('c','mean')).round(4).to_string()); h=g[g.n==4]; print(h.groupby(['regla','ex']).net.agg(['size','mean']).round(3).unstack().to_string()); print(h.groupby(['m','ex']).net.agg(['size','mean']).round(3).unstack().to_string()); u=h.sort_values('e').drop_duplicates(['m','ses']); print('una por dia y mercado: taller',[round(float(x),3) for x in med(u[~u.ex],83)],'examen',[round(float(x),3) for x in med(u[u.ex],61)])
