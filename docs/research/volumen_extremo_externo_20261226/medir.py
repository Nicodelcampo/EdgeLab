"""«Contra ayer con volumen extremo» en índices que no la eligieron. Precio: aperturas de minuto de HistData (sólo DESC); volumen: diario de Yahoo. Uso: PYTHONPATH=. python medir.py <carpeta con *.json de Yahoo y hd/*.parquet>"""
import sys,glob,json,numpy as np,pandas as pd
from edgelab.holdout import a5_bloque
from edgelab.sdk.fichas import costo_puntos
D=sys.argv[1]; t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>5 else np.nan
# costo ida y vuelta en puntos: Nikkei canónico; el resto SUPUESTO (diferencia de CFD más un punto)
MK=dict(DAX=("grxeur","GDAXI","Europe/Berlin",541,1049,2.5),FTSE=("ukxgbp","FTSE","Europe/London",481,989,2.),NIKKEI=("jpxjpy","N225","Asia/Tokyo",541,899,costo_puntos("NKD","base")),CAC=("frxeur","FCHI","Europe/Paris",541,1049,2.),HSI=("hkxhkd","HSI","Asia/Hong_Kong",571,959,10.))
def yahoo(y):
    r=json.load(open(f"{D}/{y}.json"))["chart"]["result"][0]; d=pd.DataFrame(r["indicators"]["quote"][0]); d["ses"]=pd.to_datetime(r["timestamp"],unit="s",utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).strftime("%Y%m%d").astype(int); d=d.drop_duplicates("ses").set_index("ses"); return d[[a5_bloque(int(x))=="DESC" for x in d.index]]
def minutos(p,tz,a,b):
    d=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{D}/hd/{p}_*.parquet"))]).drop_duplicates("t").sort_values("t"); loc=pd.to_datetime(d.t.to_numpy("i8")*60-5*3600,unit="s").tz_localize("America/New_York",ambiguous="NaT",nonexistent="NaT").tz_convert(tz); d=d.assign(ses=loc.strftime("%Y%m%d"),m=loc.hour*60+loc.minute).dropna(); d["ses"]=d.ses.astype(int)
    s=d[(d.m>=a-1)&(d.m<=b)]; g=s.groupby("ses").o.agg(H="max",L="min"); g["A"]=s[(s.m>=a)&(s.m<=a+5)].groupby("ses").o.first(); g["A5"]=s[(s.m>=a+5)&(s.m<=a+10)].groupby("ses").o.first(); g["C"]=s[s.m>=b-5].groupby("ses").o.last(); return g[[a5_bloque(int(x))=="DESC" for x in g.index]].dropna(),None
def regla(g,v,c,mov=.3,vol=1.6,p=.7):
    g=g.join(v.rename("V"),how="inner"); f=pd.to_datetime(g.index.astype(str)); cont=np.r_[False,(np.diff(f.values)/np.timedelta64(1,"D"))<=5]; pc=g.C.shift(1).where(cont); tr=np.maximum(g.H,pc.fillna(g.H))-np.minimum(g.L,pc.fillna(g.L)); u=tr.shift(1).rolling(20,min_periods=15).mean(); w=u/g.C.shift(1); pct=w.rolling(250,min_periods=100).rank(pct=True); V=g.V.where(g.V>0); rv=(V/V.shift(1).rolling(20,min_periods=15).mean()).shift(1).where(cont); ay=((g.C-g.A)/u).shift(1).where(cont)
    x=pd.DataFrame(dict(b=-np.sign(ay)*(g.C-g.A)/u,b5=-np.sign(ay)*(g.C-g.A5)/u if "A5" in g else np.nan,c=c/u,ay=ay,rv=rv,alta=pct>p,ok=pct.notna(),venc=[a.weekday()==4 and 15<=a.day<=21 for a in f]),g.index); x["venc"]=x.venc.shift(1,fill_value=False); x=x[x.ok&x.b.notna()&x.rv.notna()&(x.ay.abs()>mov)]; e=x.rv>vol
    return {"REGLA":x[e&x.alta],"sin volumen, vol alta":x[~e&x.alta],"extremo, vol baja":x[e&~x.alta],"extremo, toda vol":x[e]}
def fila(n,R,k,q=1,col="b",f=None):
    z=[(lambda y:(y[col]-q*y.c)[f(y) if f else slice(None)])(r[k]) for r in R]; x=pd.concat(z,axis=1).mean(axis=1).sort_index(); br=pd.concat([(lambda y:y[col][f(y) if f else slice(None)])(r[k]) for r in R],axis=1).mean(axis=1).mean(); a,b=x[x.index<20200000],x[x.index>=20200000]
    print(f"{n:30} dias {len(x):4} bruto {br:+.3f} neto {x.mean():+.3f} t {t(x):4.1f} | <2020 {a.mean():+.3f} ({len(a)}) >=2020 {b.mean():+.3f} ({len(b)}) | sin10 {x.sort_values()[:-10].mean() if len(x)>15 else np.nan:+.3f} mediana {x.median():+.3f} gana {(x>0).mean():.0%}"); return x
Y={k:yahoo(v[1]) for k,v in MK.items()}; H={}
for k,(p,_,tz,a,b,c) in MK.items():
    H[k],_=minutos(p,tz,a,b); y=Y[k][["open","high","low","close"]].reindex(H[k].index); malo=(H[k].C/y.close-1).abs()>.2      # HistData trae otro índice en «DAX» de 06/2020 a 2023: esos días van con Yahoo
    H[k].loc[malo,["A","A5","H","L","C"]]=y.loc[malo,["open","open","high","low","close"]].to_numpy(); H[k]=H[k].dropna(); print(k,"dias",len(H[k]),H[k].index.min(),"| reemplazados por Yahoo",int(malo.sum()),"| costo",round(c,2))
R={k:regla(H[k],Y[k].volume,v[5]) for k,v in MK.items()}; P3=["DAX","FTSE","NIKKEI"]; print("\n== PRINCIPAL: DAX+FTSE+NIKKEI"); L=[R[k] for k in P3]
for k in ("REGLA","sin volumen, vol alta","extremo, vol baja","extremo, toda vol"): fila(k,L,k)
fila("REGLA sin DAX",[R["FTSE"],R["NIKKEI"]],"REGLA"); fila("REGLA costo doble",L,"REGLA",2); fila("REGLA 5 min tarde",L,"REGLA",1,"b5"); fila("REGLA sin víspera vencimiento",L,"REGLA",f=lambda y:~y.venc); fila("REGLA ayer bajó (compra)",L,"REGLA",f=lambda y:y.ay<0); fila("REGLA ayer subió (venta)",L,"REGLA",f=lambda y:y.ay>0)
print("\n== por mercado"); [fila(k,[R[k]],"REGLA") for k in MK]; fila("CAC+HSI",[R["CAC"],R["HSI"]],"REGLA"); X=fila("los cinco",list(R.values()),"REGLA"); fila("los cinco sin volumen",list(R.values()),"sin volumen, vol alta")
print("\n== vecinas (3 principales)"); W=[]
for m in (.2,.3,.5):
    for vo in (1.3,1.5,1.6,1.8,2.):
        for p in (.6,.7,.8):
            x=pd.concat([(lambda y:y.b-y.c)(regla(H[k],Y[k].volume,MK[k][5],m,vo,p)["REGLA"]) for k in P3],axis=1).mean(axis=1); W.append((m,vo,p,len(x),x.mean(),t(x)))
W=pd.DataFrame(W,columns="mov vol p dias neto t".split()); print("ganan",(W.neto>0).sum(),"de",len(W),"media",round(W.neto.mean(),3)); print(W.groupby("vol")[["dias","neto","t"]].mean().round(3).to_string())
print("\n== traducción de la regla: ETF de EE.UU., sólo Yahoo, sin costo"); E={}
for y in ("SPY","QQQ","DIA","IWM","MDY"): d=yahoo(y); E[y]=regla(pd.DataFrame(dict(A=d.open,C=d.close,H=d.high,L=d.low)).dropna(),d.volume,0.)
fila("SPY QQQ DIA IWM",[E[k] for k in ("SPY","QQQ","DIA","IWM")],"REGLA"); fila("idem sin volumen",[E[k] for k in ("SPY","QQQ","DIA","IWM")],"sin volumen, vol alta"); fila("MDY",[E["MDY"]],"REGLA")
print("\n== desde 2004, sólo Yahoo (sin FTSE, cuya apertura no sirve), sin costo"); Z={k:regla(pd.DataFrame(dict(A=Y[k].open,C=Y[k].close,H=Y[k].high,L=Y[k].low)).dropna(),Y[k].volume,0.) for k in ("DAX","NIKKEI","CAC","HSI")}
for k in Z: fila(k,[Z[k]],"REGLA")
fila("los cuatro",list(Z.values()),"REGLA"); fila("los cuatro sin volumen",list(Z.values()),"sin volumen, vol alta"); print("\npor año, los cinco:",X.groupby(X.index//10000).agg(["size","mean"]).round(2).T.to_string())
