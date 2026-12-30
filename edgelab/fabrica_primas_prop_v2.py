"""Tanda 2 de FABRICA_PRIMAS_PROP: 5 familias economicas nuevas de baja correlacion para props.

Familias:
  1. FAM_XSEC_FX_G10_MEANREV  : reversion corta neutral USD en 7 pares FX G10 (-RSI5 + -r5d, reb 3d)
  2. FAM_XSEC_SECTORES_BAB    : Low-Beta / Low-Vol neutral al mercado en 9 SPDR (reb 21d)
  3. FAM_CREDITO_FTQ_ROTACION : rotacion semanal HYG vs TLT/IEF segun tendencia del spread HYG/LQD
  4. FAM_ESTAC_METALES_ENERGIA: estacionalidad calendario fisica (GC/SI/GLD ago/dic/ene, CL feb-may)
  5. FAM_GLOBAL_DUAL_MOM      : Dual Momentum mensual (SPY/QQQ/EFA/EEM/GLD/TLT vs SHY)

Todas estrictamente causales (`shift(1)`), exceso de caja K66, costos K34/K33 y HOLDOUT A5 -> NaN.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.fabrica_primas_prop import (  # noqa: E402
    FRIC_ETF_BPS,
    FRIC_FX_BPS,
    FX_PARES,
    _cme_fric_pct_df,
    _sellar_a5,
    aplicar_posiciones_y_costos_d1,
    cargar_cme_d1_limpio,
)
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.metasimu.bloques_transferidos import _xsec_pesos_normalizados  # noqa: E402
from edgelab.metasimu.generador import _rsi  # noqa: E402

SECTORES_SPDR: tuple[str, ...] = ("XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLB")
CREDITO_ETFS: tuple[str, ...] = ("HYG", "LQD", "TLT", "IEF")
GLOBAL_DM_ETFS: tuple[str, ...] = ("SPY", "QQQ", "EFA", "EEM", "GLD", "TLT")
TODOS_YAHOO_V2: tuple[str, ...] = tuple(dict.fromkeys((*FX_PARES, "SHY", "IEF", "TLT", "GLD", *SECTORES_SPDR, "HYG", "LQD", "SPY", "QQQ", "EFA", "EEM")))


def _cargar_yahoo_v2(primas_dir: Path | None = None, fecha_fin: int = 20260930, simbolos: tuple[str, ...] | None = None) -> dict[str, pd.DataFrame]:
    """Diarios de `simbolos` (por defecto, los de la tanda 2). Cada familia pide los suyos: la tanda 4 usó dos semanas la lista de ésta y perdió DBC sin aviso (K77)."""
    if fecha_fin >= 20261001:
        raise ValueError(f"Violacion TERMINAL en fecha_fin={fecha_fin}")
    base = primas_dir or (ROOT / "data/fabrica_primas_prop")
    out: dict[str, pd.DataFrame] = {}
    for sym in simbolos or TODOS_YAHOO_V2:
        fp = base / f"{sym}.parquet"
        if not fp.exists():
            continue
        df = pd.read_parquet(fp)
        df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
        if "fecha" not in df.columns:
            df["fecha"] = df.index.strftime("%Y%m%d").astype(np.int64)
        out[sym] = df.loc[df["fecha"] <= fecha_fin, ["o", "h", "l", "c", "v", "fecha"]].sort_index()
    return out


def exigir_activos(barras: dict[str, pd.DataFrame], pedidos: tuple[str, ...], familia: str) -> tuple[str, ...]:
    """Corta si a la familia le falta un activo de su regla, en vez de saltearlo y medir otra regla (K77)."""
    if faltan := [k for k in pedidos if k not in barras]: raise ValueError(f"{familia}: faltan {faltan}; sin ellos es otra regla")
    return pedidos


def _rf_diaria(cboe_df: pd.DataFrame | None, idx: pd.DatetimeIndex) -> pd.Series:
    if cboe_df is None or "risk_free_dtb3_prev" not in cboe_df.columns:
        return pd.Series(0.0, index=idx)
    cb = cboe_df["risk_free_dtb3_prev"].copy()
    cb.index = pd.to_datetime(cb.index).tz_localize(None).normalize()
    return (cb.reindex(idx).ffill().fillna(0.0) / 25200.0).clip(lower=0.0)


def generar_fx_g10_meanrev(fx_bars: dict[str, pd.DataFrame], reb_cada: int = 3) -> dict[str, pd.Series]:
    """Familia 1 V2: Reversion corta USD-neutral en 7 pares FX G10 (-RSI5 y -r5d)."""
    keys = sorted(fx_bars.keys())
    idx = pd.DatetimeIndex(sorted({d for df in fx_bars.values() for d in df.index}))
    C_df = pd.DataFrame({k: fx_bars[k]["c"].reindex(idx).ffill() for k in keys}, index=idx)
    R_df = C_df.pct_change().clip(-0.15, 0.15)
    vol30 = (R_df.rolling(30, min_periods=15).std() * np.sqrt(252.0)).clip(lower=0.04)
    inv_vol = 1.0 / vol30

    sc_neg_rsi = pd.DataFrame({col: -_rsi(C_df[col], 5) for col in keys}, index=idx)
    sc_neg_r5 = -(C_df / C_df.shift(5) - 1.0)
    p1, p2 = [], []
    for sc in (sc_neg_rsi, sc_neg_r5):
        W = _xsec_pesos_normalizados(sc, inv_vol, k=2, reb_cada=reb_cada)
        p1.append(aplicar_posiciones_y_costos_d1(R_df, W, FRIC_FX_BPS / 1e4, 1.0))
        p2.append(aplicar_posiciones_y_costos_d1(R_df, W, FRIC_FX_BPS / 1e4, 2.0))
    return {"net_1x": pd.concat(p1, axis=1).mean(axis=1), "net_2x": pd.concat(p2, axis=1).mean(axis=1)}


def generar_sectores_bab(yahoo_bars: dict[str, pd.DataFrame], cboe_df: pd.DataFrame | None = None, reb_cada: int = 21) -> dict[str, pd.Series]:
    """Familia 2 V2: Betting-Against-Beta / Low-Vol neutral en 9 sectores SPDR US."""
    keys = [k for k in SECTORES_SPDR if k in yahoo_bars]
    idx = yahoo_bars[keys[0]].index
    rf = _rf_diaria(cboe_df, idx)
    C_df = pd.DataFrame({k: yahoo_bars[k]["c"].reindex(idx).ffill() for k in keys}, index=idx)
    R_df = C_df.pct_change().clip(-0.20, 0.20).sub(rf, axis=0)
    vol63 = R_df.rolling(63, min_periods=30).std().clip(lower=1e-4)
    inv_vol = 1.0 / vol63
    # Score = -vol63 -> largos los 3 sectores menos volatiles, cortos los 3 mas volatiles
    W = _xsec_pesos_normalizados(-vol63, inv_vol, k=3, reb_cada=reb_cada)
    return {
        "net_1x": aplicar_posiciones_y_costos_d1(R_df, W, FRIC_ETF_BPS / 1e4, 1.0),
        "net_2x": aplicar_posiciones_y_costos_d1(R_df, W, FRIC_ETF_BPS / 1e4, 2.0),
    }


def generar_credito_ftq(yahoo_bars: dict[str, pd.DataFrame], cboe_df: pd.DataFrame | None = None, reb_cada: int = 5) -> dict[str, pd.Series]:
    """Familia 3 V2: Rotacion semanal HYG vs TLT/IEF segun spread HYG/LQD > SMA63."""
    idx = yahoo_bars["HYG"].index.intersection(yahoo_bars["LQD"].index).intersection(yahoo_bars["TLT"].index).intersection(yahoo_bars["IEF"].index)
    rf = _rf_diaria(cboe_df, idx)
    cols = ["HYG", "TLT", "IEF"]
    C_df = pd.DataFrame({k: yahoo_bars[k]["c"].reindex(idx).ffill() for k in ("HYG", "LQD", "TLT", "IEF")}, index=idx)
    R_ex = C_df[cols].pct_change().clip(-0.15, 0.15).sub(rf, axis=0)

    ratio = C_df["HYG"] / C_df["LQD"].clip(lower=1e-6)
    sma63 = ratio.rolling(63, min_periods=30).mean()
    risk_on = ratio > sma63

    W = pd.DataFrame(0.0, index=idx, columns=cols)
    last_w = np.zeros(3, dtype=np.float64)
    ro_arr = risk_on.to_numpy(dtype=bool)
    ok_arr = np.isfinite(sma63.to_numpy(dtype=np.float64))
    for i in range(len(idx)):
        if i % max(reb_cada, 1) == 0:
            if not ok_arr[i]:
                last_w = np.zeros(3, dtype=np.float64)
            elif ro_arr[i]:
                last_w = np.array([1.0, 0.0, 0.0], dtype=np.float64)
            else:
                last_w = np.array([0.0, 0.5, 0.5], dtype=np.float64)
        W.iloc[i] = last_w

    return {
        "net_1x": aplicar_posiciones_y_costos_d1(R_ex, W, FRIC_ETF_BPS / 1e4, 1.0),
        "net_2x": aplicar_posiciones_y_costos_d1(R_ex, W, FRIC_ETF_BPS / 1e4, 2.0),
    }


def generar_estacionalidad_commodities(
    cme_bars: dict[str, pd.DataFrame],
    yahoo_bars: dict[str, pd.DataFrame],
    cboe_df: pd.DataFrame | None = None,
) -> dict[str, pd.Series]:
    """Familia 4 V2: Estacionalidad calendario fisica (GC/SI/GLD en ago/dic/ene; CL en feb-may)."""
    syms_cme = [k for k in ("GC", "SI", "CL") if k in cme_bars]
    idx = yahoo_bars["GLD"].index
    rf = _rf_diaria(cboe_df, idx)

    ret_cols, fric_cols = {}, {}
    f_cme = _cme_fric_pct_df({k: cme_bars[k] for k in syms_cme}, idx)
    for k in syms_cme:
        ret_cols[k] = cme_bars[k]["c"].reindex(idx).ffill().pct_change().clip(-0.20, 0.20)
        fric_cols[k] = f_cme[k]
    if "GLD" in yahoo_bars:
        ret_cols["GLD"] = yahoo_bars["GLD"]["c"].reindex(idx).ffill().pct_change().clip(-0.20, 0.20) - rf
        fric_cols["GLD"] = pd.Series(FRIC_ETF_BPS / 1e4, index=idx)

    R_df = pd.DataFrame(ret_cols, index=idx)
    F_df = pd.DataFrame(fric_cols, index=idx)
    vol30 = R_df.rolling(30, min_periods=15).std().clip(lower=1e-4)
    # Mes calendario del dia SIGUIENTE (t+1), determinista y conocido de antemano en calendario CME
    next_month = pd.Series(idx.month, index=idx).shift(-1).ffill().to_numpy(dtype=np.int32)

    W = pd.DataFrame(0.0, index=idx, columns=R_df.columns)
    for col in R_df.columns:
        active = np.isin(next_month, (2, 3, 4, 5)) if col == "CL" else np.isin(next_month, (8, 12, 1))
        W.loc[active, col] = 1.0
    # Ponderar inversamente a volatilidad entre activos disponibles (tope <= 1/N por activo para exposicion acotada)
    iv = (W / vol30).fillna(0.0)
    tot_iv = (1.0 / vol30).sum(axis=1).replace(0, np.nan)
    W_norm = iv.div(tot_iv, axis=0).fillna(0.0)

    return {
        "net_1x": aplicar_posiciones_y_costos_d1(R_df, W_norm, F_df, 1.0),
        "net_2x": aplicar_posiciones_y_costos_d1(R_df, W_norm, F_df, 2.0),
    }


def generar_global_dual_mom(
    yahoo_bars: dict[str, pd.DataFrame],
    cboe_df: pd.DataFrame | None = None,
    reb_cada: int = 21,
) -> dict[str, pd.Series]:
    """Familia 5 V2: Dual Momentum mensual (top-2 de {SPY,QQQ,EFA,EEM,GLD,TLT} si r126 > SHY)."""
    keys = list(exigir_activos(yahoo_bars, GLOBAL_DM_ETFS, "GLOBAL_DUAL_MOM"))
    idx = yahoo_bars["SPY"].index.intersection(yahoo_bars["SHY"].index)
    rf = _rf_diaria(cboe_df, idx)
    C_df = pd.DataFrame({k: yahoo_bars[k]["c"].reindex(idx).ffill() for k in keys}, index=idx)
    shy_c = yahoo_bars["SHY"]["c"].reindex(idx).ffill()
    R_ex = C_df.pct_change().clip(-0.20, 0.20).sub(rf, axis=0)
    vol63 = R_ex.rolling(63, min_periods=20).std().clip(lower=1e-4)

    r126 = C_df / C_df.shift(126) - 1.0
    r126_shy = shy_c / shy_c.shift(126) - 1.0
    exc = r126.sub(r126_shy, axis=0)

    W = pd.DataFrame(0.0, index=idx, columns=keys)
    vals = exc.to_numpy(dtype=np.float64)
    iv = (1.0 / vol63).to_numpy(dtype=np.float64)
    last_w = np.zeros(len(keys), dtype=np.float64)
    for i in range(len(idx)):
        if i % max(reb_cada, 1) == 0:
            row = vals[i]
            ok = np.flatnonzero(np.isfinite(row) & np.isfinite(iv[i]) & (row > 0.0))
            w_new = np.zeros(len(keys), dtype=np.float64)
            if len(ok):
                top = ok[np.argsort(row[ok])[-2:]]
                raw = iv[i, top]
                w_new[top] = raw / np.sum(raw)
            last_w = w_new
        W.iloc[i] = last_w

    return {
        "net_1x": aplicar_posiciones_y_costos_d1(R_ex, W, FRIC_ETF_BPS / 1e4, 1.0),
        "net_2x": aplicar_posiciones_y_costos_d1(R_ex, W, FRIC_ETF_BPS / 1e4, 2.0),
    }


def generar_familias_v2_dr(
    cme_dir: Path | None = None,
    primas_dir: Path | None = None,
    fecha_ini: str = "2011-01-01",
    fecha_fin: str = "2026-09-30",
) -> dict[str, Any]:
    """Construye las 5 familias V2 con sellado estricto A5 (HOLDOUT -> NaN)."""
    cme_all = cargar_cme_d1_limpio(("GC", "SI", "CL"), m1_dir=cme_dir, fecha_fin=int(fecha_fin.replace("-", "")))
    yahoo_all = _cargar_yahoo_v2(primas_dir=primas_dir, fecha_fin=int(fecha_fin.replace("-", "")))
    cboe_p = (cme_dir or (ROOT / "data/m1nt8")) / "cboe_volatility_daily.parquet"
    cboe_df = pd.read_parquet(cboe_p) if cboe_p.exists() else None
    fx_bars = {k: yahoo_all[k] for k in FX_PARES if k in yahoo_all}

    raw = {
        "FAM_XSEC_FX_G10_MEANREV": generar_fx_g10_meanrev(fx_bars),
        "FAM_XSEC_SECTORES_BAB": generar_sectores_bab(yahoo_all, cboe_df),
        "FAM_CREDITO_FTQ_ROTACION": generar_credito_ftq(yahoo_all, cboe_df),
        "FAM_ESTAC_METALES_ENERGIA": generar_estacionalidad_commodities(cme_all, yahoo_all, cboe_df),
        "FAM_GLOBAL_DUAL_MOM": generar_global_dual_mom(yahoo_all, cboe_df),
    }

    s1 = {k: _sellar_a5(v["net_1x"], fecha_ini, fecha_fin) for k, v in raw.items()}
    s2 = {k: _sellar_a5(v["net_2x"], fecha_ini, fecha_fin) for k, v in raw.items()}
    df_1x = pd.DataFrame(s1).sort_index()
    df_2x = pd.DataFrame(s2).sort_index()
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in df_1x.index], index=df_1x.index)
    mask_dr = blq.isin(["DESC", "REP"])
    return {"df_1x": df_1x.where(mask_dr, np.nan), "df_2x": df_2x.where(mask_dr, np.nan), "blq": blq}
