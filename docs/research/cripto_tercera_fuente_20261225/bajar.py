"""Baja datos públicos SÓLO de meses DESC (A5). Uso: python bajar.py <carpeta temporal>. Se puede cortar y repetir: no vuelve a bajar lo que ya está.
Binance contado 1h (data.binance.vision), Coinbase 1h, Deribit DVOL diario y emisión de stablecoins de DefiLlama (la serie viene entera: se guardan sólo días DESC)."""
import calendar, io, json, subprocess, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from edgelab.holdout import a5_bloque, a5_meses  # noqa: E402

T = Path(sys.argv[1]) / "datos"; T.mkdir(parents=True, exist_ok=True)
MESES = [(a, m) for a in range(2017, 2027) for m, v in sorted(a5_meses(a).items()) if v == "DESC" and (a, m) < (2026, 10)]
desc = lambda d: a5_bloque(int(pd.Timestamp(d).strftime("%Y%m%d"))) == "DESC"


def baja(u):
    for i in range(4):
        r = subprocess.run(["curl", "-s", "-f", "-m", "40", u], capture_output=True)
        if r.returncode == 0: return r.stdout
        time.sleep(1 + 2 * i)
    return None


def filtra(x):
    x = x[~x.index.duplicated()].sort_index(); ok = {d: desc(d) for d in set(x.index.normalize())}; return x[[ok[d] for d in x.index.normalize()]]


def binance(s):
    def uno(k):
        b = baja(f"https://data.binance.vision/data/spot/monthly/klines/{s}/1h/{s}-1h-{k[0]}-{k[1]:02d}.zip")
        if b is None: return None
        z = zipfile.ZipFile(io.BytesIO(b)); x = pd.read_csv(z.open(z.namelist()[0]), header=None).iloc[:, :5]; x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float)
        t = x[0].where(x[0] < 1e14, x[0] / 1000); x.index = pd.to_datetime(t, unit="ms").dt.floor("h"); x.columns = list("tohlc"); return x[list("ohlc")]
    with ThreadPoolExecutor(6) as e: L = [y for y in e.map(uno, MESES) if y is not None]
    return filtra(pd.concat(L))


def coinbase(s, desde):
    P = []
    for a, m in MESES:
        if (a, m) < desde: continue
        i, fin = pd.Timestamp(a, m, 1), pd.Timestamp(a, m, calendar.monthrange(a, m)[1], 23)
        while i <= fin: j = min(i + pd.Timedelta(hours=299), fin); P.append((i, j)); i = j + pd.Timedelta(hours=1)
    def uno(k):
        b = baja(f"https://api.exchange.coinbase.com/products/{s}/candles?granularity=3600&start={k[0].isoformat()}&end={k[1].isoformat()}"); time.sleep(.3)
        return json.loads(b) if b else []
    with ThreadPoolExecutor(3) as e: L = [f for y in e.map(uno, P) for f in y]
    x = pd.DataFrame(L, columns=list("tlhocv")); x.index = pd.to_datetime(x.t, unit="s"); return filtra(x[["c"]])


def dvol(s):
    L = []
    for a, m in MESES:
        if (a, m) < (2021, 5): continue
        i = pd.Timestamp(a, m, 1); j = i + pd.offsets.MonthBegin(1)
        b = baja(f"https://www.deribit.com/api/v2/public/get_volatility_index_data?currency={s}&start_timestamp={int(i.timestamp() * 1000)}&end_timestamp={int(j.timestamp() * 1000) - 1}&resolution=3600")
        if b: L += json.loads(b)["result"]["data"]
    x = pd.DataFrame(L, columns=list("tohlc")); x.index = pd.to_datetime(x.t, unit="ms"); return filtra(x[["c"]])


def stable():
    o = {}
    for n, i in (("USDT", 1), ("USDC", 2)):
        d = json.loads(baja(f"https://stablecoins.llama.fi/stablecoincharts/all?stablecoin={i}"))
        o[n] = pd.Series({pd.Timestamp(int(k["date"]), unit="s").normalize(): float(k["totalCirculating"]["peggedUSD"]) for k in d if desc(pd.Timestamp(int(k["date"]), unit="s"))})
    return pd.DataFrame(o)


TAREAS = {"bn_BTC": lambda: binance("BTCUSDT"), "bn_ETH": lambda: binance("ETHUSDT"), "bn_USDC": lambda: binance("USDCUSDT"), "stable": stable, "dvol_BTC": lambda: dvol("BTC"), "dvol_ETH": lambda: dvol("ETH"),
          "cb_BTC": lambda: coinbase("BTC-USD", (2019, 1)), "cb_USDT": lambda: coinbase("USDT-USD", (2021, 5)), "cb_ETH": lambda: coinbase("ETH-USD", (2019, 1))}
if __name__ == "__main__":
    for n, f in TAREAS.items():
        p = T / f"{n}.parquet"
        if p.exists(): continue
        t = time.time(); x = f(); x.to_parquet(p); print(n, len(x), x.index[0], x.index[-1], round(time.time() - t), flush=True)
