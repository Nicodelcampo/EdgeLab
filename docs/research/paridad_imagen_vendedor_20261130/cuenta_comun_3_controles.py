import sys; sys.path[:0]=['tools','.']
import pandas as pd,numpy as np,csv,collections,paridad_imagen_vendedor_20261130 as t
r=pd.DataFrame(csv.DictReader(open('E:/DatosNT8/fundedsync_original/cartera_CT2.csv',encoding='utf-8-sig')))
a,b=r['Entry name'].str.split('_').str[0],r['Exit name'].str.split('_').str[0]; print('PRODUCTO: filas cuya salida es de otro modulo',round((a!=b).mean(),3)); print((a!=b).groupby(a).mean().round(2).to_dict())
O=[pd.read_pickle(f'E:/EdgeLab-turnos/modulos/op21_{k}.pkl').assign(m=k) for k in t.MODULOS]; O=pd.concat(O,ignore_index=True)
def fifo(O):
    ev=pd.concat([pd.DataFrame(dict(ts=O.entry_time_utc,s=O.side*O.qty,px=O.entry_price,m=O.m,k=1)),pd.DataFrame(dict(ts=O.exit_time_utc,s=-O.side*O.qty,px=O.exit_price,m=O.m,k=0))]).sort_values(['ts','k'],kind='stable')
    q=collections.deque(); R=[]
    for ts,s,px,m in zip(ev.ts.values,ev.s.values,ev.px.values,ev.m.values):
        s=int(s)
        while s and q and q[0][0]*s<0:
            l=q[0]; n=min(abs(s),abs(l[0])); sg=1 if l[0]>0 else -1; R.append((ts,l[2],(px-l[1])*sg*n*20,l[2]!=m)); l[0]-=sg*n; s+=sg*n
            if l[0]==0: q.popleft()
        if s: q.append([s,px,m])
    return pd.DataFrame(R,columns=['ts','m','p','mez'])
cal=pd.bdate_range('2021-09-01','2026-04-30')
def dia(R): 
    d=pd.to_datetime(R.ts,unit='ns',utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None).dt.normalize(); return R.assign(d=d).pivot_table(index='d',columns='m',values='p',aggfunc='sum').reindex(cal).fillna(0.)
P=O.assign(ts=O.exit_time_utc,p=O.pnl_pts*O.qty*20); prop=dia(P); R=fifo(O); f=dia(R); print('REPLICA mezclada',round(R.mez.mean(),3))
A={'A1','S','V','W','T','Z','E'}
def bund(O): return pd.concat([dia(fifo(O[O.m.isin(A)])),dia(fifo(O[~O.m.isin(A)]))],axis=1)
AB=bund(O); U=bund(O.assign(qty=1)); rng=np.random.default_rng(7)
azar=[]
for _ in range(20):
    G=set(rng.permutation(t.MODULOS)[:7]); azar.append(pd.concat([dia(fifo(O[O.m.isin(G)])),dia(fifo(O[~O.m.isin(G)]))],axis=1))
sinT=pd.concat([dia(fifo(O[O.m.isin(A-{'T'})])),dia(fifo(O[~O.m.isin(A|{'Q'})]))],axis=1)
pts=pd.read_csv(t.PUNTOS); F=[]
for m,g in pts.groupby('modulo'):
    x,n=g.x_px.values,g.nivel_grilla.values; z=dict(m=m)
    for nm,S in (('propia',prop),('una_cuenta',f),('por_bundle',AB),('bundle_1c',U),('bundle_sinTQ',sinT)):
        if m in S: e=t._medir(x,n,S[m]); z[nm]=e['r_dmes']; 
    e=t._medir(x,n,AB[m]); z.update(nivel=e['r_nivel'],usd_unidad=e['escala'],rmse=e['rmse_unid']); z['particion_azar_p95']=np.nanpercentile([t._medir(x,n,S[m])['r_dmes'] for S in azar],95)
    z['otro_modulo_p95']=np.nanpercentile([t._medir(x,n,AB[k])['r_dmes'] for k in t.MODULOS if k!=m],95); F.append(z)
F=pd.DataFrame(F); pd.set_option('display.width',230); print(F.round(2).to_string(index=False)); q=F[F.m!='C']; print(q.mean(numeric_only=True).round(3).to_string()); print('particiones al azar, media',np.round(sorted([np.mean([t._medir(g.x_px.values,g.nivel_grilla.values,S[m])['r_dmes'] for m,g in pts.groupby('modulo') if m!='C']) for S in azar]),3))
E_,V_=[],[]
for m,g in pts.groupby('modulo'):
    if m=='C': continue
    E_.append(AB[m][AB.index>=t.fecha_px(t.X_INICIO)].cumsum().reindex(t.fecha_px(g.x_px.values),method='ffill').fillna(0).values); V_.append(g.nivel_grilla.values)
E_,V_=np.concatenate(E_),np.concatenate(V_); b=E_@V_/(E_@E_); print('escala unica USD/unidad',round(1/b),'R2',round(1-((V_-b*E_)**2).sum()/((V_-V_.mean())**2).sum(),3))
AB.to_pickle('E:/EdgeLab-turnos/modulos/bundle.pkl')
