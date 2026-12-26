"""Cripto por horas (DESC): vuelta tras el vencimiento de Deribit de las 08:00 UTC, compra de 21:00 UTC tras una sesión roja de EE. UU. y vuelta/continuación tras 15:00-16:00 NY. Costo 10 pb ida y vuelta (y 4 pb como orden pasiva). Uso: PYTHONPATH=. python cripto.py"""
import glob,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab import holdout
from informe import ver
F=[]; tt=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>9 else np.nan; R={}
for k in ("BTCUSDT","ETHUSDT","SOLUSDT"):
    d=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"data/cripto_1h_desc/{k}_*.parquet"))]).sort_index(); d=d[~d.index.duplicated()]; dd=[holdout.a5_bloque(int(x))=="DESC" for x in d.index.strftime("%Y%m%d")]; d=d[dd]; O=d.o.asfreq("h"); O.index=O.index.tz_localize(None) if O.index.tz else O.index
    ny=O.index.tz_localize("UTC").tz_convert("America/New_York"); ho=O.index.hour; r=lambda a,b:O.shift(-b)/O.shift(-a)-1          # del inicio de la hora a al de la hora b
    for pre in (1,2):
        for th in (0,.005,.01):
            for h in (4,6):
                q=(ho==8); s=-np.sign(r(-pre,0)); g=(s*r(0,h))[q&(r(-pre,0).abs()>th)].dropna(); w=g.index.dayofweek==4; R.setdefault(("DERIBIT viernes",pre,th,h),[]).append(g[w]); R.setdefault(("DERIBIT otros dias",pre,th,h),[]).append(g[~w])
    for th in (0,.005,.015):
        for h in (2,5): q=(ho==21)&(O.index.dayofweek<5); R.setdefault(("21UTC tras dia rojo",0,th,h),[]).append(r(0,h)[q&(r(-7,0)<-th)].dropna()); R.setdefault(("21UTC tras dia verde (control)",0,th,h),[]).append(r(0,h)[q&(r(-7,0)>th)].dropna())
    for th in (.005,.01):
        for h in (2,3): q=(ny.hour==16)&(ny.dayofweek<5); R.setdefault(("16NY sigue la ultima hora",0,th,h),[]).append((np.sign(r(-1,0))*r(0,h))[q&(r(-1,0).abs()>th)].dropna())
for (n,p,th,h),L in R.items():
    x=pd.concat(L,axis=1).mean(axis=1); a,b=x[x.index.year<=2023],x[x.index.year>2023]; F.append(dict(regla=n,previa=p,umbral=th,horas=h,ops=sum(map(len,L)),dias=len(x),bruto_pb=x.mean()*1e4,t=tt(x),neto10=x.mean()*1e4-10,neto4=x.mean()*1e4-4,hasta23=a.mean()*1e4,desde24=b.mean()*1e4))
ver(F); print("variantes",len(F))
