"""Sensibilidad de los 15 bordes internos. Sólo DESC."""
import numpy as np
import pandas as pd
from perfil8 import MERCADOS, DIR, costos, leer, exigir_desc, elegible

OFF=(-.25,0.,.25)
K=["mercado","sesion","minuto","lado","rama"]


def perfil(l,h,v,off):
    base=l.min()
    w=(h.max()-base+1)/16
    cortes=base+w*np.r_[0,np.arange(1,16)+off,16]
    bordes=np.ceil(cortes)
    pesos=np.maximum(0,np.minimum(h[:,None]+1,bordes[1:])-np.maximum(l[:,None],bordes[:-1]))
    p=(v/(h-l+1))@pesos
    assert np.isclose(p.sum(),v.sum())
    return cortes,w,p/p.mean()


def rama(p,j,lado,t):
    if not 1<=j<=14 or (p.argmax()-j)*lado<=0:
        return ""
    if t and 0<p[j]<.5 and p[j+lado]>=1:
        return "A"
    if .5<=p[j]<.75 and p[j+lado]>=1.5:
        return "B" if t else "C"
    return ""


def observar(a,m,d):
    o,h,l,c,v=a.T
    rango=h[:120].max()-l[:120].min()
    if rango+1<32 or v[:120].sum()<=0:
        return
    t=abs(c[119]-o[0])>=.5*rango
    perfiles={}
    for off in OFF:
        b,w,p=perfil(l[:120],h[:120],v[:120],off)
        perfiles[off]=(b,p,np.searchsorted(b,c,side="right")-1)
    for off,(b,p,jj) in perfiles.items():
        hit=np.flatnonzero((jj[120:375]>=1)&(jj[120:375]<=14)&
                           (abs(jj[120:375]-jj[119:374])==1))+120
        for j in np.unique(jj[hit]):
            visitas=hit[jj[hit]==j]
            i=visitas[0]
            lado=j-jj[i-1]
            r=rama(p,j,lado,t)
            if not r:
                continue
            siguientes=visitas[(visitas>=i+10)&(j-jj[visitas-1]==lado)]
            if not len(siguientes):
                continue
            k=siguientes[0]
            fin=np.flatnonzero(jj[i+1:i+11]!=j)
            if not len(fin):
                continue
            f=i+1+fin[0]
            profundo=(jj[f]-j)*lado>0 or ((c[i:f]-b[j])*lado/w+(lado<0)).max()>=.5
            if r=="A" and not profundo:
                continue
            otros={str(s):rama(ps,js[k],lado,t) for s,(_,ps,js) in perfiles.items()}
            yield dict(mercado=m,sesion=d,minuto=k+570,lado=lado,rama=r,origen=off,
                       avance3=lado*(c[k+3]-c[k])/w,avance10=lado*(c[k+10]-c[k])/w,
                       menos=otros["-0.25"],mas=otros["0.25"],inicio=i+570,zona=j)


def generar():
    out=[]
    for m in MERCADOS:
        b=leer(m,2008,volumen=True).between_time("09:30","15:54")
        exigir_desc(b.ses.unique())
        for d,g in b.groupby("ses"):
            if len(g)!=385 or not elegible(d,m):
                continue
            a=g[["open","high","low","close","volume"]].to_numpy(float)
            if not np.isfinite(a).all() or (a[:,4]<0).any():
                continue
            a[:,:4]=np.rint(a[:,:4]/costos.tick_size(m))
            out.extend(observar(a,m,d))
        print(m,len(out),flush=True)
    return pd.DataFrame(out)


if __name__=="__main__":
    generar().to_csv(DIR/"EVENTOS12.csv",index=False)
