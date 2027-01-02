"""K68: no aplica — operaciones DESC ya limpias. Cuánto queda de T si se entra tarde, con la misma salida. Uso: tarde.py CARPETA_LOCAL (sólo DESC)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "combinaciones_intradia_20261227"))
from puntaje import reloj
from edgelab.sdk import senales as S
D=sys.argv[1]; M=S.cargar_con_pasado("NQ",("DESC",)); T=pd.read_pickle(D+"/MEJORAR.pkl"); T=T[(T.regla=="T")].reset_index(drop=True); o=reloj(pd.read_pickle(D+"/T_NQ.pkl"),M).reset_index(drop=True); assert (o.fecha.to_numpy()==T.fecha.to_numpy()).all()
i=pd.Series(np.arange(len(M.ses)),index=M.ses).reindex(o.fecha).to_numpy(int); a=(o.bruto/T.R).to_numpy(); m=T.m.to_numpy(int); y=(o.t_out.dt.hour*60+o.t_out.dt.minute).to_numpy(); sale=o.precio+o.lado*o.bruto; v=(T.fecha>=20180101).to_numpy(); h=(T.puntaje>=7).to_numpy()
for k in (0,1,2,3,5,8,11,15,20,30):
    c=m-S.M0+k; p=M.O[i,np.minimum(c,1379)]; viva=(y>m+k)&np.isfinite(p); r=np.where(viva,o.lado*(sale-p)/a,np.nan)-T.costoR.to_numpy(); f=lambda q:(int(np.isfinite(r[q]).sum()),round(np.nanmean(r[q]),4),round(np.nanmean(r[q])/np.nanstd(r[q])*np.isfinite(r[q]).sum()**.5,2)); print(k,"todas",f(v),"7+",f(v&h),"resto",f(v&~h),"| antes 2018",f(~v))
