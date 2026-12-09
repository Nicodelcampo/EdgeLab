#!/usr/bin/env python3
"""DONCH-TRANSFER (pre-registro docs/research/donch_transfer_20261209/PREREGISTRO.md): el Donchian de AlgoTradingHub en 14 futuros
(literal L y escalado por volatilidad V) y en BTC/ETH (velas de 15 min). Reusa el motor de tools/ath_lote2.py.

  python tools/ath_donch_transfer.py --bloque DESC [--pruebas L-ES,V-GC,C-L-BTCUSDT,...]
"""
from __future__ import annotations

import argparse, json, sys
from contextlib import nullcontext
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import ath_lote2 as L2  # noqa: E402
import ath_plantillas as P  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

OUT = ROOT / "docs/research/donch_transfer_20261209"
PRE = "docs/research/donch_transfer_20261209/PREREGISTRO.md"
FUT_L = ["6B", "6E", "CL", "EMD", "ES", "HG", "NG", "NQ", "RTY", "SI", "YM", "ZB", "ZN"]
FUT_V = FUT_L + ["GC"]
ESTIMADOS = {"CL", "EMD", "HG", "NG", "SI", "ZB", "ZN"}
CRIPTO = ["BTCUSDT", "ETHUSDT"]


def atr_pct_por_vela(B) -> np.ndarray:
    S = B["S"]; pct = (S.atr20 / S.c.shift(1)).reindex(B["ses"]).to_numpy()
    return pct


def k_gc() -> float:
    """k = 0,005 / mediana del ATR20% de GC en sesiones DESC (target-free)."""
    B = L2.base("GC"); S = B["S"]; pct = (S.atr20 / S.c.shift(1))
    blq = np.array([a5_bloque(int(pd.Timestamp(d).strftime("%Y%m%d"))) for d in S.index])
    return float(0.005 / np.nanmedian(pct.to_numpy()[blq == "DESC"]))


def base_cripto(sym: str, m1: bool = False, excluir_vistos: bool = False) -> dict:
    ruta = ROOT / (f"data/crypto_binance_um_1m/{sym}_1m.parquet" if m1 else f"data/crypto_binance_15m_calib/{sym}_15m.parquet")
    d = pd.read_parquet(ruta, columns=["open", "high", "low", "close"]).sort_index()
    t = pd.DatetimeIndex(d.index); dia = t.normalize()
    fechas = pd.Index(dia.unique()); bmap = {f: a5_bloque(int(f.strftime("%Y%m%d"))) for f in fechas}
    if excluir_vistos:                                     # meses ya leídos en 15 min (PREREGISTRO_CRIPTO_M1): fuera, como no permitidos
        bmap = {f: ("VISTO" if pd.Timestamp("2024-01-01") <= f < pd.Timestamp("2025-12-01") else b) for f, b in bmap.items()}
    blq = np.array([bmap[f] for f in dia])
    B = dict(sym=sym, t=t, o=d.open.to_numpy(float), h=d.high.to_numpy(float), l=d.low.to_numpy(float), c=d.close.to_numpy(float),
             ratio=np.ones(len(d)), ses=np.asarray(dia), blq=blq, ok=np.isin(blq, P.PERMITIDOS), hm=np.asarray(t.hour * 60 + t.minute),
             wd=np.asarray(t.weekday), dia=np.asarray(dia), ns=t.asi8, fric_pct={"base": 0.002, "adverso": 0.003})
    S = pd.DataFrame(dict(h=B["h"], l=B["l"], c=B["c"], s=B["ses"])).groupby("s").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
    tr = np.maximum(S.h - S.l, np.maximum((S.h - S.c.shift()).abs(), (S.l - S.c.shift()).abs()))
    S["atr20"] = tr.rolling(20).mean().shift(1); B["S"] = S
    return B


def pruebas() -> list:
    return [f"L-{s}" for s in FUT_L] + [f"V-{s}" for s in FUT_V] + [f"C-{m}-{s}" for s in CRIPTO for m in ("L", "V")]


def pruebas_m1() -> list:
    return [f"M1-{m}-{s}" for s in CRIPTO for m in ("L", "V")] + [f"M1TODO-{m}-{s}" for s in CRIPTO for m in ("L", "V")]


def correr(nombre: str, bloque: str, k: float) -> dict:
    partes = nombre.split("-")
    if partes[0] == "C":
        modo, sym = partes[1], partes[2]; B = base_cripto(sym)
    elif partes[0] in ("M1", "M1TODO"):
        modo, sym = partes[1], partes[2]; B = base_cripto(sym, m1=True, excluir_vistos=partes[0] == "M1")
    else:
        modo, sym = partes[0], partes[1]; B = L2.base(sym)
    fsl = np.full(len(B["c"]), 0.005) if modo == "L" else k * atr_pct_por_vela(B)
    ctx = costos.estimados_permitidos(PRE) if sym in ESTIMADOS else nullcontext()
    with ctx:
        X = L2.regla_donch(B, bloque, fsl)
        return L2.evaluar(B, X, bloque, nombre)


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--bloque", choices=P.PERMITIDOS, required=True); ap.add_argument("--pruebas", default="")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True); L2.OUT = OUT
    k = k_gc(); print("k", k, flush=True)
    pedidas = ([p for p in a.pruebas.split(",") if p] if a.pruebas not in ("", "M1") else (pruebas_m1() if a.pruebas == "M1" else pruebas()))
    orden = sorted(pedidas, key=lambda n: n.split("-")[-1])                         # agrupa por símbolo (caché de datos)
    f = OUT / f"RESULTADO_{a.bloque}.json"; res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    res["_k"] = k
    for n in orden:
        res[n] = correr(n, a.bloque, k); print(n, res[n]["n"], round(res[n]["R_neto"], 3), flush=True)
        f.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
