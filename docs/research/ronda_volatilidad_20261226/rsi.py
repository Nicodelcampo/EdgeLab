"""Ruptura de NQ con contexto partida por el RSI de cierres previos. Uso: PYTHONPATH=. python rsi.py <nq.pkl de miedo_y_meseta_20261225/nq.py>"""
import sys,numpy as np,pandas as pd
from edgelab.sdk import senales as Q
G,N,V=pd.read_pickle(sys.argv[1]); f=pd.DataFrame({k:v for k,v in N.items() if k[1]=="NQ" and k[0][0]=="ruptura" and k[0][4]=="contexto"}); ops=f.notna()&(f!=0); r=f.fillna(0).sum(axis=1); n=ops.sum(axis=1)
M=Q.cargar("NQ"); a=M.primera(M.O,571,5); c=M.ultimo(955); d=c-M.previo(c); u=np.asarray(Q.ancho_sesion(M),float)
def rsi(k):
    s=pd.Series(d); up=s.clip(lower=0).ewm(alpha=1/k,adjust=False,ignore_na=True).mean(); dn=(-s).clip(lower=0).ewm(alpha=1/k,adjust=False,ignore_na=True).mean(); return pd.Series((100*up/(up+dn)).shift(1).to_numpy(),M.ses)
vix=pd.Series(Q.volatilidad_propia(M)["activa"],M.ses)
D=pd.DataFrame(dict(r=r/len(f.columns),n=n/len(f.columns))); t=lambda x:x.mean()/x.std()*len(x)**.5
for k in (3,5,10,14):
    x=D.join(rsi(k).rename("rsi")).dropna(); x=x[(x.index>=20200000)&(x.n>0)]; x["g"]=pd.cut(x.rsi,[0,40,60,100])
    print("RSI",k,"corr con resultado",round(np.corrcoef(x.rsi,x.r)[0,1],3),"dias",len(x),"|"," ".join(f"{g}: {len(z)} dias neto/op {z.r.sum()/z.n.sum():+.3f} t {t(z.r):.1f};" for g,z in x.groupby("g",observed=True)))
    if k==5:
        for nm,z in (("2020-22",x[x.index<20230000]),("2023+",x[x.index>=20230000]),("antes 2020",(lambda y:y[(y.index<20200000)&(y.n>0)])(D.join(rsi(5).rename("rsi")).dropna()))): print("   ",nm,"corr",round(np.corrcoef(z.rsi,z.r)[0,1],3),"<50:",round(z.r[z.rsi<50].sum()/z.n[z.rsi<50].sum(),3),">50:",round(z.r[z.rsi>=50].sum()/z.n[z.rsi>=50].sum(),3))
