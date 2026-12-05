"""Carga y cachea el universo multi-activo/multi-timeframe de 20 años (2006-01 -> 2026-09) para META_SIMULADOR_EDGELAB.

Fronteras estrictas:
- TERMINAL >= 2026-10-01 jamás se carga ni se usa.
- HOLDOUT A5 y EMBARGO se enmascaran con `mascara_dr_fechas` + `exigir_sin_holdout_no_abierto`.
- Fricciones CME/6E medidas en `edgelab.costos`; `6J` (USDJPY) bajo K33 `estimados_permitidos(PRE_PATH)`; ETFs con tabla explícita conservadora.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque, exigir_sin_holdout_no_abierto
from edgelab.research import m1_intradia, sqx_catalogo
from edgelab.metasimu import BARRAS_DIR, FAMILIA, PRE_PATH, ROOT

CME_D1 = ("ES", "NQ", "YM", "RTY", "GC")
CME_H1 = ("ES", "NQ", "YM", "GC")
FX_H1 = ("EURUSD", "USDJPY")
FX_TO_FUT = {"EURUSD": "6E", "USDJPY": "6J"}

ETFS_D1 = (
    "SPY", "TLT", "IEF", "GLD", "DBC", "HYG", "LQD", "EWG", "EWJ", "EWU",
    "XLK", "XLF", "XLE", "XLU", "XLV", "XLI",
)

ETF_CLASS = {
    "SPY": "Equity_US", "XLK": "Equity_Sector", "XLF": "Equity_Sector", "XLE": "Equity_Sector",
    "XLU": "Equity_Sector", "XLV": "Equity_Sector", "XLI": "Equity_Sector",
    "EWG": "Equity_Intl", "EWJ": "Equity_Intl", "EWU": "Equity_Intl",
    "TLT": "Rates", "IEF": "Rates", "HYG": "Credit", "LQD": "Credit",
    "GLD": "Commodities", "DBC": "Commodities",
}

ASSET_CLASS = {
    "ES": "Equity_US", "NQ": "Equity_US", "YM": "Equity_US", "RTY": "Equity_US", "GC": "Commodities",
    "ES_H1": "Equity_US", "NQ_H1": "Equity_US", "YM_H1": "Equity_US", "GC_H1": "Commodities",
    "EURUSD_H1": "FX", "USDJPY_H1": "FX",
    **ETF_CLASS,
}

# Fricción round-turn estimada conservadora en bps para ETFs (estrés 2x multiplica por 2)
ETF_FRIC_RT_BPS = {
    "SPY": 4.0, "TLT": 4.0, "IEF": 4.0, "GLD": 4.0,
    "HYG": 6.0, "LQD": 6.0, "XLK": 6.0, "XLF": 6.0, "XLE": 6.0, "XLU": 6.0, "XLV": 6.0, "XLI": 6.0,
    "EWG": 8.0, "EWJ": 8.0, "EWU": 8.0, "DBC": 8.0,
}

FECHA_INICIO_INT = 20060103
FECHA_FIN_INT = 20260930


@dataclass
class SerieActiva:
    key: str
    symbol: str
    timeframe: str        # "D1" | "H1"
    asset_class: str
    has_ohlc: bool
    df: pd.DataFrame      # columns: c, [o,h,l,v], fecha (int YYYYMMDD), dow (int), fric_rt_pct (float)


INVERSE_QUOTED_CME = {"6J"}


def _friccion_cme_pct(inst: str, close_ser: pd.Series) -> pd.Series:
    if inst in INVERSE_QUOTED_CME:
        with costos.estimados_permitidos(PRE_PATH):
            pts = float(costos.friccion_rt_puntos(inst, "base"))
    else:
        pts = float(costos.friccion_rt_puntos(inst, "base"))
    # CME 6J cotiza en USD/JPY (~0.0085), mientras Dukascopy USDJPY cotiza en JPY/USD (~115):
    # la conversión porcentual exacta de pts_usd sobre precio x = JPY/USD es pts_usd * x.
    if inst in INVERSE_QUOTED_CME and float(close_ser.median()) > 1.0:
        return (pts * close_ser.clip(lower=1e-6)).astype(np.float64)
    return (pts / close_ser.clip(lower=1e-6)).astype(np.float64)


def _build_dukascopy_h1(sym: str) -> pd.DataFrame:
    csv_path = ROOT / "data/m1dk" / f"{sym}_M1_dukas-M1-.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Falta CSV Dukascopy: {csv_path}")
    chunks = []
    for ch in pd.read_csv(
        csv_path,
        usecols=["Date", "Time", "Open", "High", "Low", "Close", "Volume"],
        dtype={"Date": str, "Time": str, "Open": float, "High": float, "Low": float, "Close": float, "Volume": float},
        chunksize=1_200_000,
    ):
        ch = ch[(ch["Date"] >= "20051201") & (ch["Date"] <= "20260930")]
        if not len(ch):
            continue
        dt_ny = pd.to_datetime(ch["Date"] + " " + ch["Time"], format="%Y%m%d %H:%M:%S") - pd.Timedelta(hours=7)
        ch = ch.assign(dt_ny=dt_ny).set_index("dt_ny")[["Open", "High", "Low", "Close", "Volume"]]
        ch.columns = ["o", "h", "l", "c", "v"]
        td = ch.index + pd.Timedelta(hours=6)
        clave = td.floor("60min")
        g = ch.groupby(clave)
        part = pd.DataFrame({"o": g["o"].first(), "h": g["h"].max(), "l": g["l"].min(), "c": g["c"].last(), "v": g["v"].sum()})
        chunks.append(part)

    raw = pd.concat(chunks).sort_index()
    # Combinar fronteras de chunks en la misma hora
    g2 = raw.groupby(level=0)
    B = pd.DataFrame({"o": g2["o"].first(), "h": g2["h"].max(), "l": g2["l"].min(), "c": g2["c"].last(), "v": g2["v"].sum()})
    B["fecha"] = np.asarray(B.index.normalize().strftime("%Y%m%d"), dtype=np.int64)
    B["dow"] = B.index.dayofweek
    B = B[(B.dow < 5) & (B.fecha < HOLDOUT_PRIMERA_SESION_INT) & (B.fecha >= 20051201)].copy()
    B.index = B.index - pd.Timedelta(hours=6)
    return B


def load_or_build_bars(use_cache: bool = True, include_fx_h1: bool = True) -> Dict[str, SerieActiva]:
    """Carga o construye todas las barras 20y (< 2026-10-01 estricto) con caché parquet en data/metasimu_cache/barras_v1."""
    BARRAS_DIR.mkdir(parents=True, exist_ok=True)
    out: Dict[str, SerieActiva] = {}

    # 1. Futuros CME (M1 NT8 -> D1 y H1)
    needed_cme = sorted(set(CME_D1) | set(CME_H1))
    for sym in needed_cme:
        keys_for_sym = []
        if sym in CME_D1:
            keys_for_sym.append((sym, "D1"))
        if sym in CME_H1:
            keys_for_sym.append((f"{sym}_H1", "H1"))

        missing = [k for k, _ in keys_for_sym if not (use_cache and (BARRAS_DIR / f"{k}.parquet").exists())]
        D_m1 = None
        if missing:
            D_m1 = m1_intradia.leer_m1nt8(ROOT / f"data/m1nt8/{sym}_M1_nonadj_utc.parquet")
            D_m1 = D_m1[D_m1.index < pd.Timestamp("2026-09-30 17:00:00")]

        for key, tf in keys_for_sym:
            pq = BARRAS_DIR / f"{key}.parquet"
            if use_cache and pq.exists():
                B = pd.read_parquet(pq)
            else:
                B = sqx_catalogo.barras_desde_m1(D_m1, tf)
                B = B[(B["fecha"] < HOLDOUT_PRIMERA_SESION_INT) & (B["fecha"] >= 20051201)].copy()
                B.to_parquet(pq)
            assert int(B["fecha"].max()) < HOLDOUT_PRIMERA_SESION_INT, f"TERMINAL leak en {key}"
            B = B.copy()
            B["fric_rt_pct"] = _friccion_cme_pct(sym, B["c"])
            out[key] = SerieActiva(key=key, symbol=sym, timeframe=tf, asset_class=ASSET_CLASS[key], has_ohlc=True, df=B)

    # 2. FX Intradía H1 (Dukascopy -7h NY -> H1)
    if include_fx_h1:
        for sym in FX_H1:
            key = f"{sym}_H1"
            pq = BARRAS_DIR / f"{key}.parquet"
            if use_cache and pq.exists():
                B = pd.read_parquet(pq)
            else:
                B = _build_dukascopy_h1(sym)
                B.to_parquet(pq)
            assert int(B["fecha"].max()) < HOLDOUT_PRIMERA_SESION_INT, f"TERMINAL leak en {key}"
            B = B.copy()
            B["fric_rt_pct"] = _friccion_cme_pct(FX_TO_FUT[sym], B["c"])
            out[key] = SerieActiva(key=key, symbol=sym, timeframe="H1", asset_class="FX", has_ohlc=True, df=B)

    # 3. ETFs D1 (20y close diario)
    for sym in ETFS_D1:
        pq = BARRAS_DIR / f"{sym}.parquet"
        if use_cache and pq.exists():
            B = pd.read_parquet(pq)
        else:
            raw = pd.read_parquet(ROOT / f"data/macro_risk_premia/{sym}.parquet")
            if raw.index.tz is not None:
                raw.index = raw.index.tz_convert("America/New_York").tz_localize(None)
            raw = raw.sort_index()
            s = pd.to_numeric(raw["val"], errors="coerce").dropna()
            B = pd.DataFrame({"c": s.to_numpy(np.float64)}, index=pd.DatetimeIndex(s.index.normalize()))
            B = B[~B.index.duplicated(keep="last")]
            B["fecha"] = np.asarray(B.index.strftime("%Y%m%d"), dtype=np.int64)
            B["dow"] = B.index.dayofweek
            B = B[(B["dow"] < 5) & (B["fecha"] < HOLDOUT_PRIMERA_SESION_INT) & (B["fecha"] >= 20050101)].copy()
            B.to_parquet(pq)
        assert int(B["fecha"].max()) < HOLDOUT_PRIMERA_SESION_INT, f"TERMINAL leak en {sym}"
        B = B.copy()
        B["fric_rt_pct"] = float(ETF_FRIC_RT_BPS[sym]) / 10_000.0
        out[sym] = SerieActiva(key=sym, symbol=sym, timeframe="D1", asset_class=ASSET_CLASS[sym], has_ohlc=False, df=B)

    return out


def mascara_dr_fechas(fechas_int: np.ndarray) -> np.ndarray:
    """Devuelve True solo en fechas DESC o REP de A5; False en HOLDOUT, EMBARGO o TERMINAL."""
    blqs = [a5_bloque(int(f)) for f in fechas_int]
    return np.asarray([b in ("DESC", "REP") for b in blqs], dtype=bool)


def verificar_universo_sin_holdout(fechas_int: np.ndarray, mask_valida: np.ndarray) -> None:
    """Asegura que ninguna celda activa del universo cae en HOLDOUT no abierto o TERMINAL."""
    activas = np.asarray(fechas_int, dtype=np.int64)[np.asarray(mask_valida, dtype=bool)]
    exigir_sin_holdout_no_abierto(activas.tolist(), FAMILIA)
