"""Extraccion propia (sin motor de fichas): precios por hora y salidas con stop, por mercado, solo DESC filtrado por dia."""
import sys, gc, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.holdout import a5_bloque
from edgelab.sdk.datos import sesiones_y_velas_nt8
A = Path(__file__).parent
mm = lambda h: (lambda x: x-1440 if x >= 1080 else x)(int(h[:2])*60+int(h[3:]))
HS = ["18:30","20:00","03:00","05:00","08:20","09:25","09:30","12:00","13:55","14:45","15:50","15:55","16:00","16:10","16:30","16:45"]
def d(f): f=int(f); return dt.date(f//10000, f//100%100, f%100)
for sym in sys.argv[1:]:
    S, D = sesiones_y_velas_nt8(sym, ("DESC",)); emp = S.empalme.astype(bool).to_dict()
    D = D[["f","m","o","h","l"]]; m = D.m.to_numpy(); m = np.where(m >= 1080, m-1440, m); f = D.f.to_numpy(); o,h,l = (D[k].to_numpy() for k in "ohl"); del D; gc.collect()
    ini = np.flatnonzero(np.r_[True, np.diff(f) != 0]); fin = np.r_[ini[1:], len(f)]; R = []; ran = []; pf = None
    for a,b in zip(ini, fin):
        F=int(f[a]); assert a5_bloque(F)=="DESC" and F<20261001
        M=m[a:b]; O=o[a:b]; r=dict(f=F)
        for hh in HS:
            k=mm(hh); i=np.searchsorted(M,k); r["p"+hh]=O[i] if i<len(M) and M[i]<=k+(9 if hh!="18:30" else 15) else np.nan
        i,j=np.searchsorted(M,570),np.searchsorted(M,956); r["H"]=h[a:b][i:j].max() if j>i else np.nan; r["L"]=l[a:b][i:j].min() if j>i else np.nan; r["n_rth"]=j-i
        atr=np.mean([x for x in ran[-20:]]) if len(ran)>=10 else np.nan; r["atr"]=atr
        # contigua: ningun dia habil intermedio fuera de DESC, salto <=4 dias corridos
        ok=False
        if pf is not None:
            g=(d(F)-d(pf)).days; ok = g<=4 and all(a5_bloque(int((d(pf)+dt.timedelta(q)).strftime("%Y%m%d")))=="DESC" or (d(pf)+dt.timedelta(q)).weekday()>=5 for q in range(1,g))
        r["cont"]=ok; r["limpia"]= ok and not emp.get(F,False) and not emp.get(pf,False); r["emp"]=emp.get(F,False)
        i0=np.searchsorted(M,-330)
        if np.isfinite(atr) and np.isfinite(r["p18:30"]):
            e=O[i0]
            for sal in ("08:20","09:25","15:55"):
                x=r["p"+sal]; j=np.searchsorted(M,mm(sal))
                for st in (.75,1.,1.5):
                    for lado in (1,-1):
                        lv=e-lado*st*atr; bad=(l[a:b][i0:j]<=lv) if lado>0 else (h[a:b][i0:j]>=lv); y=x
                        if np.isfinite(x) and bad.any(): q=bad.argmax(); y=lv if q==0 else (min(lv,O[i0+q]) if lado>0 else max(lv,O[i0+q]))
                        r[f"x{sal}_{st}_{lado}"]=y
        R.append(r); pf=F
        if np.isfinite(r["H"]) and r["H"]>r["L"]: ran.append(r["H"]-r["L"])
    pd.DataFrame(R).to_parquet(A/f"_{sym}.parquet"); print(sym,len(R),flush=True); del f,m,o,h,l; gc.collect()
