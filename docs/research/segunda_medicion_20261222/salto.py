from base import *
import json
from edgelab import noticias
ev=noticias.cargar(); t=pd.to_datetime(ev.ts_utc).dt.tz_convert('America/New_York'); prog={}
for f,m in zip(t.dt.strftime('%Y%m%d').astype(int),t.dt.hour*60+t.dt.minute): prog.setdefault(f,[]).append(m)
a=pd.DataFrame(json.load(open('../ideas_desc/subastas_fiscaldata.json'))['data']); a=a[a.closing_time_comp=='01:00 PM']
for f in a.auction_date.str.replace('-','').astype(int): prog.setdefault(f,[]).append(781)
R=[]; rng=np.random.default_rng(7)
for s in SY:
    M=cargar(s); b=M.col(540); P=M.C[:,b:M.col(900)]; r=np.full_like(P,np.nan); r[:,1:]=np.log(P[:,1:]/P[:,:-1])
    bp=np.full_like(r,np.nan); bp[:,1:]=np.abs(r[:,1:]*r[:,:-1]); sg=np.sqrt(np.pi/2*pd.DataFrame(bp.T).rolling(30,min_periods=25).mean().shift(1).to_numpy().T)
    an=M.ses//10000; fin=M.primera(M.O,955,5)
    for k in (4,6):
        for lf in ('ambos','caida'):
            for i in range(len(M.ses)):
                with np.errstate(invalid='ignore'): J=np.flatnonzero(np.abs(r[i,45:346])>k*sg[i,45:346])+45
                for j in J:
                    if any(abs(540+j-m)<=5 for m in prog.get(int(M.ses[i]),())): continue
                    l=-1 if r[i,j]>0 else 1
                    if lf=='caida' and l<0: continue
                    pool=np.flatnonzero(an==an[i]); pool=pool[pool!=i]
                    for H in ('60','cierre'):
                        p0=M.O[:,b+j+2]; p1=M.O[:,b+j+62] if H=='60' else fin; x=l*(p1/p0-1)*1e4
                        if np.isfinite(x[i]): R.append((int(M.ses[i]),s,f'k{k} {lf} {H}',x[i],x[i]-fr(s)/p0[i]*1e4,np.nanmean(x[pool])))
                    break
D=pd.DataFrame(R,columns=['f','s','v','bruto','neto','ctrl']); D.to_pickle('salto.pkl'); D['exc']=D.bruto-D.ctrl
for v,d in D.groupby('v'):
    print(v,fila(d)); g=d[d.f>=20180101].groupby('f').exc.mean(); print('    exceso 18-26 sobre control',round(g.mean(),2),'t',round(g.mean()/g.std()*len(g)**.5,2))
