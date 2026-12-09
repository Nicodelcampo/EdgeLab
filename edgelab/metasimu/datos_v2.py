"""Universo expandido V2 (56 series reales 20y: 6 CME D1 + 39 ETFs D1 + 11 H1 globales) + estado macro causal.

Fronteras estrictas:
- TERMINAL >= 2026-10-01 jamás se lee ni entra en caché.
- HOLDOUT A5 / EMBARGO se enmascaran a NaN con `exigir_sin_holdout_no_abierto`.
- K33: ES, NQ, YM, RTY, GC, 6E medidos; 6J, EMD, CL, NKD bajo `costos.estimados_permitidos(PRE_PATH_V2)`; DAX 3 bps RT; ETFs tabla conservadora.
- K58: CSVs Dukascopy alineados `-7h -> America/New_York`; CBOE/índices tasas verificados `<= 17:00 NY`.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque, exigir_sin_holdout_no_abierto
from edgelab.metasimu import CACHE_DIR, ROOT
from edgelab.research import m1_intradia, sqx_catalogo

PRE_PATH_V2 = "docs/research/metasimu_v2_20261128/PREREGISTRO.md"
FAMILIA_V2 = "META_SIMULADOR_EDGELAB_V2"
BARRAS_V2_DIR = CACHE_DIR / "barras_v2"
OUT_V2_DIR = ROOT / "docs/research/metasimu_v2_20261128"

CME_D1_V2 = ("ES", "NQ", "YM", "RTY", "EMD", "GC")
CME_H1_V2 = ("ES", "NQ", "YM", "RTY", "EMD", "GC")
DK_H1_SPECS = {
    "EURUSD": ("EURUSD_M1_dukas-M1-.csv", "6E", 0.0),
    "USDJPY": ("USDJPY_M1_dukas-M1-.csv", "6J", 0.0),
    "WTI": ("LIGHTCMDUSD-M1-.csv", "CL", 0.0),
    "NIKKEI": ("JPNIDXJPY-M1-.csv", "NKD", 0.0),
    "DAX": ("DEUIDXEUR-M1-.csv", None, 0.0003),  # 3 bps RT conservador para DAX CFD/futuro
}

ETFS_D1_V2 = (
    "SPY",
    "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY",
    "EWA", "EWC", "EWG", "EWH", "EWJ", "EWP", "EWS", "EWT", "EWU", "EWW", "EWY", "EWZ",
    "TLT", "IEF", "IEI", "SHY", "TIP", "LQD", "HYG", "IYR",
    "GLD", "SLV", "DBC", "USO",
    "UUP", "FXE", "FXY", "FXA", "FXB",
)

ASSET_CLASS_V2 = {
    **{s: ("Commodities" if s == "GC" else "Equity_US") for s in CME_D1_V2},
    **{f"{s}_H1": ("Commodities" if s == "GC" else "Equity_US") for s in CME_H1_V2},
    "EURUSD_H1": "FX", "USDJPY_H1": "FX", "WTI_H1": "Commodities", "NIKKEI_H1": "Equity_Intl", "DAX_H1": "Equity_Intl",
    "SPY": "Equity_US",
    **{s: "Equity_Sector" for s in ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY")},
    **{s: "Equity_Intl" for s in ("EWA", "EWC", "EWG", "EWH", "EWJ", "EWP", "EWS", "EWT", "EWU", "EWW", "EWY", "EWZ")},
    **{s: "Rates" for s in ("TLT", "IEF", "IEI", "SHY", "TIP")},
    **{s: "Credit_REIT" for s in ("LQD", "HYG", "IYR")},
    **{s: "Commodities" for s in ("GLD", "SLV", "DBC", "USO")},
    **{s: "FX" for s in ("UUP", "FXE", "FXY", "FXA", "FXB")},
}

ETF_FRIC_RT_BPS_V2 = {
    "SPY": 4.0, "TLT": 4.0, "IEF": 4.0, "SHY": 4.0, "IEI": 5.0, "TIP": 5.0, "GLD": 4.0, "UUP": 5.0,
    "LQD": 6.0, "HYG": 6.0, "IYR": 6.0, "SLV": 6.0, "USO": 6.0, "FXE": 6.0, "FXY": 6.0, "FXA": 7.0, "FXB": 7.0,
    **{s: 6.0 for s in ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY")},
    **{s: 8.0 for s in ("EWA", "EWC", "EWG", "EWH", "EWJ", "EWP", "EWS", "EWT", "EWU", "EWW", "EWY", "EWZ")},
    "DBC": 8.0,
}

ESTIMADOS_K33 = {"6J", "EMD", "CL", "NKD"}
INVERSE_QUOTED_CME = {"6J"}


@dataclass
class SerieActivaV2:
    key: str
    symbol: str
    timeframe: str
    asset_class: str
    has_ohlc: bool
    df: pd.DataFrame


def _friccion_pct_series(inst: str | None, fallback_pct: float, close_ser: pd.Series) -> pd.Series:
    if inst is None:
        return pd.Series(float(fallback_pct), index=close_ser.index, dtype=np.float64)
    if inst in ESTIMADOS_K33:
        with costos.estimados_permitidos(PRE_PATH_V2):
            pts = float(costos.friccion_rt_puntos(inst, "base"))
    else:
        pts = float(costos.friccion_rt_puntos(inst, "base"))
    # CME 6J cotiza en USD/JPY, recíproco de Dukascopy USDJPY (JPY/USD): pts_usd * px_jpy
    if inst in INVERSE_QUOTED_CME and float(close_ser.median()) > 1.0:
        return (pts * close_ser.clip(lower=1e-6)).astype(np.float64)
    return (pts / close_ser.clip(lower=1e-6)).astype(np.float64)


def _build_dukascopy_h1_v2(csv_name: str) -> pd.DataFrame:
    csv_path = ROOT / "data/m1dk" / csv_name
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
        g = ch.groupby(td.floor("60min"))
        chunks.append(pd.DataFrame({"o": g["o"].first(), "h": g["h"].max(), "l": g["l"].min(), "c": g["c"].last(), "v": g["v"].sum()}))

    raw = pd.concat(chunks).sort_index()
    g2 = raw.groupby(level=0)
    B = pd.DataFrame({"o": g2["o"].first(), "h": g2["h"].max(), "l": g2["l"].min(), "c": g2["c"].last(), "v": g2["v"].sum()})
    B["fecha"] = np.asarray(B.index.normalize().strftime("%Y%m%d"), dtype=np.int64)
    B["dow"] = B.index.dayofweek
    B = B[(B.dow < 5) & (B.fecha < HOLDOUT_PRIMERA_SESION_INT) & (B.fecha >= 20051201)].copy()
    B.index = B.index - pd.Timedelta(hours=6)
    return B


def load_or_build_bars_v2(use_cache: bool = True) -> Dict[str, SerieActivaV2]:
    """Carga o construye las 56 series reales 20y (< 2026-10-01 estricto) con caché parquet en `barras_v2/`.

    K68/K70: las series CME (ES, NQ, YM, RTY, EMD, GC en D1 y H1) salen de M1 NT8 SIN ajustar el roll; quien las use con tenencias de
    varios días las excluye (motor V3-C, `tools/motor_v3c_20261208.py`) o usa `edgelab.metasimu.datos_fut.barras_futuro`."""
    BARRAS_V2_DIR.mkdir(parents=True, exist_ok=True)
    # Reutilizar barras ya cacheadas de v1 si existen y son válidas
    v1_dir = CACHE_DIR / "barras_v1"
    out: Dict[str, SerieActivaV2] = {}

    # 1. Futuros CME (6 D1 + 6 H1)
    for sym in sorted(set(CME_D1_V2) | set(CME_H1_V2)):
        targets = []
        if sym in CME_D1_V2:
            targets.append((sym, "D1"))
        if sym in CME_H1_V2:
            targets.append((f"{sym}_H1", "H1"))

        missing = [k for k, _ in targets if not (use_cache and ((BARRAS_V2_DIR / f"{k}.parquet").exists() or (v1_dir / f"{k}.parquet").exists()))]
        D_m1 = None
        if missing:
            D_m1 = m1_intradia.leer_m1nt8(ROOT / f"data/m1nt8/{sym}_M1_nonadj_utc.parquet")
            D_m1 = D_m1[D_m1.index < pd.Timestamp("2026-09-30 17:00:00")]

        for key, tf in targets:
            pq = BARRAS_V2_DIR / f"{key}.parquet"
            pq_v1 = v1_dir / f"{key}.parquet"
            if use_cache and pq.exists():
                B = pd.read_parquet(pq)
            elif use_cache and pq_v1.exists():
                B = pd.read_parquet(pq_v1)
                B.to_parquet(pq)
            else:
                B = sqx_catalogo.barras_desde_m1(D_m1, tf)
                B = B[(B["fecha"] < HOLDOUT_PRIMERA_SESION_INT) & (B["fecha"] >= 20051201)].copy()
                B.to_parquet(pq)
            assert int(B["fecha"].max()) < HOLDOUT_PRIMERA_SESION_INT, f"TERMINAL leak en {key}"
            B = B.copy()
            B["fric_rt_pct"] = _friccion_pct_series(sym, 0.0, B["c"])
            out[key] = SerieActivaV2(key=key, symbol=sym, timeframe=tf, asset_class=ASSET_CLASS_V2[key], has_ohlc=True, df=B)

    # 2. Dukascopy H1 (5 mercados globales)
    for sym, (csv_name, cost_inst, fallback_pct) in DK_H1_SPECS.items():
        key = f"{sym}_H1"
        pq = BARRAS_V2_DIR / f"{key}.parquet"
        pq_v1 = v1_dir / f"{key}.parquet"
        if use_cache and pq.exists():
            B = pd.read_parquet(pq)
        elif use_cache and pq_v1.exists():
            B = pd.read_parquet(pq_v1)
            B.to_parquet(pq)
        else:
            B = _build_dukascopy_h1_v2(csv_name)
            B.to_parquet(pq)
        assert int(B["fecha"].max()) < HOLDOUT_PRIMERA_SESION_INT, f"TERMINAL leak en {key}"
        B = B.copy()
        B["fric_rt_pct"] = _friccion_pct_series(cost_inst, fallback_pct, B["c"])
        out[key] = SerieActivaV2(key=key, symbol=sym, timeframe="H1", asset_class=ASSET_CLASS_V2[key], has_ohlc=True, df=B)

    # 3. 39 ETFs D1
    for sym in ETFS_D1_V2:
        pq = BARRAS_V2_DIR / f"{sym}.parquet"
        pq_v1 = v1_dir / f"{sym}.parquet"
        if use_cache and pq.exists():
            B = pd.read_parquet(pq)
        elif use_cache and pq_v1.exists():
            B = pd.read_parquet(pq_v1)
            B.to_parquet(pq)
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
        B["fric_rt_pct"] = float(ETF_FRIC_RT_BPS_V2[sym]) / 10_000.0
        out[sym] = SerieActivaV2(key=sym, symbol=sym, timeframe="D1", asset_class=ASSET_CLASS_V2[sym], has_ohlc=False, df=B)

    return out


def load_macro_state_daily(cal_dt: pd.DatetimeIndex) -> pd.DataFrame:
    """Estado macro causal (t-1): VIX, VIX/VIX3M, pendiente tasas TNX-IRX (< 2026-10-01)."""
    vix_df = pd.read_parquet(ROOT / "data/m1nt8/cboe_volatility_daily.parquet")
    if vix_df.index.tz is not None:
        vix_df.index = vix_df.index.tz_localize(None)
    vix = pd.to_numeric(vix_df["vix_close"], errors="coerce").reindex(cal_dt).ffill()

    def _idx_ser(name: str) -> pd.Series:
        df = pd.read_parquet(ROOT / f"data/macro_risk_premia/{name}.parquet")
        if df.index.tz is not None:
            df.index = df.index.tz_convert("America/New_York").tz_localize(None)
        df.index = df.index.normalize()
        return pd.to_numeric(df["val"], errors="coerce").groupby(level=0).last().reindex(cal_dt).ffill()

    vix3m = _idx_ser("IDX_VIX3M")
    tnx = _idx_ser("IDX_TNX")
    irx = _idx_ser("IDX_IRX")

    state = pd.DataFrame({
        "vix_prev": vix.shift(1),
        "vix_ratio_prev": (vix / vix3m.clip(lower=1.0)).shift(1),
        "yield_slope_prev": (tnx - irx).shift(1),
    }, index=cal_dt)
    return state


def mascara_dr_fechas_v2(fechas_int: np.ndarray) -> np.ndarray:
    return np.asarray([a5_bloque(int(f)) in ("DESC", "REP") for f in fechas_int], dtype=bool)


def verificar_sin_holdout_v2(fechas_int: np.ndarray, mask_valida: np.ndarray) -> None:
    activas = np.asarray(fechas_int, dtype=np.int64)[np.asarray(mask_valida, dtype=bool)]
    exigir_sin_holdout_no_abierto(activas.tolist(), FAMILIA_V2)
# K68: delega — entrega CME sin ajustar; cada consumidor declara su propio K68 (lo verifica tests/test_k68_lectores_nonadj.py)
