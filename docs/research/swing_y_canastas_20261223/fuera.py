from base import *
import glob
# diarios que no eligieron la regla: indices previos a 2006 (1990-2005) y ETF sectoriales (solo dias DESC). Entrada al cierre y a la apertura siguiente.
vv=v['vix_close']; vv=vv[~vv.index.duplicated()]
def corre(f,desc,ms='us'):
    d=pd.read_parquet(f); d['fecha']=(pd.to_datetime(d['fecha'].astype(str).str[:10].str.replace('-',''),format='%Y%m%d') if 'fecha' in d else d.index); d=d.set_index('fecha').sort_index(); d.columns=[c.lower() for c in d.columns]; d=d.rename(columns=dict(open='o',high='h',low='l',close='c',volume='v')); d=d[d.index<'2026-10-01']; d=d[(d.h>d.l)]
    if not desc: d=d[d.index<'2006-01-01']
    a=(np.maximum(d.h,d.c.shift())-np.minimum(d.l,d.c.shift())).rolling(20).mean(); rk=lambda s:s.rolling(250,min_periods=60).rank(pct=True); q=[rk((d.h-d.l)/a),rk(-(d.c-d.o)/a),rk(-(d.c-d.c.shift(3))/a)]
    if 'v' in d and (d.v>0).mean()>.9: q.append(rk(d.v/d.v.rolling(20).mean()))
    x=vv.reindex(d.index).ffill(limit=3); 
    if ms=='us': q+=[rk(x/x.shift()),rk(x/x.rolling(10).mean())]
    C=pd.concat(q,axis=1).mean(axis=1); ib=(d.c-d.l)/(d.h-d.l); c1=(d.c.shift(-1)-d.c)/a; o1=(d.c.shift(-1)-d.o.shift(-1))/a; k=(3e-4 if desc else 2e-4)*d.c/a
    if desc:
        fe=d.index.strftime('%Y%m%d').astype(int).to_numpy(); ok=particion(fe)>0; ok&=np.r_[ok[1:],False]
    else: ok=np.ones(len(d),bool)
    return pd.DataFrame(dict(C=C,ib=ib,R=q[0],P=(x/x.rolling(10).mean()).fillna(0),d=d.c-d.c.shift(),c1=(c1-k),o1=(o1-k),ok=ok),index=d.index)[ok].dropna()
def T(D,sel,col):
    s=pd.concat([x.loc[sel(x),col] for x in D]); m=s.groupby(s.index.to_period('M')).sum(); al=pd.period_range(min(x.index[0] for x in D),max(x.index[-1] for x in D),freq='M'); 
    al=[p for p in al if any((p==x.index.to_period('M')).any() for x in D[:1])]; m=m.reindex(al).fillna(0); return f'n {len(s):5d} neto {s.mean():+.3f} t {t(m.to_numpy()):5.1f} Sh {m.mean()/m.std()*12**.5:5.2f}'
S=dict(capit=lambda x:(x.C>.7)&(x.ib<.3),ibs_sin=lambda x:(x.C<=.7)&(x.ib<.3),rango=lambda x:(x.R>.7)&(x.ib<.3),panico=lambda x:(x.P>=1.1)&(x.d<0),pan_y_rango=lambda x:(x.P>=1.1)&(x.d<0)&(x.C>.7),pan_sin=lambda x:(x.P>=1.1)&(x.d<0)&(x.C<=.7),capit_sin_pan=lambda x:(x.C>.7)&(x.ib<.3)&~((x.P>=1.1)&(x.d<0)),todos=lambda x:x.ib<9)
P='E:/DatosNT8/pre2006_diario/'; print(sorted(os.listdir(P)))
gr={'US pre2006':[corre(P+f+'.parquet',False) for f in('S&P500','Nasdaq100','DowJones','Russell2000')],'EXT pre2006 sin vix':[corre(P+f+'.parquet',False,'x') for f in('DAX','CAC40','FTSE100','Nikkei225','HangSeng','ASX200')],
 'ETF sectores DESC':[corre(f'E:/EdgeLab-rev1206/data/fabrica_primas_prop/{f}.parquet',True) for f in('XLB','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY')],'EEM/EFA/HYG DESC':[corre(f'E:/EdgeLab-rev1206/data/fabrica_primas_prop/{f}.parquet',True) for f in('EEM','EFA','HYG')]}
for g,D in gr.items():
    print('##',g,D[0].index[0].date(),D[0].index[-1].date())
    for n,s in S.items(): print(f'  {n:8s} cierre->cierre',T(D,s,'c1'),'| apertura->cierre',T(D,s,'o1'))
