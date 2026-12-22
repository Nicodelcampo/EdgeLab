"""Panel chico: apertura cada 15 min (hora NY) por sesion y mercado, SOLO DESC. Futuros CME M1 + CFD Dukascopy (medio) DAX/CAC/Nikkei."""
import gc, sys, time
from pathlib import Path
import numpy as np, pandas as pd
import pyarrow.parquet as pq
from edgelab import holdout
from edgelab.sdk.senales import FUTUROS_16, cargar, _ibs
OUT = Path(__file__).parent / "panel"; OUT.mkdir(exist_ok=True)
G = np.arange(-345, 1006, 15)                      # 18:15 .. 16:45
def futuros(s):
    M = cargar(s, ("DESC",)); assert set(M.bloque) == {"DESC"} and M.ses.max() < 20261001
    P = np.column_stack([M.primera(M.O, int(g), 4) for g in G]); h, l = M.rango(570, 956); R = np.where(h > l, h - l, np.nan)
    atr = pd.Series(R).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]
    np.savez_compressed(OUT / f"{s}.npz", ses=M.ses, P=P, atr=atr, limpia=limpia, contigua=M.contigua, empalme=M.empalme, h=h, l=l, ibs=_ibs(M, "apertura_1555"), c16=M.S.c16.to_numpy(float))
    print(s, len(M.ses), M.ses.min(), M.ses.max(), round(float(np.isfinite(P).mean()), 2), flush=True)
def duka(s):
    t0 = pd.Timestamp("2026-10-01", tz="UTC").value; f = pq.ParquetFile(rf"E:\dukascopy_parquet_dev\{s}\{s}_m1.parquet"); A = []
    for i in range(f.num_row_groups):
        d = f.read_row_group(i, columns=["time_utc_ns", "bid_open", "ask_open"]).to_pandas(); d = d[d.time_utc_ns < t0]
        t = pd.DatetimeIndex(pd.to_datetime(d.time_utc_ns, unit="ns", utc=True)).tz_convert("America/New_York"); m = np.asarray(t.hour * 60 + t.minute)
        dia = t.tz_localize(None).normalize(); dia = dia + pd.to_timedelta((m >= 1080).astype(int), unit="D"); k = np.asarray(dia.year * 10000 + dia.month * 100 + dia.day); m = np.where(m >= 1080, m - 1440, m)
        x = pd.DataFrame(dict(f=k, m=m, o=((d.bid_open + d.ask_open) / 2).to_numpy(), sp=(d.ask_open - d.bid_open).to_numpy())); r = (x.m + 345) % 15
        x = x[(r <= 4) & (x.m >= -345) & (x.m <= 1009)]; x["g"] = (x.m + 345) // 15; A.append(x.sort_values(["f", "m"]).drop_duplicates(["f", "g"]))
    x = pd.concat(A); b = {int(v): holdout.a5_bloque(int(v)) for v in x.f.unique()}; x = x[x.f.map(b) == "DESC"].drop_duplicates(["f", "g"])
    P = x.pivot(index="f", columns="g", values="o").reindex(columns=range(len(G))); S = x.pivot(index="f", columns="g", values="sp").reindex(columns=range(len(G)))
    np.savez_compressed(OUT / f"{s}.npz", ses=P.index.to_numpy(np.int64), P=P.to_numpy(float), sp=S.to_numpy(float)); print(s, len(P), P.index.min(), P.index.max(), flush=True)
t = time.time()
for s in (sys.argv[1:] or [*FUTUROS_16, "DEUIDXEUR", "FRAIDXEUR", "JPNIDXJPY"]):
    if (OUT / f"{s}.npz").exists(): continue
    (duka if "IDX" in s else futuros)(s); gc.collect()
    if time.time() - t > 140: print("sigue despues"); break
