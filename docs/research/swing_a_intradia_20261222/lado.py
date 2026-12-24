import sys,numpy as np,pandas as pd
from edgelab.sdk import senales as S
from edgelab.holdout import a5_bloque
O='E:/EdgeLab-turnos/flujo_20261222/'; rng=np.random.default_rng(0)
A=pd.read_pickle(O+'ideas_cola/a_NQ.pkl')[0]['A2']; B=pd.read_pickle(O+'ideas_cola/series_b.pkl'); U={}
U['A2_NQ']=A[['fecha','mercado','lado','R']]
for s in ('NQ','ES','YM','RTY'): U['RQ5_'+s]=B[('RQ5',s)][['fecha','mercado','lado','R']]
for k in ('SOM','FRANKLIN'): U[k]=pd.concat([B[(k,s)][['fecha','mercado','lado','R']] for s in ('NQ','ES','YM','RTY')])
for k in 'TR': d=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl'); U[k]=pd.DataFrame(dict(fecha=d.fecha,mercado='NQ',lado=d.side,R=d.neto/d.bruto.std()))
SEN=dict(ibs10=lambda M:S.ibs(M,.10),ibs20=lambda M:S.ibs(M,.20),c2_vz=S.c2_vz,estres_vix=S.estres_vix,id08=S.descompresion_vix9d,pre_fomc=S.pre_fomc,cambio_mes=S.cambio_de_mes,caida_fuerte=S.caida_fuerte,prima=S.prima_iv)
G={}
for m in ('NQ','ES','YM','RTY'):
    M=S.cargar(m); assert all(a5_bloque(int(x))=='DESC' for x in M.ses); k=M.ses>=20170601; D=pd.DataFrame(index=M.ses)
    for n,f in SEN.items(): x=f(M); D[n]=np.where(x['valida'],np.where(x['activa'],x['lado'],0),np.nan)
    c=M.primera(M.O,955,5); o=M.previo(c); r=np.log(c/o); r[M.empalme]=np.nan; t=pd.to_datetime(M.ses.astype(str)).to_numpy()   # K68: se anula el retorno del cambio de contrato
    for n in (20,60):
        z=pd.Series(r).rolling(n,min_periods=int(n*.6)).sum().shift(1).to_numpy().copy(); ini=np.r_[np.full(n,np.datetime64('NaT')),t[:-n]]; z[(t-ini)/np.timedelta64(1,'D')>n*2.5]=np.nan; D[f'tend{n}']=np.sign(z)
    G[m]=D[k]; print(m,'activas %',(D[k].abs()>0).mean().round(3).to_dict(),flush=True); del M
F=[]
for u,q in U.items():
    q=q.copy(); q['z']=q.R/q.R.std(); q['f']=q.fecha.astype(int)
    for n in list(SEN)+['tend20','tend60']:
        P=[(q[q.mercado==m],G[m][n]) for m in q.mercado.unique()]
        def est(sh):
            fa,na,co,ns,cs=[],[],[],[],[]
            for d,g in P:
                v=np.roll(g.to_numpy(),sh); s=pd.Series(v,g.index).reindex(d.f).to_numpy(); l=d.lado.to_numpy(); z=d.z.to_numpy()
                fa.append(z[s*l>0]); co.append(z[s*l<0])
                ns.append(z[(s==0)&(l>0)] if n[:4]!='tend' else z[s*l<0]); cs.append(z[(s==0)&(l<0)] if n[:4]!='tend' else z[s*l>0])
            fa,co,ns,cs=map(np.concatenate,(fa,co,ns,cs)); return (fa.mean() if len(fa)>4 else np.nan),(ns.mean() if len(ns)>4 else np.nan),(co.mean() if len(co)>4 else np.nan),(cs.mean() if len(cs)>4 else np.nan),len(fa),len(co)
        a=est(0); N=min(len(g) for _,g in P); pl=np.array([est(int(s))[:4] for s in rng.integers(25,N-25,1000)]); da,dc=a[0]-a[1],a[2]-a[3]; pa,pc=pl[:,0]-pl[:,1],pl[:,2]-pl[:,3]
        rec=[]
        for d,g in P: s=g.reindex(d.f).to_numpy(); w=(s*d.lado.to_numpy()>0)&(d.f.to_numpy()>=20220101); rec.append(d.R.to_numpy()[w])
        rec=np.concatenate(rec); F.append(dict(regla=u,senal=n,n_favor=a[4],favor=a[0],igual_lado_sin=a[1],dif=da,p=(np.sum(pa>=da)+1)/(np.isfinite(pa).sum()+1) if np.isfinite(da) else np.nan,n_contra=a[5],contra=a[2],dif_contra=dc,p_contra=(np.sum(pc<=dc)+1)/(np.isfinite(pc).sum()+1) if np.isfinite(dc) else np.nan,R22=rec.mean() if len(rec) else np.nan,n22=len(rec)))
F=pd.DataFrame(F).round(3); F.to_csv('lado.csv',index=False); pd.set_option('display.width',230)
p=pd.concat([F.p,F.p_contra]).dropna().sort_values().to_numpy(); m=len(p); print('celdas',m,'BH 10%: pasan',int(max([i+1 for i in range(m) if p[i]<=.1*(i+1)/m],default=0)),'p<0,05:',(p<.05).sum(),'esperadas',round(.05*m,1))
print(F.sort_values('p').head(14).to_string(index=False)); print(F.sort_values('p_contra').head(8).to_string(index=False)); print('dif media por señal'); print(F.groupby('senal')[['dif','dif_contra']].mean().round(3).T.to_string())
