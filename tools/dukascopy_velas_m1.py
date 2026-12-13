#!/usr/bin/env python3
"""Velas M1 BID y ASK de Dukascopy por día (datafeed público, 1 archivo por día y lado), sólo desarrollo (< 2026-10-01).

  https://datafeed.dukascopy.com/datafeed/<SIM>/<AAAA>/<MM 0-based>/<DD>/{BID,ASK}_candles_min_1.bi5
  registros de 24 bytes big-endian: uint32 seg desde 00:00 UTC, open, close, low, high (uint32 / PUNTO), float32 volumen.

  python tools/dukascopy_velas_m1.py USDJPY --desde 2016-01-01 --hasta 2026-09-30 --salida data/dukascopy_m1
Escribe <salida>/<SIM>/<AAAA>.parquet (time_utc = apertura de la vela; o,h,l,c bid y ask; v). Días ya bajados se saltean
(cache por día en <salida>/<SIM>/dias/). Se niega a escribir días >= 2026-10-01.
"""
from __future__ import annotations
import argparse, datetime as dt, lzma, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd

URL = "https://datafeed.dukascopy.com/datafeed/{s}/{y:04d}/{m:02d}/{d:02d}/{lado}_candles_min_1.bi5"
PUNTO = {"USDJPY": 1000.0, "XAUUSD": 1000.0, "USATECHIDXUSD": 1000.0, "DEUIDXEUR": 1000.0, "USA500IDXUSD": 1000.0, "USA30IDXUSD": 1000.0, "FRAIDXEUR": 1000.0, "GBRIDXGBP": 1000.0, "JPNIDXJPY": 1000.0, "HKGIDXHKD": 1000.0, "AUSIDXAUD": 1000.0}
FRONTERA = dt.date(2026, 10, 1)
UA = "Mozilla/5.0 (X11; Linux x86_64)"
REG = np.dtype([("s", ">u4"), ("o", ">u4"), ("c", ">u4"), ("l", ">u4"), ("h", ">u4"), ("v", ">f4")])


def bajar(url: str) -> bytes:
    for i in range(8):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return b""
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"no se pudo bajar {url}")


def dia(sim: str, d: dt.date, cache: Path) -> pd.DataFrame | None:
    f = cache / f"{d:%Y%m%d}.parquet"
    if f.exists(): return pd.read_parquet(f)
    lados = {}
    for lado in ("BID", "ASK"):
        raw = bajar(URL.format(s=sim, y=d.year, m=d.month - 1, d=d.day, lado=lado))
        a = np.frombuffer(lzma.decompress(raw), dtype=REG) if raw else np.zeros(0, REG)
        lados[lado] = a
    n = min(len(lados["BID"]), len(lados["ASK"]))
    p = PUNTO[sim]; base = int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp())
    if n == 0:
        df = pd.DataFrame(columns=["t", "bo", "bh", "bl", "bc", "ao", "ah", "al", "ac", "v"])
    else:
        b, a = lados["BID"][:n], lados["ASK"][:n]
        assert (b["s"] == a["s"]).all(), "BID y ASK desalineados"
        df = pd.DataFrame(dict(t=(base + b["s"].astype(np.int64)), bo=b["o"] / p, bh=b["h"] / p, bl=b["l"] / p, bc=b["c"] / p,
                               ao=a["o"] / p, ah=a["h"] / p, al=a["l"] / p, ac=a["c"] / p, v=b["v"].astype(float)))
        df = df[df.v > 0]   # minutos sin ticks (Dukascopy los rellena con la vela previa y volumen 0)
    tmp = f.with_suffix(".part"); df.to_parquet(tmp); tmp.replace(f)
    return df


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("sim"); ap.add_argument("--desde", required=True); ap.add_argument("--hasta", required=True)
    ap.add_argument("--salida", default="data/dukascopy_m1"); ap.add_argument("--hilos", type=int, default=4); a = ap.parse_args()
    d0, d1 = dt.date.fromisoformat(a.desde), dt.date.fromisoformat(a.hasta)
    if d1 >= FRONTERA: raise SystemExit("hasta >= 2026-10-01: el holdout no se baja con esta herramienta")
    cache = Path(a.salida) / a.sim / "dias"; cache.mkdir(parents=True, exist_ok=True)
    dias = [d0 + dt.timedelta(i) for i in range((d1 - d0).days + 1)]
    dias = [d for d in dias if d.weekday() != 5]
    with ThreadPoolExecutor(a.hilos) as ex:
        res = list(ex.map(lambda d: dia(a.sim, d, cache), dias))
    df = pd.concat([r for r in res if r is not None and len(r)], ignore_index=True).sort_values("t")
    df["anio"] = pd.to_datetime(df.t, unit="s", utc=True).dt.year
    for y, g in df.groupby("anio"): g.drop(columns="anio").reset_index(drop=True).to_parquet(Path(a.salida) / a.sim / f"{y}.parquet")
    print(a.sim, len(df), "velas", pd.to_datetime(df.t.min(), unit="s"), "->", pd.to_datetime(df.t.max(), unit="s"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
