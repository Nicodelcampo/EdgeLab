#!/usr/bin/env python3
"""Empaqueta una descarga JForex de Dukascopy (<SIM>/ticks/YYYY-MM-DD.bin, 32 B big-endian) en parquet para Kaggle, día por día
(sin cargar todo en memoria): <out>/<SIM>_ticks_<AAAA>.parquet + <SIM>_m1.parquet (bid_/ask_ OHLC, inicio de vela) + calidad.json.

Frontera HOLDOUT-A4: todo tick >= 2026-09-30T22:00Z va a --out-sellado (nunca al paquete de desarrollo).
  python tools/empaquetar_dukascopy_jforex.py E:/dukascopy_desarrollo/USSC2000IDXUSD --out <dir> --out-sellado <dir>
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq

FRONTERA_NS = int(pd.Timestamp("2026-09-30T22:00:00Z").value)
REG = np.dtype([("ms", ">i8"), ("bid", ">f8"), ("ask", ">f8"), ("bv", ">f4"), ("av", ">f4")])


def leer(f: Path) -> pd.DataFrame:
    a = np.fromfile(f, dtype=REG)
    return pd.DataFrame(dict(time_utc_ns=a["ms"].astype(np.int64) * 1_000_000, bid=a["bid"].astype(float), ask=a["ask"].astype(float),
                             bid_vol=a["bv"].astype(np.float32), ask_vol=a["av"].astype(np.float32)))


def m1(t: pd.DataFrame) -> pd.DataFrame:
    k = t.time_utc_ns // 60_000_000_000 * 60_000_000_000
    g = t.groupby(k)
    o = pd.DataFrame({f"{s}_{x}": getattr(g[s], x if x != "open" else "first")() if x not in ("high", "low", "close") else
                      {"high": g[s].max, "low": g[s].min, "close": g[s].last}[x]() for s in ("bid", "ask") for x in ("open", "high", "low", "close")})
    o["bid_vol"] = g.bid_vol.sum(); o["ask_vol"] = g.ask_vol.sum(); o["n_ticks"] = g.size()
    return o.rename_axis("time_utc_ns").reset_index()


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("--out", required=True); ap.add_argument("--out-sellado", required=True); a = ap.parse_args()
    src = Path(a.src); sim = src.name; out = Path(a.out); outs = Path(a.out_sellado); out.mkdir(parents=True, exist_ok=True); outs.mkdir(parents=True, exist_ok=True)
    escritores = {}; m1s = []; cal = {}; sell = []
    for f in sorted((src / "ticks").glob("*.bin")):
        t = leer(f)
        if len(t) == 0: cal[f.stem] = dict(ticks=0); continue
        ho = t[t.time_utc_ns >= FRONTERA_NS]; t = t[t.time_utc_ns < FRONTERA_NS]
        if len(ho): sell.append(ho)
        if len(t) == 0: continue
        dt_ = np.diff(t.time_utc_ns.values)
        cal[f.stem] = dict(ticks=int(len(t)), no_monotono=int((dt_ < 0).sum()), huecos_5min=int((dt_ > 300e9).sum()),
                           bid_mayor_ask=int((t.bid > t.ask).sum()), precio_no_positivo=int(((t.bid <= 0) | (t.ask <= 0)).sum()))
        y = f.stem[:4]; tb = pa.Table.from_pandas(t, preserve_index=False)
        if y not in escritores: escritores[y] = pq.ParquetWriter(out / f"{sim}_ticks_{y}.parquet", tb.schema, compression="zstd")
        escritores[y].write_table(tb); m1s.append(m1(t))
    for w in escritores.values(): w.close()
    pd.concat(m1s, ignore_index=True).to_parquet(out / f"{sim}_m1.parquet", index=False)
    (out / "calidad.json").write_text(json.dumps(cal, indent=0), encoding="utf-8")
    if sell:
        s = pd.concat(sell, ignore_index=True); s.to_parquet(outs / f"{sim}_frontera_20260930_22z_ticks.parquet", index=False)
    print(sim, "dias", len(cal), "ticks dev", sum(v.get("ticks", 0) for v in cal.values()), "| ticks movidos al sellado", sum(len(x) for x in sell))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
