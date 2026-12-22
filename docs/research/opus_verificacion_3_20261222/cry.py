"""Ruptura NY BTC/ETH reimplementada en M1 leido por mes DESC (solo dias DESC), con controles."""
import numpy as np, pandas as pd, pyarrow.parquet as pq
from pathlib import Path
from edgelab.holdout import a5_bloque
A=Path(__file__).parent; dd=pd.date_range("2020-01-01","2026-09-30"); dd=dd[[a5_bloque(int(x.strftime("%Y%m%d")))=="DESC" for x in dd]]; ds=set(dd)
P=[]
for s in ("BTCUSDT","ETHUSDT"):
    L=[]
    for mth in sorted(set(dd.to_period("M"))):
        t=pq.read_table(f"E:/EdgeLab-rev1206/data/crypto_binance_um_1m/{s}_1m.parquet",columns=["dt","open","close"],filters=[("dt",">=",mth.start_time),("dt","<",(mth+1).start_time)]).to_pandas()
        t=t.set_index("dt") if "dt" in t else t; t=t[t.index.normalize().isin(dd)]; L.append(t.astype("f8"))
    x=pd.concat(L); x.index=x.index.tz_localize("UTC").tz_convert("America/New_York"); h=x.index.hour*60+x.index.minute; x=x[(h>=540)&(h<=1080)]; h=x.index.hour*60+x.index.minute
    W=x.assign(d=x.index.normalize().tz_localize(None),h=h); O=W.pivot(index="d",columns="h",values="open"); C=W.pivot(index="d",columns="h",values="close"); P.append((s,O,C))
import pickle; pickle.dump(P,open(A/"_cry.pkl","wb")); print([p[1].shape for p in P])
