import json,numpy as np,pandas as pd
from edgelab.sdk import fichas as F
from edgelab.sdk.stats import bootstrap_p_mensual
b=dict(senal="IBS10",ventana=["18:05","16:35"]); G=dict(disparador="giro",parametros=dict(atr=.5,memoria=120))
L={"FIJA05":dict(b,stop_atr=.5),"FIJA10":dict(b,stop_atr=1.),"FIJASIN":dict(b),"GIRO05":dict(b,stop_atr=.5,entrada=dict(G,disparos=3)),"GIRO05_1":dict(b,stop_atr=.5,entrada=dict(G,disparos=1)),"GIRO10":dict(b,stop_atr=1.,entrada=dict(G,disparos=3))}
for h in ("22:00","03:00","09:30","11:00"): L["H"+h]=dict(b,ventana=[h,"16:35"],stop_atr=.5)
def main():
    O=F.operaciones([dict(v,id=k) for k,v in L.items()],("DESC",),2); W={}
    for k,x in O.items():
        g=x.riesgo_atr if "riesgo_atr" in x else (L[k].get("stop_atr") or 1.); x=x.assign(a=x.R*g); e=x[x.clase=="EVENTO"]; W[k]=e.groupby(e.fecha//100).a.sum()/4
        if k in("GIRO05","GIRO05_1") or k[0]=="H": print(k,len(e),"neto R",round(e.R.mean(),3),"ATR/mes",round(W[k].sum()/144,3),"desde 2022",round(e[e.fecha>20220000].R.mean(),3))
    m=pd.DataFrame(W).fillna(0); print("meses con señal",len(m))
    for a,c in(("GIRO05","FIJA05"),("GIRO05_1","FIJA05"),("GIRO10","FIJA10"),("GIRO05","FIJASIN"),("GIRO10","FIJASIN")):
        d=(m[a]-m[c]); print(a,"-",c,"ATR/mes",round(d.mean(),4),"t",round(d.mean()/d.std()*len(d)**.5,2),"p",bootstrap_p_mensual(d.to_numpy(),seed=1))
    print((m.min()).round(2).to_dict())
if __name__=="__main__": main()
