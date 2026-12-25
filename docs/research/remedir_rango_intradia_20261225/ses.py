"""Resumen por sesión DESC (h,l,c ajustados, contigua, bid) -> npz chico, para armar los dos rangos."""
import sys, os, numpy as np
from edgelab.sdk.datos import sesiones_y_velas_nt8
from edgelab.research import catalogo_condiciones as CC
s=sys.argv[1]; f=f"{os.environ['S']}/remedir/{s}.npz"
S,D=sesiones_y_velas_nt8(s,("DESC",)); del D
cp=CC._previo(S.c.to_numpy(float)); h,l=S.h.to_numpy(float),S.l.to_numpy(float); ct=S.contigua.to_numpy(bool)
tr=np.where(ct&np.isfinite(cp),np.maximum(h,cp)-np.minimum(l,cp),h-l)
np.savez(f,fe=S.index.to_numpy(np.int64),tr=tr,atr=S.atr.to_numpy(float),bid=S.bid.to_numpy(),cont=ct,emp=S.empalme.to_numpy(bool),c=S.c.to_numpy(float),c_crudo=S.c_crudo.to_numpy(float)); 
import resource; print(s,len(S),'tramos',S.bid.nunique(),'sin atr',int(np.isnan(S.atr).sum()),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,'MB')
