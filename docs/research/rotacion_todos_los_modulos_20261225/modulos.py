"""Uso: modulos.py <temporal> <módulo,…>. Operaciones de cada módulo con la réplica del repo, sólo para medir; se guardan afuera del repo."""
import os,sys,time,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.holdout import a5_bloque
from edgelab.research.fundedsyncstack import build_multi_series,correr_modulo,load_m1_data
os.makedirs(sys.argv[1]+"/mod",exist_ok=True)
m=pd.read_parquet("data/m1nt8/NQ_M1_nonadj_utc.parquet",filters=[("datetime",">=",pd.Timestamp("2018-09-01")),("datetime","<",pd.Timestamp("2026-10-01"))])
if "datetime" in m: m=m.set_index("datetime")
raw=pd.DataFrame({"ts_ns":m.index.as_unit("ns").asi8,**{c:m[c].values for c in("open","high","low","close","volume")}}); del m
ms=build_multi_series(load_m1_data(raw,tz_input="UTC",allow_sellado=False),tz_input="UTC",allow_sellado=False); print("listo",flush=True)
for k in sys.argv[2].split(","):
    t=time.time(); d=correr_modulo(k,ms,perfil="il_fabrica"); d.to_pickle(f"{sys.argv[1]}/mod/{k}.pkl"); print(k,len(d),round(time.time()-t,1),list(d.columns) if k in("V","R") else "",flush=True)
