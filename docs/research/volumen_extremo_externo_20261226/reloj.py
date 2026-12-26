"""Control del reloj de HistData: retorno de cierre a cierre local contra Yahoo, corriendo la hora. El corrimiento correcto da la correlación más alta. Uso: PYTHONPATH=. python reloj.py <carpeta>"""
import sys,glob,json,numpy as np,pandas as pd
from edgelab.holdout import a5_bloque
D=sys.argv[1]
for n,p,y,tz,b in (("DAX","grxeur","GDAXI","Europe/Berlin",1050),("FTSE","ukxgbp","FTSE","Europe/London",990),("NIKKEI","jpxjpy","N225","Asia/Tokyo",900),("CAC","frxeur","FCHI","Europe/Paris",1050),("HSI","hkxhkd","HSI","Asia/Hong_Kong",960)):
    r=json.load(open(f"{D}/{y}.json"))["chart"]["result"][0]; c=pd.Series(r["indicators"]["quote"][0]["close"],pd.to_datetime(r["timestamp"],unit="s",utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).strftime("%Y%m%d").astype(int)).dropna(); c=c[~c.index.duplicated()]; c=c[[a5_bloque(int(x))=="DESC" for x in c.index]]
    d=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{D}/hd/{p}_*.parquet"))]).drop_duplicates("t").sort_values("t"); o=[]
    for s in (-120,-60,-30,0,30,60,120):
        loc=pd.to_datetime(d.t.to_numpy("i8")*60-5*3600,unit="s").tz_localize("America/New_York",ambiguous="NaT",nonexistent="NaT").tz_convert(tz); m=loc.hour*60+loc.minute; q=(m>b+s-10)&(m<=b+s); h=pd.Series(d.o.to_numpy()[q],loc[q].strftime("%Y%m%d").astype(int)).groupby(level=0).last(); j=pd.concat([h,c],axis=1,keys=["h","c"]).dropna(); f=pd.to_datetime(j.index.astype(str)); k=np.r_[False,(np.diff(f.values)/np.timedelta64(1,"D"))<=5]; z=np.log(j).diff()[k]; z["v"]=f[k].month.isin(range(4,10)); o.append(f"{s:+}: {z.h.corr(z.c):.3f} (verano {z[z.v].h.corr(z[z.v].c):.3f})")
    print(n,len(z)," | ".join(o))
