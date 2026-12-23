"""'Dia con aire': varios disparos de tendencia, una posicion por mercado, solo cuando el contexto que sugiere la matriz acompania. Umbrales causales (250 sesiones)."""
from medir import *; import glob; from score import una_pos
TR=['orb15','orb60','ext1.0','banda1.5','canal60','ruido_de_otros','ext_del_lider','vwap0.0']; IDX4=['ES','NQ','YM','RTY']
def ctx(d,i):   # 0..3
    z=PN(i); p=pd.Series(np.arange(z.X.n),z.X.ses).reindex(d.ses).to_numpy(int); L=d.lado.to_numpy(); return (pct(i,'toq',False)[p,0]>.5).astype(int)+(pct(i,'dvix',False)[p,0]<.6)+(z.noche[p]*L>.1)
@functools.lru_cache(None)
def carga():
    o=[]
    for i in IDX4: d=pd.read_pickle(f'{AQ}/gen_{i}.pkl'); a=d.regla.str.split('|',expand=True); d=d[(a[1]=='cierre')&a[0].isin(TR)].copy(); d['tr']=d.regla.str.split('|').str[0]; d['cx']=ctx(d,i); o.append(d)
    return pd.concat(o,ignore_index=True)
def arma(tr,cmin,mk=IDX4,hasta=1380,mxd=1,lider=False,pinta=0,conf=0):
    d=carga(); d=d[d.tr.isin(tr)&(d.cx>=cmin)&d.m.isin(mk)&(d.e<=hasta)&(d.e>=t('0935'))]
    if conf: d=d.sort_values(['m','ses','e']); d['nn']=d.groupby(['m','ses','lado']).cumcount()+1; d=d[d.nn>=conf]     # espera el n-esimo disparo del mismo lado
    c=pd.Categorical(d.m).codes.astype('int64'); q=np.lexsort((d.e.to_numpy(),d.ses.to_numpy(),c)); d=d.iloc[q]; c=c[q]; k=una_pos(d.ses.to_numpy(),c,d.e.to_numpy(),d.s.to_numpy(),np.ones(len(d),bool),mxd); return d[k]
VAR={'V1 todos los disparos':dict(tr=TR,cmin=0),'contexto 2 de 3':dict(tr=TR,cmin=2),'contexto 3 de 3':dict(tr=TR,cmin=3),'3 de 3, NQ':dict(tr=TR,cmin=3,mk=['NQ']),'3 de 3, 2do disparo':dict(tr=TR,cmin=3,conf=2),'3 de 3, 3er disparo':dict(tr=TR,cmin=3,conf=3),'2 de 3, 3er disparo':dict(tr=TR,cmin=2,conf=3),'3 de 3 hasta 12':dict(tr=TR,cmin=3,hasta=t('1200')),'3 de 3 fuertes':dict(tr=['ext1.0','banda1.5','ruido_de_otros','ext_del_lider'],cmin=3),'2 de 3 fuertes':dict(tr=['ext1.0','banda1.5','ruido_de_otros','ext_del_lider'],cmin=2),'0 de 3 fuertes':dict(tr=['ext1.0','banda1.5','ruido_de_otros','ext_del_lider'],cmin=0),'3 de 3 fuertes NQ':dict(tr=['ext1.0','banda1.5','ruido_de_otros','ext_del_lider'],cmin=3,mk=['NQ']),'3 de 3 ORB':dict(tr=['orb15','orb60'],cmin=3),'3 de 3 ORB NQ':dict(tr=['orb15','orb60'],cmin=3,mk=['NQ']),'2 de 3 ORB NQ':dict(tr=['orb15','orb60'],cmin=2,mk=['NQ']),'0 ORB NQ':dict(tr=['orb15','orb60'],cmin=0,mk=['NQ'])}
def fila(d,ex):
    d=d[d.ex.astype(bool)==ex]; nm_=len(EXA) if ex else 144-len(EXA); n=d.g-d.c; D=dia(d.ses,n); y=D.index.to_numpy()//10000; return dict(n=len(d),mes=len(d)/nm_,bruto=d.g.mean(),neto=n.mean(),t=tt(D),t_b=tdia(d.ses,d.g),par=tt(D[y%2==0]),imp=tt(D[y%2==1]),t20=tt(D[y>=2020]),sh=D.sum()/(D**2).sum()**.5/(nm_/12)**.5,merc=' '.join(f'{a}{b:+.3f}' for a,b in n.groupby(d.m).mean().items()))
if __name__=='__main__':
    pd.set_option('display.width',250); print(pd.DataFrame({k:fila(arma(**v),False) for k,v in VAR.items()}).T.to_string(float_format=lambda x:f'{x:.3f}'))
    d=carga(); d=d[~d.ex.astype(bool)&d.tr.isin(VAR['3 de 3 fuertes']['tr'])]; n=d.g-d.c; print('neto por cuantos contextos acompanian:',n.groupby(d.cx).agg(['size','mean']).round(4).to_dict(),'bruto',d.g.groupby(d.cx).mean().round(4).to_dict()); print('minuto de entrada (hora) bruto con 3 de 3:',d[d.cx==3].g.groupby((d.e-930)//60).agg(['size','mean']).round(3).to_dict('index')); u=d[d.cx==3]; print('lado',u.g.groupby(u.lado).agg(['size','mean']).round(3).to_dict('index'),'MFE/MAE',u.mfe.mean().round(3),u.mae.mean().round(3))
