"""Estadisticas por mes de cada (regla|mercado, factor): con eso cualquier particion de meses es instantanea."""
from vara import *; import glob
FN='ext_R lejos_apertura lejos_vwap banda_ruido eficiencia rango_usado vol_rel acuerdo_indices vol_propia toques_ayer lado_ayer ret_ayer rango_ayer noche vix salto_vix gamma curva_vix aire_a_extremo_ayer osc_lider bonos dolar empuje_30m retroceso aceleracion vol_ahora ancho_apertura minuto velas_a_favor cruces_vwap costo_rel semana cierre_ayer'.split()
def una(d,F,row):     # -> dict de arreglos [fila, mes, factor]
    out={}; fi=pd.Categorical(row); c=fi.codes.astype("int64"); mes=np.searchsorted(MES,d.ses.to_numpy()//100); nr,nm_=len(fi.categories),len(MES); u=c*nm_+mes; y=d.g.to_numpy(float); s=pd.Series(y).groupby(c).transform('std').to_numpy(); mu=pd.Series(y).groupby(c).transform('mean').to_numpy()
    bc=lambda w:np.bincount(u,w,nr*nm_).reshape(nr,nm_); X={k:np.zeros((nr,nm_,len(F.columns))) for k in('xy','xx','x','yv','n','gh','ch','nh')}
    for j,f in enumerate(F.columns):
        v=F[f].to_numpy(float); r=pd.Series(v).groupby(c).rank(pct=True).to_numpy()-.5; ok=np.isfinite(r); r0=np.where(ok,r,0); X['xy'][:,:,j]=bc(r0*y/s); X['xx'][:,:,j]=bc(r0*r0); X['x'][:,:,j]=bc(r0); X['yv'][:,:,j]=bc(ok*y/s); X['n'][:,:,j]=bc(ok*1.); h=ok&(r0>0); X['gh'][:,:,j]=bc(h*y); X['ch'][:,:,j]=bc(h*d.c.to_numpy(float)); X['nh'][:,:,j]=bc(h*1.)
    X['g']=bc(y); X['c']=bc(d.c.to_numpy(float)); X['N']=bc(np.ones(len(y))); X['sd']=pd.Series(s).groupby(c).first().to_numpy(); X['filas']=list(fi.categories)
    X['hora']=pd.Series(d.ent.to_numpy(float) if 'ent' in d else d.e.to_numpy(float)).groupby(c).mean().to_numpy(); X['firma']=np.stack([pd.Series(F[f].to_numpy(float)).groupby(c).mean().to_numpy() for f in F],1); return X
from vara import _ym; MES=np.array(sorted(int(q) for q in _ym))
def pega(L): return {k:(sum((x[k] for x in L),[]) if k=='filas' else np.concatenate([x[k] for x in L],0)) for k in L[0]}
if __name__=='__main__':
    L=[]; LP=[]
    for f in sorted(glob.glob(AQ+'/gen_*.pkl')):
        d=pd.read_pickle(f); Q=pd.read_pickle(f.replace('gen_','genp_')); row=d.regla+'|'+d.m; L.append(una(d,d[FN],row)); LP.append([una(d,Q[r][FN].reset_index(drop=True),row) for r in Q])
    d=pd.concat([pd.read_pickle(AQ+'/donantes2.pkl'),pd.read_pickle(AQ+'/mano.pkl')]).reset_index(drop=True); d['ent']=d.ent.astype(float); k=d.groupby(['regla','m']).g.transform('size')>=150; d=d[k].reset_index(drop=True); L.append(una(d,d[FN],d.regla+'|rep|'+d.m))
    pd.to_pickle(dict(real=pega(L),plac=[pega([q[i] for q in LP]) for i in range(3)],mes=MES),AQ+'/stats.pkl'); print({k:np.shape(v) for k,v in pega(L).items()})
