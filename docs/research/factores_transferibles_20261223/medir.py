"""Medicion comun: taller (o examen al final), placebo = mismas senales en otra sesion del mismo mercado."""
from pan5 import *
ROT=[37,101,223,347]
@functools.lru_cache(None)
def pct(i,q,ab=True):    # percentil causal (250 sesiones) a la misma hora
    x=getattr(PN(i),q); x=np.abs(x) if ab else x; x=x if x.ndim==2 else x[:,None]; return pd.DataFrame(x).rolling(250,min_periods=60).rank(pct=True).to_numpy()
@functools.lru_cache(None)
def votos(i):            # cuantos factores transferibles acompanian el lado del dia (0 a 8), sin pesos ajustados
    z=PN(i); s=np.sign(z.mv); C=lambda v:v[:,None]
    return s,((s*z.ru>1).astype(int)+(s*z.osc>.5)+(s*z.dvw>0)*(pct(i,'dvw')>.5)+((s*acuerdo(i))>=(3 if i in IDX else 1))+(z.rv>1)+(pct(i,'rng')>.5)+(s*C(z.noche)>0)+(pct(i,'toq')>.5))
def orbS(i,n,k1=78):     # primera ruptura por cierre del rango de las primeras n velas
    z=PN(i); H,L=z.orb(n); S=np.where(z.c>H,1,np.where(z.c<L,-1,0)); S[:,:n]=0; p=np.cumsum(S!=0,1); S=np.where((p==1)&(S!=0),S,0); return S,H,L
def filas(mk,fn,p,rot=0): return [ops(i,rot=rot,**q) for i in mk for q in (lambda r:r if isinstance(r,list) else [r])(fn(i,PN(i),*p))]
def junta(L): L=[q for q in L if len(q)]; return pd.concat(L,ignore_index=True) if L else pd.DataFrame(columns='m d ses g c lado ex'.split())
def mide(mk,fn,p=(),examen_=False,plac=True):
    f=lambda rot:(lambda q:q[q.ex.astype(bool)==examen_])(junta(filas(mk,fn,p,rot))); a=f(0); nmes=(len(EXA) if examen_ else len(_mt))
    if len(a)<30: return dict(n=len(a)),a
    a['net']=a.g-a.c; D=dia(a.ses,a.net); y=D.index.to_numpy()//10000; r=dict(n=len(a),mes=len(a)/nmes,bruto=a.g.mean(),costo=a.c.mean(),neto=a.net.mean(),t=tt(D),t_b=tdia(a.ses,a.g),par=tt(D[y%2==0]),imp=tt(D[y%2==1]),t20=tt(D[y>=2020]),m_pos=(a.groupby('m').net.mean()>0).mean(),ac=(a.net>0).mean(),mfe=a.mfe.mean(),mae=a.mae.mean())
    if plac: q=[(lambda b:(b.g.mean(),tdia(b.ses,b.g)))(f(k)) for k in ROT]; m0=np.mean([u for u,_ in q]); r['exc']=a.g.mean()-m0; r['t_exc']=tdia(a.ses,a.g-m0)
    return r,a
from vara import _ym; _mt=[q for q in _ym if int(q) not in EXA]
