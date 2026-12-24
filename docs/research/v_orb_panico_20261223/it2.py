"""Iteracion 2 de V y ORB: lo que quedo de la 1, con costo de mini, dosis, compuerta de regimen y union. Guarda series diarias."""
from base3 import *; import v1,orb1; from orb1 import ctxn
N=['NQ']; ALL={}
def fz(o,**k): r=fila(o,mini=True,**k); y=o.ses//10000; r['bruto_v']=round(o.g[y<2018].mean(),3); r['bruto_n']=round(o.g[y>=2018].mean(),3); return r
def sv(ctx=None,rot=0,**k): return v1.corre(N,ctx=ctx,rot=rot,maxn=1,hora_mala=False,**k)
def orb(cmin=2,rot=0,**k): return orb1.corre(N,cmin=cmin,rot=rot,salvw=True,**k)
def una(L):     # une disparos: una posicion a la vez por mercado
    d=pd.concat(L).sort_values(['m','ses','e']); r=[]
    for (m,s),q in d.groupby(['m','ses'],sort=False):
        fin=-1
        for i,(e,x) in enumerate(zip(q.e.to_numpy(),q.s.to_numpy())):
            if e>=fin: r.append(q.iloc[i]); fin=x
    return pd.DataFrame(r).reset_index(drop=True)
def diario(o,w=None):
    n=(o.g-cmini('NQ')/PN('NQ').at[o.d.to_numpy(int)])*(1 if w is None else w); z=PN('NQ'); return dia(o.ses,n).reindex(z.X.ses[z.ok]).fillna(0)
def compuerta(o,k=250):    # opera solo si el neto de las ultimas k sesiones propias medidas fue positivo (causal, un dia de atraso)
    a=diario(o); g=a.rolling(k,min_periods=120).mean().shift(1)>0; return o[g.reindex(o.ses).fillna(False).to_numpy()]
if __name__=='__main__':
    z=PN('NQ'); Q=pc(z.toq); vx=pc(z.dvix)
    R={}; o=sv(); R['V1x']=fz(o); o=sv(toq(.5) if 0 else v1.toq(.5)); R['V1x toques']=fz(o); ALL['V']=diario(o)
    R['V1x VIX sin salto']=fz(sv(lambda z:pc(z.dvix)<.6)); R['V1x noche a favor']=fz(sv(lambda z:z.noche>.1)); R['V1x noche en contra']=fz(sv(lambda z:z.noche<-.1)); c2=lambda z:((np.nan_to_num(pc(z.toq))>.5).astype(int)+(np.nan_to_num(pc(z.dvix),nan=1)<.6)+(z.noche>.1))>=2; o=sv(c2); R['V1x ctx2']=fz(o); ALL['V_ctx2']=diario(o); R['V1x ctx2 compuerta']=fz(compuerta(o)); R['V1x ctx2 dos lados']=fz(sv(lambda z:pc(z.toq)>.5,corta=True))
    for ns in((3,),(12,),(1,),(3,12),(1,3,6,12)): o=una([orb(ns=(n,)) for n in ns]); R[f'ORB {ns} ctx2 sale vwap']=fz(o); ALL[f'ORB{ns}']=diario(o)
    o=una([orb(ns=(n,)) for n in(3,12)]); R['ORB compuerta']=fz(compuerta(o)); ALL['ORB_comp']=diario(compuerta(o)); R['ORB ctx3']=fz(una([orb(ns=(n,),cmin=3) for n in(3,12)])); R['ORB ctx2 stop.25']=fz(una([orb(ns=(n,),st=.25) for n in(3,12)])); R['ORB largos']=fz(o[o.lado>0]); R['ORB cortos']=fz(o[o.lado<0]); R['ORB vol>1']=fz(una([orb(ns=(n,),rv=1.) for n in(3,12)]))
    u=una([sv(c2),orb(ns=(3,)),orb(ns=(12,))]); R['UNION V+ORB ctx2']=fz(u); ALL['UNION']=diario(u); R['UNION compuerta']=fz(compuerta(u)); ALL['UNION_comp']=diario(compuerta(u))
    P=[una([sv(c2,rot=r),orb(ns=(3,),rot=r),orb(ns=(12,),rot=r)]) for r in ROT]; print('placebos de la union: neto y Sharpe 2018+',[(round(float((p.g-cmini('NQ')/PN('NQ').at[p.d.to_numpy(int)]).mean()),3),round((lambda a:a.mean()/a.std()*252**.5)(diario(p).loc[20180101:]),2)) for p in P])
    for m in('ES','YM','RTY'): pass
    tabla(R); a=pd.DataFrame(ALL); a.to_pickle('E:/EdgeLab-turnos/flujo_20261222/tres/diario_nq.pkl'); b=a.loc[20180101:]; print('correlaciones 2018+'); print(b[['V','V_ctx2','ORB(3, 12)','UNION']].corr().round(2).to_string()); y=b.index//10000; print('Sharpe por anio'); print(b.groupby(y).apply(lambda v:v.mean()/v.std()*252**.5)[['V','V_ctx2','ORB(3, 12)','UNION','UNION_comp']].round(1).T.to_string())
