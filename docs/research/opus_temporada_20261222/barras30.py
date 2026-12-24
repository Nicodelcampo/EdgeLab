"""Velas de 30 min (sólo DESC, por sesión NY 18:00-17:00) de índices Dukascopy (bid/ask real) y futuros NT8. Cache chico para todo lo demás."""
import sys, gc, numpy as np, pandas as pd, pyarrow.parquet as pq
from pathlib import Path
from edgelab import holdout
from edgelab.sdk import senales as SE
D = Path(__file__).parent / "cache"; D.mkdir(exist_ok=True)
DK = ["DEUIDXEUR", "FRAIDXEUR", "GBRIDXGBP", "JPNIDXJPY", "AUSIDXAUD", "HKGIDXHKD", "USA30IDXUSD"]
C = [f"{s}_{k}" for s in ("bid", "ask") for k in ("open", "high", "low", "close")]
def dk(s):
    f = pq.ParquetFile(f"E:/dukascopy_parquet_dev/{s}/{s}_m1.parquet"); out = []
    for g in range(f.num_row_groups):
        d = f.read_row_group(g, columns=["time_utc_ns"] + C).to_pandas(); d = d[d.time_utc_ns < holdout.HOLDOUT_APERTURA_UTC_NS]
        t = pd.to_datetime(d.time_utc_ns.to_numpy(), unit="ns", utc=True); n = (t.tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=6))
        ses = (n.year * 10000 + n.month * 100 + n.day).to_numpy(); b = {int(x): holdout.a5_bloque(int(x)) == "DESC" for x in np.unique(ses)}
        k = np.array([b[int(x)] for x in np.unique(ses)])[np.searchsorted(np.unique(ses), ses)]; d = d[k]; t = t[k]; ses = ses[k]
        x = pd.DataFrame({"ses": ses, "slot": t.floor("30min").tz_localize(None), "ts": t.tz_localize(None), "sp": (d.ask_open - d.bid_open).to_numpy(float), **{q: ((d["bid_" + w] + d["ask_" + w]) / 2).to_numpy(float) for q, w in zip("ohlc", ("open", "high", "low", "close"))}})
        x = x[x.sp >= 0].sort_values("ts"); out.append(x.groupby(["ses", "slot"]).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), sp=("sp", "median"), n=("o", "size")).reset_index()); del d, x; gc.collect()
    r = pd.concat(out).groupby(["ses", "slot"], as_index=False).agg(dict(o="first", h="max", l="min", c="last", sp="median", n="sum")); r.to_parquet(D / f"{s}.parquet"); print(s, len(r), r.ses.min(), r.ses.max(), r.ses.nunique(), flush=True)
def fut(s):
    M = SE.cargar(s); W = 30; n = SE.COLUMNAS_MIN // W; sh = (len(M.ses), n, W); f = lambda X: X[:, :n * W].reshape(sh); O, H, L, Cc = map(f, (M.O, M.H, M.L, M.C)); ok = np.isfinite(O); hay = ok.any(2); i = ok.argmax(2); j = W - 1 - ok[:, :, ::-1].argmax(2); a, b = np.indices(hay.shape)
    r = pd.DataFrame({"ses": np.repeat(M.ses, n), "m": np.tile(SE.M0 + W * np.arange(n), len(M.ses)), "o": O[a, b, i].ravel(), "h": np.where(hay, np.nanmax(np.where(ok, H, -np.inf), 2), np.nan).ravel(), "l": np.where(hay, np.nanmin(np.where(ok, L, np.inf), 2), np.nan).ravel(), "c": Cc[a, b, j].ravel(), "empalme": np.repeat(M.empalme, n), "contigua": np.repeat(M.contigua, n)}); r = r[hay.ravel()]; r.to_parquet(D / f"{s}.parquet"); print(s, len(r), r.ses.min(), r.ses.max(), list(M.S.columns), flush=True)
for s in sys.argv[1:]:
    if not (D / f"{s}.parquet").exists(): (dk if s in DK else fut)(s)
