"""Panel diario por sesion desde las grillas M1 (18:00 NY). Tramos: hueco 15:55->18:05, noche 18:05->09:30, dia 09:30->15:55. Cambio de contrato: se resta el salto (roll_nt8). Nada desde 2026-09-30."""
import sys,time,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.metasimu.roll_nt8 import detectar_rolls
G='E:/EdgeLab-turnos/flujo_20261222/cien/m1/'; v2='E:/EdgeLab-turnos/flujo_20261222/datos/m1nt8_v2/'; v1='E:/EdgeLab-rev1206/data/m1nt8/'; import os
def hace(m):
    t0=time.time(); A=np.load(G+m+'.npy',mmap_mode='r'); s=np.load(G+m+'_ses.npy'); n=len(s); C=pd.DataFrame(A[:,:,3]).ffill(axis=1).to_numpy(); O=pd.DataFrame(A[:,:,0]).bfill(axis=1).to_numpy()
    e=pd.DataFrame(dict(ses=s,ap=O[:,5],c930=C[:,929],o930=O[:,930],c1555=C[:,1314],o1000=O[:,960],fin=C[:,-1],hi=np.nanmax(A[:,:,1],1),lo=np.nanmin(A[:,:,2],1),hd=np.nanmax(A[:,930:1315,1],1),ld=np.nanmin(A[:,930:1315,2],1),hn=np.nanmax(A[:,:930,1],1),ln=np.nanmin(A[:,:930,2],1),c1530=C[:,1289],c1200=C[:,1079],v=np.nansum(A[:,:,4],1),vd=np.nansum(A[:,930:1315,4],1)))
    e['salto']=0.
    if m[0]!='D':
        f=(v2 if os.path.exists(v2+f'{m}_M1_nonadj_utc.parquet') else v1)+f'{m}_M1_nonadj_utc.parquet'; D=pd.read_parquet(f,columns=['open','close'],filters=[('datetime','>=',pd.Timestamp('2007-06-01')),('datetime','<',pd.Timestamp('2026-09-30 21:00'))]); i=D.index if isinstance(D.index,pd.DatetimeIndex) else pd.DatetimeIndex(D['datetime']); i=(i.tz_localize('UTC') if i.tz is None else i)-pd.Timedelta(minutes=1); D.index=i.tz_convert('America/New_York').tz_localize(None); D=D.rename(columns=dict(open='o',close='c'))[['o','c']]
        r=detectar_rolls(D,m); k=(r.index+pd.Timedelta(hours=6)).strftime('%Y%m%d').astype(int).to_numpy(); j=np.searchsorted(s,k); ok=j<n; np.add.at(e['salto'].to_numpy(copy=False) if False else (z:=np.zeros(n)),j[ok],r.salto.to_numpy()[ok]); e['salto']=z
        # empalme en medio de la sesion (p. ej. 01:00): la noche contiene el salto; si no, esta en el hueco
        h=((r.index+pd.Timedelta(hours=6)).hour*60+(r.index+pd.Timedelta(hours=6)).minute).to_numpy(); w=np.zeros(n); w[j[ok]]=h[ok]; e['salto_min']=w
    print(m,n,s[0],'rolls',int((e.salto!=0).sum()),round(time.time()-t0,1),flush=True); return e
if __name__=='__main__':
    q={m:hace(m) for m in sys.argv[2:]}; pd.to_pickle(q,f'p{sys.argv[1]}.pkl')
