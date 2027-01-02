"""Baja velas de 15 min y guarda SÓLO días DESC. python bajar_cripto.py <carpeta> <grupo>
grupos: binance (BTC, ETH 2017-08..2019 y 10 altcoins 2018..2021), bitstamp (BTC 2013..2017-08), coinbase (ETH 2016-06..2017-08), reciente (las 10 altcoins 2022..2026, agregado después de la primera tabla)."""
import io
import json
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from comun import desc

D = Path(sys.argv[1]); D.mkdir(exist_ok=True); ALT = "XRP LTC BNB ADA EOS TRX XLM BCH LINK ETC".split(); C5 = ["open", "high", "low", "close"]


def trae(u, n=3):
    for _ in range(n):
        r = subprocess.run(["curl", "-s", "-f", "-m", "25", u], capture_output=True)
        if r.returncode == 0: return r.stdout
        if r.returncode == 22: return None          # no existe (404)
        time.sleep(1)
    return None


def limpio(x):
    x = x[~x.index.duplicated()].sort_index(); return x[desc(x.index.strftime("%Y%m%d").astype(int))]


def binance(sm):
    s, m = sm; b = trae(f"https://data.binance.vision/data/spot/monthly/klines/{s}/15m/{s}-15m-{m}.zip")
    if b is None: return s, None
    z = zipfile.ZipFile(io.BytesIO(b)); x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=range(5)); x.index = pd.to_datetime(x[0], unit="us" if x[0].iloc[0] > 1e14 else "ms"); x.index.name = "t"; x = x[[1, 2, 3, 4]].astype(float); x.columns = C5; return s, limpio(x)


def con_desc(m): return desc([int(d.strftime("%Y%m%d")) for d in pd.date_range(m.start_time, m.end_time.normalize())]).any()


g = sys.argv[2]
if g in ("binance", "reciente"):
    T = [(q + "USDT", str(m)) for q in ALT for m in pd.period_range("2022-01", "2026-09", freq="M") if con_desc(m)] if g == "reciente" else [(s + "USDT", str(m)) for s, a, b in [("BTC", "2017-08", "2019-12"), ("ETH", "2017-08", "2019-12")] + [(q, "2018-01", "2021-12") for q in ALT] for m in pd.period_range(a, b, freq="M") if con_desc(m)]
    R = {}
    with ThreadPoolExecutor(8) as P:
        for s, x in P.map(binance, T):
            if x is not None: R.setdefault(s, []).append(x)
    for s, L in R.items(): x = pd.concat(L).sort_index(); x.columns = C5; x.to_parquet(D / f"{'rc' if g == 'reciente' else 'bn'}_{s}.parquet"); print(s, len(x) / 96, x.index[0], x.index[-1])
if g == "bitstamp":
    def f(t0):
        b = trae(f"https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=900&limit=1000&start={t0}")
        if b is None: return None
        x = pd.DataFrame(json.loads(b)["data"]["ohlc"])
        if not len(x): return None
        x.index = pd.to_datetime(x.timestamp.astype("int64"), unit="s"); return limpio(x[C5].astype(float))
    t = [int(k.timestamp()) for k in pd.date_range("2013-01-01", "2017-08-31", freq="900000s") if desc([int((k + pd.Timedelta(days=j)).strftime("%Y%m%d")) for j in range(11)]).any()]
    with ThreadPoolExecutor(4) as P: x = [q for q in P.map(f, t) if q is not None]
    x = limpio(pd.concat(x)); x = x[x.index < "2017-08-17"]; x.to_parquet(D / "bs_BTC.parquet"); print(len(x) / 96, x.index[0], x.index[-1], "pedidos", len(t))
if g == "coinbase":
    def f(a):
        time.sleep(.3); b = trae(f"https://api.exchange.coinbase.com/products/ETH-USD/candles?granularity=900&start={a:%Y-%m-%dT%H:%M:%SZ}&end={a + pd.Timedelta(hours=74.5):%Y-%m-%dT%H:%M:%SZ}")
        if b is None: return None
        x = pd.DataFrame(json.loads(b), columns=["t", "low", "high", "open", "close", "v"])
        if not len(x): return None
        x.index = pd.to_datetime(x.t, unit="s"); return limpio(x[C5].astype(float))
    t = [k for k in pd.date_range("2016-06-01", "2017-08-17", freq="75h") if desc([int((k + pd.Timedelta(days=j)).strftime("%Y%m%d")) for j in range(4)]).any()]
    with ThreadPoolExecutor(3) as P: x = [q for q in P.map(f, t) if q is not None]
    x = limpio(pd.concat(x)); x = x[x.index < "2017-08-17"]; x.to_parquet(D / "cb_ETH.parquet"); print(len(x) / 96, x.index[0], x.index[-1], "pedidos", len(t))
