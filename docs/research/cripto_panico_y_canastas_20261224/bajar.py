#!/usr/bin/env python3
"""Velas de 1 hora de perpetuos USDT-M (data.binance.vision), sólo meses y días DESC, para BTC, ETH y el top 25 de cada mes."""
import concurrent.futures as cf
import io
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from cripto_pit_v2 import TRADFI_EXCLUDE  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

DEST = ROOT / "data/cripto_1h_desc"


def uno(a):
    s, m = a; f = DEST / f"{s}_{m}.parquet"
    if f.exists(): return 0
    u = urllib.parse.quote(f"https://data.binance.vision/data/futures/um/monthly/klines/{s}/1h/{s}-1h-{m}.zip", safe=":/")
    for _ in range(4):
        try: b = urllib.request.urlopen(u, timeout=30).read(); break
        except urllib.error.HTTPError as e:
            if e.code == 404: return 1
        except OSError: pass
    else: raise RuntimeError(u)
    z = zipfile.ZipFile(io.BytesIO(b)); x = pd.read_csv(z.open(z.namelist()[0]), header=None, low_memory=False); x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float)
    x = pd.DataFrame(dict(o=x[1], h=x[2], l=x[3], c=x[4], q=x[7])).set_index(pd.DatetimeIndex(pd.to_datetime(x[0].astype("int64"), unit="ms"), name="t"))
    d = x.index.normalize(); x[d.isin([y for y in d.unique() if a5_bloque(int(y.strftime("%Y%m%d"))) == "DESC"])].to_parquet(f); return 0


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True); u = pd.read_csv(ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv"); u = u[u.mes >= "2020-01"]; M = [m for m in sorted(u.mes.unique()) if a5_bloque(int(m.replace("-", "") + "15")) == "DESC"]
    P = {(s, m) for s, m in zip(u.simbolo, u.mes) if m in M and s.isascii() and s not in TRADFI_EXCLUDE} | {(s, m) for s in ("BTCUSDT", "ETHUSDT") for m in M}
    with cf.ThreadPoolExecutor(32) as ex: r = list(ex.map(uno, sorted(P)))
    print(len(M), "meses,", len(P), "archivos,", sum(r), "sin publicar")
