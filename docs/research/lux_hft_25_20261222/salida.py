import sys; sys.path[:0]=['E:/EdgeLab-turnos/flujo_20261222/hft_lux','E:/EdgeLab-turnos/flujo_20261222/ideas_cola']
import numpy as np,pandas as pd,numba as nb
import hl; from base import cargar,L
from edgelab.holdout import a5_bloque
O='E:/EdgeLab-turnos/flujo_20261222/'; H72=72*3600*10**9; T1=.25
ms=cargar('NQ','2017-12-15'); b=ms.bip1; ts,o,h,l,c=b.ts_ns,b.open,b.high,b.low,b.close
ny=pd.to_datetime(ts,utc=True).tz_convert('America/New_York').tz_localize(None); ses=(ny+pd.Timedelta('6h')).strftime('%Y%m%d').astype(int).to_numpy(); u,iv=np.unique(ses,return_inverse=True); okd=np.array([a5_bloque(int(x))=='DESC' for x in u])[iv]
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
    d=pd.DataFrame(dict(t=ts,o=o,h=h,l=l,c=c,s=ses,k=ts//(tf*hl.MIN)))[okd]; g=d.groupby('k',sort=True).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),s=('s','last')); B={k:g[k].to_numpy(float) for k in 'ohlc'}; B['session']=g.s.to_numpy(); z=hl.detectar(B)
    t0=(g.index.to_numpy()[z['i']]+1)*tf*hl.MIN; near=np.where(z['d']<0,z['bot'],z['top']); far=np.where(z['d']<0,z['top'],z['bot']); s=np.argsort(t0,kind='stable'); t0,dd,near,far=t0[s],z['d'][s].astype(np.int64),near[s],far[s]; Z[tf]=(t0,dd,near,far,toque(ts,h,l,t0,dd,near,H72)); print(tf,'zonas',len(t0),flush=True)
OP={}
q=pd.read_pickle(O+'ideas_cola/a_NQ.pkl')[0]['A2']; p,sal=L.salidas(ms,q.en.to_numpy(),q.lado.to_numpy(),stop=q.stop.to_numpy(),fin=q.fin.to_numpy(),trail=q.trail.to_numpy()); print('A2 base max dif',np.abs(p-q.pnl).max()); OP['A2']=(q.en.to_numpy(),sal,q.lado.to_numpy(),p,q.stop.to_numpy(),q.fecha.to_numpy())
r=pd.read_pickle(O+'ideas_cola/rq5.pkl'); r=r[r.mercado=='NQ']; en=(r.t.to_numpy()*1e9).astype(np.int64)
F=lambda hm:np.array([(pd.Timestamp(str(int(f)))+pd.Timedelta(minutes=hm)).tz_localize('America/New_York').tz_convert('UTC').value for f in r.fecha])
best=min(((e0,f0) for e0 in (0,60) for f0 in (955,959,960)),key=lambda k:np.abs(L.salidas(ms,en+k[0]*10**9,r.lado.to_numpy(),stop=r.stop.to_numpy(),tgt=r.obj.to_numpy(),fin=F(k[1]))[0]/r.stop.to_numpy()-r.Rb.to_numpy()).mean())
p,sal=L.salidas(ms,en+best[0]*10**9,r.lado.to_numpy(),stop=r.stop.to_numpy(),tgt=r.obj.to_numpy(),fin=F(best[1])); dif=np.abs(p/r.stop.to_numpy()-r.Rb.to_numpy()); print('RQ5 convención',best,'dif R media',dif.mean().round(4),'>0,05:',(dif>.05).sum(),'de',len(r)); OP['RQ5']=(en+best[0]*10**9,sal,r.lado.to_numpy(),p,r.stop.to_numpy(),r.fecha.to_numpy())
for k in 'TR': d=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl'); OP[k]=(d.entry_time_utc.to_numpy(np.int64),d.exit_time_utc.to_numpy(np.int64),d.side.to_numpy(),d.pnl_pts.to_numpy(float),(d.bruto.std()*d.entry_price/1e4).to_numpy(float),d.fecha.to_numpy())
@nb.njit
def camino(ts,o,h,l,en,sal,s):      # máximo a favor alcanzado antes del minuto de salida
    r=np.empty(len(en)); e=np.empty(len(en))
    for q in range(len(en)):
        i=np.searchsorted(ts,en[q]); e[q]=o[i]; m=0.
        while i<len(ts) and ts[i]<sal[q]: m=max(m,(h[i]-e[q]) if s[q]>0 else (e[q]-l[i])); i+=1
        r[q]=m
    return r,e
rng=np.random.default_rng(0); R=[]
for n,(en,sal,s,p,rk,f) in OP.items():
    assert all(a5_bloque(int(x))=='DESC' for x in np.unique(f)); mf,e=camino(ts,o,h,l,en,sal,s)
    for tf,(t0,d,near,far,tt) in Z.items():
        for mn in (.5,1.):
            D=np.full((len(en),2),np.nan)
            for q in range(len(en)):
                a,z=np.searchsorted(t0,[en[q]-H72,en[q]+1]); k=np.arange(a,z); k=k[(d[k]==-s[q])&(tt[k]>=en[q])]
                x=(near[k]-e[q])*s[q]; w=x>=mn*rk[q]
                if w.any(): j=np.flatnonzero(w)[np.argmin(x[w])]; D[q]=x[j],(far[k[j]]-e[q])*s[q]
            v=np.isfinite(D[:,0]); 
            for pr in (0,.25,.5,1.):
                dist=np.where(v,D[:,0]+pr*(D[:,1]-D[:,0]),np.nan); 
                def g(x): return np.where(mf[v]>=x*rk[v]+T1,x*rk[v]-p[v],0.)/rk[v]
                x=dist[v]/rk[v]; real=g(x); pl=np.array([g(rng.permutation(x)).mean() for _ in range(300)]); dia=pd.Series(real).groupby(f[v]).sum(); y=f[v]>=20220101
                for md,w in (('entero',1.),('mitad',.5)): R.append(dict(regla=n,tf=tf,min_R=mn,prof=pr,modo=md,n=int(v.sum()),dist_R=np.median(x),llega=(mf[v]>=x*rk[v]+T1).mean(),base=(p[v]/rk[v]).mean(),dif=real.mean()*w,t=dia.mean()/dia.std()*len(dia)**.5,dif22=real[y].mean()*w,falso=pl.mean()*w,p_falso=(np.sum(pl>=real.mean())+1)/301))
R=pd.DataFrame(R); R.to_csv('salida.csv',index=False); pd.set_option('display.width',220); E=R[R.modo=='entero']
print('celdas',len(R),'| mejoran la base',(E.dif>0).sum(),'de',len(E),'| t>2:',(E.t>2).sum(),'| ganan al falso p<0,05:',(E.p_falso<.05).sum(),'| las dos:',((E.t>2)&(E.p_falso<.05)).sum())
print(E[E.prof==.25].round(3).drop(columns='modo').to_string(index=False)); print(E.groupby(['regla','prof'])[['dif','falso','p_falso','llega']].mean().round(3).to_string())
