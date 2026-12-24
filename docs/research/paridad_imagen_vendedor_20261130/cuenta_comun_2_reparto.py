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
sinTQ=dia(fifo(O[~O.m.isin(['T','Q'])]))
pts=pd.read_csv(t.PUNTOS); F=[]
for m,g in pts.groupby('modulo'):
    x,n=g.x_px.values,g.nivel_grilla.values; z=dict(m=m)
    for nm,S in (('propia',prop),('cuenta',f),('cuenta_sinTQ',sinTQ)):
        if m in S: e=t._medir(x,n,S[m]); z[nm+'_mes']=e['r_dmes']; z[nm+'_niv']=e['r_nivel']; z[nm+'_esc']=e['escala']
    z['nulo95']=np.nanpercentile([t._medir(x,n,f[k])['r_dmes'] for k in t.MODULOS if k!=m],95); F.append(z)
pd.set_option('display.width',230); print(pd.DataFrame(F).round(2).to_string(index=False))
f.to_pickle('E:/EdgeLab-turnos/modulos/cuenta.pkl'); prop.to_pickle('E:/EdgeLab-turnos/modulos/propia.pkl')
