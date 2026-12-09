#!/usr/bin/env python3
"""Velas M1 de perpetuos USDT-M de Binance desde el archivo público oficial (data.binance.vision), corte estricto < 2026-10-01 (A4).
Un parquet por símbolo en data/crypto_binance_um_1m/ (dato local, gitignorado) + cobertura.json.

  python tools/binance_m1.py BTCUSDT ETHUSDT --desde 2019-09
"""
import argparse, io, json, sys, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from edgelab.holdout import HOLDOUT_APERTURA_UTC_NS  # noqa: E402

OUT = ROOT / "data/crypto_binance_um_1m"
COLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "count", "taker_base", "taker_quote", "ignore"]


def mes(sym, ym):
    url = f"https://data.binance.vision/data/futures/um/monthly/klines/{sym}/1m/{sym}-1m-{ym}.zip"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "edgelab-research"}), timeout=60) as r:
            z = zipfile.ZipFile(io.BytesIO(r.read()))
    except Exception as e:  # noqa: BLE001
        return ym, None, str(e)
    raw = z.read(z.namelist()[0]).decode()
    d = pd.read_csv(io.StringIO(raw), header=None, names=COLS)
    d = d[pd.to_numeric(d.open_time, errors="coerce").notna()].astype({"open_time": "int64"})   # algunos meses traen cabecera
    for c in ("open", "high", "low", "close", "volume", "quote_volume", "taker_quote"):
        d[c] = d[c].astype(float)
    if d.open_time.max() > 1e14:                                                              # microsegundos desde 2025
        d["open_time"] = d.open_time // 1000
    return ym, d[["open_time", "open", "high", "low", "close", "volume", "quote_volume", "taker_quote"]], None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("simbolos", nargs="+"); ap.add_argument("--desde", default="2019-09")
    a = ap.parse_args(); OUT.mkdir(parents=True, exist_ok=True)
    meses = [p.strftime("%Y-%m") for p in pd.period_range(a.desde, "2026-09", freq="M")]
    cob = {}
    for s in a.simbolos:
        with ThreadPoolExecutor(4) as ex:
            res = list(ex.map(lambda ym: mes(s, ym), meses))
        partes = [d for _, d, _ in res if d is not None]
        faltan = [ym for ym, d, e in res if d is None]
        D = pd.concat(partes).drop_duplicates("open_time").sort_values("open_time")
        D = D[D.open_time * 1_000_000 < HOLDOUT_APERTURA_UTC_NS]
        D.index = pd.to_datetime(D.open_time, unit="ms"); D.index.name = "dt"; D = D.drop(columns="open_time")
        D.to_parquet(OUT / f"{s}_1m.parquet")
        gaps = int((D.index.to_series().diff() > pd.Timedelta(minutes=1)).sum())
        cob[s] = dict(desde=str(D.index[0]), hasta=str(D.index[-1]), filas=len(D), meses_sin_archivo=faltan, huecos=gaps)
        print(s, cob[s], flush=True)
    (OUT / "cobertura.json").write_text(json.dumps(cob, indent=1))


if __name__ == "__main__":
    main()
