"""K68: sin precios de futuros. Alarga hasta 2009 las series de venta en corto y del futuro del VIX (fuentes de antes.py). Uso: largo.py CARPETA VIX.csv SERIES.csv.gz SALIDA.csv.gz"""
import glob, os, sys
import pandas as pd
import antes as A
S = pd.read_csv(sys.argv[3], index_col=0, parse_dates=True); q = pd.concat([pd.read_csv(a, header=None, names=["f", "t", "c", "n"]).assign(d=a[-8:]) for a in sorted(glob.glob(A.D + "/fin2/20*")) if os.path.getsize(a)]); q["d"] = pd.to_datetime(q.d); q = q[q.d < "2018-08-01"]
k = q.pivot_table(index="d", columns="t", values="c", aggfunc="sum") / q.pivot_table(index="d", columns="t", values="n", aggfunc="sum")
for c in ("SPY", "QQQ", "IWM", "DIA", "TQQQ", "SQQQ"): S["corto_" + c.lower()] = S["corto_" + c.lower()].combine_first(k[c])
S["corto_gigantes"] = S.corto_gigantes.combine_first(A.cortos("fin2")[lambda x: x.index < "2018-08-01"]); S["seguro"] = S.seguro.combine_first(A.seguro()); S[S.index >= "2006-06-20"].round(6).to_csv(sys.argv[4], index_label="fecha")
