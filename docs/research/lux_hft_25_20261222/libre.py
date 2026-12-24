import sys; sys.path[:0]=['E:/EdgeLab-turnos/flujo_20261222/hft_lux','E:/EdgeLab-turnos/flujo_20261222/ideas_cola']
import numpy as np,pandas as pd,numba as nb
import hl; from base import cargar
from edgelab.holdout import a5_bloque
O='E:/EdgeLab-turnos/flujo_20261222/'; H72=72*3600*10**9; S,per=sys.argv[1],sys.argv[2]; rng=np.random.default_rng(0)
ms=cargar(S,'2006-01-01' if per=='06' else '2017-12-15'); b=ms.bip1; ts,o,h,l,c=b.ts_ns,b.open,b.high,b.low,b.close
if per=='06': n=np.searchsorted(ts,pd.Timestamp('2018-01-02').value); ts,o,h,l,c=ts[:n],o[:n],h[:n],l[:n],c[:n]
ny=pd.to_datetime(ts,utc=True).tz_convert('America/New_York').tz_localize(None); x=ny+pd.Timedelta('6h'); ses=(x.year*10000+x.month*100+x.day).to_numpy(); u,iv=np.unique(ses,return_inverse=True); okd=np.array([a5_bloque(int(x))=='DESC' for x in u])[iv]
@nb.njit
def toque(ts,h,l,t0,d,near,vida):
    r=np.empty(len(t0),np.int64)
    for q in range(len(t0)):
        i=np.searchsorted(ts,t0[q]); e=t0[q]+vida; r[q]=e
        while i<len(ts) and ts[i]<e:
            if (d[q]<0 and h[i]>=near[q]) or (d[q]>0 and l[i]<=near[q]): r[q]=ts[i]; break
            i+=1
    return r
Z={}
for tf in (5,15,60):
    d=pd.DataFrame(dict(o=o,h=h,l=l,c=c,s=ses,k=ts//(tf*hl.MIN)))[okd]; g=d.groupby('k',sort=True).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),s=('s','last')); B={k:g[k].to_numpy(float) for k in 'ohlc'}; B['session']=g.s.to_numpy(); z=hl.detectar(B)
    t0=(g.index.to_numpy()[z['i']]+1)*tf*hl.MIN; near=np.where(z['d']<0,z['bot'],z['top']); s=np.argsort(t0,kind='stable'); t0,dd,near=t0[s],z['d'][s].astype(np.int64),near[s]; Z[tf]=(t0,dd,near,toque(ts,h,l,t0,dd,near,H72))
OP={}
if per=='06': q=pd.read_pickle(O+f'iterar/a1/A2_{S}_0617.pkl')
else: q=pd.read_pickle(O+f'ideas_cola/a_{S}.pkl')[0]['A2']
OP['A2']=(q.en.to_numpy(),q.lado.to_numpy(),q.stop.to_numpy(),q.Rb.to_numpy(),q.fecha.to_numpy())
if S=='NQ' and per=='18':
    r=pd.read_pickle(O+'ideas_cola/rq5.pkl'); r=r[r.mercado=='NQ']; OP['RQ5']=((r.t.to_numpy()*1e9).astype(np.int64),r.lado.to_numpy(),r.stop.to_numpy(),r.Rb.to_numpy(),r.fecha.to_numpy())
    d=pd.read_pickle('E:/EdgeLab-turnos/modulos/T.pkl'); rk=(d.bruto.std()*d.entry_price/1e4).to_numpy(float); OP['T']=(d.entry_time_utc.to_numpy(np.int64),d.side.to_numpy(),rk,d.pnl_pts.to_numpy()/rk,d.fecha.to_numpy())
for n,(en,s,rk,R,f) in OP.items():
    assert all(a5_bloque(int(x))=='DESC' for x in np.unique(f)); e=o[np.searchsorted(ts,en)]; Q=[]
    for a in range(len(en)): i,j=np.searchsorted(ts,[en[a]-H72,en[a]]); Q.append(((h[i:j].max()-e[a]) if s[a]>0 else (e[a]-l[i:j].min()))/rk[a])
    lugar=np.array(Q)>=.5
    for tf in (5,15,60):
        t0,d,near,tt=Z[tf]; w=np.zeros(len(en),bool)
        for a in range(len(en)): i,j=np.searchsorted(t0,[en[a]-H72,en[a]+1]); k=np.arange(i,j); w[a]=((d[k]==-s[a])&(tt[k]>=en[a])&((near[k]-e[a])*s[a]>=.5*rk[a])).any()
        dif=R[~w].mean()-R[w].mean(); y=f//10000; pl=[]
        G=[np.flatnonzero(y==v) for v in np.unique(y)]
        for _ in range(2000):
            m=w.copy()
            for g in G: m[g]=rng.permutation(w[g])
            pl.append(R[~m].mean()-R[m].mean())
        cel=lambda m:f'{R[m].mean():+.3f} (n{m.sum()})' if m.sum()>4 else f'n{m.sum()}'
        print(f'{S} {per} {n} tf{tf}: libre {cel(~w)} con zona {cel(w)} dif {dif:+.3f} p {(np.sum(np.array(pl)>=dif)+1)/2001:.4f} | con lugar al extremo: libre {cel(~w&lugar)} zona {cel(w&lugar)} | en extremo: libre {cel(~w&~lugar)} zona {cel(w&~lugar)}',flush=True)
    print(f'   {S} {per} {n}: en extremo {cel(~lugar)} con lugar {cel(lugar)}')
    pd.DataFrame(dict(en=en,fecha=f,Rb=R,lugar=lugar)).to_pickle(f'libre_{n}_{S}_{per}.pkl')
