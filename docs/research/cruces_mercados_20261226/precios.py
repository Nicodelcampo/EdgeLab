"""Precios en horas fijas por mercado, sólo DESC. Uso: PYTHONPATH=. python precios.py <salida.pkl>"""
import sys,gc,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.holdout import a5_bloque
R={}; vix=Q._cboe()["vix_close"].dropna()
for m in ("ES","NQ","YM","RTY","GC","CL","ZN","ZB","6E"):
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); v=Q.volatilidad_propia(M); assert all(a5_bloque(int(s))=="DESC" for s in M.ses)
    R[m]=pd.DataFrame(dict(u=u,alta=np.where(v["valida"],v["activa"],np.nan).astype(float),vix=Q._de_la_vispera(M,vix),p1805=M.primera(M.O,-355,5),p571=M.primera(M.O,571,5),p661=M.primera(M.O,661,5),p720=M.primera(M.O,720,5),p955=M.primera(M.O,955,4),u565=M.ultimo(566,536),u660=M.ultimo(661,631)),index=M.ses); print(m,len(u),np.isfinite(u).sum(),flush=True); del M; gc.collect()
pd.to_pickle(R,sys.argv[1])
