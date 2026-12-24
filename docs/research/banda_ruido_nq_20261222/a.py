# A (indices) y E (oro): python a.py NQ|ES|YM|RTY|GC
import sys
from base import *
SYM=sys.argv[1]; GC=SYM=='GC'
AP,SIG0,SIG1,SAL,FIN=(500,510,780,805,810) if GC else (570,580,895,955,960)   # minutos NY: apertura, cierre de 1a y ultima senal, salida, fin
ms=cargar(SYM,'2016-06-01' if not GC else '2016-06-01'); b=ms.bip1; fr=friccion_rt_puntos(SYM,'base')
loc=ny(b.ts_ns).tz_localize(None)
m=pd.DataFrame(dict(o=b.open,h=b.high,l=b.low,c=b.close),index=loc)
f=m.resample('5min').agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
pc=f.c.shift(); tr=np.maximum(f.h,pc)-np.minimum(f.l,pc)
f['atr']=tr.rolling(14).mean(); f['sma']=f.c.rolling(16).mean(); f['sma3']=f.sma.shift(3)
f['hh']=f.h.shift(1).rolling(8).max(); f['ll']=f.l.shift(1).rolling(8).min()
f['er']=(f.c-f.c.shift(20)).abs()/f.c.diff().abs().rolling(20).sum()
mi=f.index.hour*60+f.index.minute; f['dia']=f.index.normalize(); f['mi']=mi
r=f[(f.mi>=AP)&(f.mi<FIN)&(f.index.dayofweek<5)].copy()
op=r.groupby('dia').o.first(); ult=r.groupby('dia').c.last(); prev=ult.shift(1)
r['mov']=(r.c/r.dia.map(op)-1).abs()
tab=r.pivot_table(index='dia',columns='mi',values='mov'); sig=tab.rolling(14,min_periods=10).mean().shift(1)
s=sig.stack(); r['sig']=s.reindex(pd.MultiIndex.from_arrays([r.dia,r.mi])).to_numpy()
r['ub']=np.maximum(r.dia.map(op),r.dia.map(prev))*(1+r.sig); r['lb']=np.minimum(r.dia.map(op),r.dia.map(prev))*(1-r.sig)
ultmi=r.groupby('dia').mi.max()
# ATR20 diario y banda, para la variante A5 (stop de RQ5)
g=r.groupby('dia').agg(h=('h','max'),l=('l','min'),c=('c','last')); p=g.c.shift()
atrd=(np.maximum(g.h,p)-np.minimum(g.l,p)).rolling(20,min_periods=3).mean().shift(1)
fechas=np.array([int(d.strftime('%Y%m%d')) for d in op.index]); ok_dia=dict(zip(op.index,desc(fechas)&(fechas>=20180101)&(fechas<=20260930)))
def ns_de(d,minuto): return (d+pd.Timedelta(minutes=int(minuto))).tz_localize('America/New_York').tz_convert('UTC').as_unit('ns').value
def sim(en,lado,stop,obj,trail,fin):
    ar=lambda x: None if x is None else np.array([x],float)
    pnl,sal=L.salidas(ms,np.array([en]),np.array([lado]),stop=ar(stop),tgt=ar(obj),fin=np.array([fin]),trail=ar(trail))
    return float(pnl[0]),int(sal[0])
dias={d:x for d,x in r.groupby('dia') if ok_dia.get(d) and ultmi[d]>=SAL}
RQ={}
if not GC:
    T=pd.read_pickle(OUT+'rq5.pkl'); T=T[T.mercado==SYM]
    for x in T.itertuples():
        t=pd.Timestamp(int(x.t),unit='s',tz='UTC') if x.t<1e11 else pd.Timestamp(int(x.t),unit='ns',tz='UTC')
        RQ[t.tz_convert('America/New_York').tz_localize(None).normalize()]=(t,x.lado,x.riesgo)
rng=np.random.default_rng(1)
res={}; pl_t={}
VARS=['E1'] if GC else ['A1','A2','A3','A4','A5']
horas=np.arange(SIG0,SIG1+1,5)
for v in VARS:
    ops=[]; azar=[]
    for d,x in dias.items():
        fin=ns_de(d,SAL); libre=0; adentro=True
        if v=='A4':
            if d not in RQ: continue
            t,lado,riesgo=RQ[d]
            en=t.as_unit('ns').value+60*10**9; i=np.searchsorted(b.ts_ns,en)
            if i>=len(b.ts_ns) or en>=fin: continue
            tloc=t.tz_convert('America/New_York').tz_localize(None).floor('5min')-pd.Timedelta('5min')
            atr=f.atr.asof(tloc); cand=[(en,int(lado),riesgo,None,3.5*atr)]
        else: cand=None
        if cand is None:
            for row in x.itertuples():
                cierre=row.mi+5
                if row.c<=row.ub and row.c>=row.lb: adentro=True
                if cierre<SIG0 or cierre>SIG1 or not np.isfinite(row.sig) or not np.isfinite(row.atr): continue
                en=ns_de(d,cierre)
                if en<libre or not adentro: continue
                lado=0
                for s_ in (1,-1):
                    band = row.c>row.ub if s_>0 else row.c<row.lb
                    if not band: continue
                    if v!='A3':
                        trend = (row.c>row.sma and row.sma>row.sma3 and row.c>row.hh) if s_>0 else (row.c<row.sma and row.sma<row.sma3 and row.c<row.ll)
                        if not trend or (v!='A2' and not row.er>0.40): continue
                    lado=s_
                if not lado: continue
                if v=='A5':
                    dd=max(0.45*atrd[d],0.5*row.sig*op[d]); stop,obj,trail=dd,2*dd,None
                else: stop,obj,trail=2*row.atr,None,3.5*row.atr
                pnl,sal=sim(en,lado,stop,obj,trail,fin); libre=sal+1; adentro=False
                ops.append((d,en,lado,stop,obj,trail,fin,pnl))
        else:
            en,lado,stop,obj,trail=cand[0]; pnl,sal=sim(en,lado,stop,obj,trail,fin); ops.append((d,en,lado,stop,obj,trail,fin,pnl))
    q=pd.DataFrame(ops,columns=['d','en','lado','stop','obj','trail','fin','pnl'])
    q['fecha']=[int(d.strftime('%Y%m%d')) for d in q.d]; q['mercado']=SYM
    q['Rb']=q.pnl/q.stop; q['costo']=fr/q.stop; q['R']=q.Rb-q.costo; q['bruto']=q.Rb; q['puntos']=q.pnl; q['unidad']='R'
    # placebos: lado contrario (para lado al azar) y 16 horas al azar del mismo dia con las mismas salidas
    otro=[]; alt=np.zeros((len(q),16))
    for k,o_ in enumerate(q.itertuples()):
        ob=None if o_.obj is None or not np.isfinite(o_.obj) else o_.obj; tl=None if o_.trail is None or not np.isfinite(o_.trail) else o_.trail
        otro.append(sim(o_.en,-o_.lado,o_.stop,ob,tl,o_.fin)[0]/o_.stop)
        hs=rng.choice(horas,16,replace=False)
        for j,h in enumerate(hs): alt[k,j]=sim(ns_de(o_.d,h),o_.lado,o_.stop,ob,tl,o_.fin)[0]/o_.stop
    q['Rb_otro']=otro
    res[v]=q.drop(columns='d'); pl_t[v]=alt-q.costo.to_numpy()[:,None]
    guardar(q,f'{v}_{SYM}')
    print(SYM,v,{k:(round(float(z),3) if k!='n' else z) for k,z in resumen(q).items()},'azar_hora',round(float(pl_t[v].mean()),3),flush=True)
pd.to_pickle((res,pl_t),OUT+f'a_{SYM}.pkl')
