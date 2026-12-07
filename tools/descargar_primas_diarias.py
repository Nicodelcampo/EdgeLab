#!/usr/bin/env python3
"""Capa 1 de FABRICA_PRIMAS_PROP: descarga series diarias limpias FX G10 y ETFs macro (< 2026-10-01).

Uso:
  python tools/descargar_primas_diarias.py
"""
from __future__ import annotations

import hashlib
import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data/fabrica_primas_prop"
CORTE = pd.Timestamp("2026-10-01")
DESDE_TS = int(pd.Timestamp("2005-06-01").timestamp())
CORTE_TS = int(CORTE.timestamp())

FX_G10 = {
    "EURUSD": ("EURUSD=X", False),
    "GBPUSD": ("GBPUSD=X", False),
    "JPYUSD": ("USDJPY=X", True),
    "AUDUSD": ("AUDUSD=X", False),
    "CADUSD": ("USDCAD=X", True),
    "CHFUSD": ("USDCHF=X", True),
    "NZDUSD": ("NZDUSD=X", False),
}
ETFS_MACRO = (
    "SHY", "IEI", "IEF", "TLT", "GLD", "DBC", "SPY", "QQQ", "EFA", "EEM",
    "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLB",
    "HYG", "LQD",
)


def _yahoo_ohlc(sym: str, ajustar_adjclose: bool = False, invertir: bool = False) -> tuple[pd.DataFrame, str]:
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(sym)}"
        f"?period1={DESDE_TS}&period2={CORTE_TS}&interval=1d&events=div,split"
    )
    raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=45).read()
    j = json.loads(raw)["chart"]["result"][0]
    q = j["indicators"]["quote"][0]
    off = int(j["meta"].get("gmtoffset", 0))
    idx = (pd.to_datetime(j["timestamp"], unit="s") + pd.Timedelta(seconds=off)).normalize()

    df = pd.DataFrame({
        "o": q["open"],
        "h": q["high"],
        "l": q["low"],
        "c": q["close"],
        "v": q.get("volume") or 0.0,
    }, index=idx)

    if ajustar_adjclose and "adjclose" in j["indicators"] and j["indicators"]["adjclose"]:
        adj = pd.Series(j["indicators"]["adjclose"][0]["adjclose"], index=idx, dtype=float)
        ratio = (adj / df["c"]).replace([np.inf, -np.inf], np.nan).ffill().fillna(1.0)
        for col in ("o", "h", "l", "c"):
            df[col] = df[col] * ratio

    df = df.dropna(subset=["o", "h", "l", "c"])
    df = df[(df["o"] > 0) & (df["h"] > 0) & (df["l"] > 0) & (df["c"] > 0)]
    df = df[~df.index.duplicated(keep="last")]
    df = df.loc[(df.index < CORTE) & (df.index.dayofweek < 5)].sort_index()

    if invertir:
        inv = pd.DataFrame({
            "o": 1.0 / df["o"],
            "h": 1.0 / df["l"],
            "l": 1.0 / df["h"],
            "c": 1.0 / df["c"],
            "v": df["v"],
        }, index=df.index)
        df = inv

    df["fecha"] = df.index.strftime("%Y%m%d").astype(np.int64)
    return df, hashlib.sha256(raw).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    proc = {}
    for nombre, (sym, inv) in FX_G10.items():
        df, sha = _yahoo_ohlc(sym, ajustar_adjclose=False, invertir=inv)
        fp = OUT_DIR / f"{nombre}.parquet"
        df.to_parquet(fp)
        proc[nombre] = {
            "clase": "FX_G10",
            "simbolo": sym,
            "invertido": inv,
            "desde": str(df.index.min().date()),
            "hasta": str(df.index.max().date()),
            "n": int(len(df)),
            "sha256": sha,
        }
        print(f"FX {nombre:7s}: {len(df)} barras ({df.index.min().date()} .. {df.index.max().date()})", flush=True)

    for sym in ETFS_MACRO:
        df, sha = _yahoo_ohlc(sym, ajustar_adjclose=True, invertir=False)
        fp = OUT_DIR / f"{sym}.parquet"
        df.to_parquet(fp)
        proc[sym] = {
            "clase": "ETF_MACRO",
            "simbolo": sym,
            "invertido": False,
            "desde": str(df.index.min().date()),
            "hasta": str(df.index.max().date()),
            "n": int(len(df)),
            "sha256": sha,
        }
        print(f"ETF {sym:6s}: {len(df)} barras ({df.index.min().date()} .. {df.index.max().date()})", flush=True)

    (OUT_DIR / "PROCEDENCIA.json").write_text(
        json.dumps({"fuente": "Yahoo Finance v8 chart (< 2026-10-01)", "activos": proc}, indent=2),
        encoding="utf-8",
    )
    print(f"Listo: {len(proc)} activos guardados en {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
