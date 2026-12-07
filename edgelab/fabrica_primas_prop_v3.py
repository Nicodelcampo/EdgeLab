"""Tanda 3 de FABRICA_PRIMAS_PROP: 5 familias economicas sin sesgo direccional de acciones para props.

Familias:
  1. FAM_CURVA_TASAS_STEEPENER : empinamiento/aplanamiento neutral en vol ZN vs ZB (21/63/126d, banda >=0.33, reb 5d)
  2. FAM_COMMOD_XSEC_MOM       : momentum cross-sectional L/S en 5 commodities CME (GC, SI, HG, CL, NG, reb 10d)
  3. FAM_METALES_RATIO_MACRO   : valor relativo ratios de metales vol-neutral (GC/HG y GC/SI, 63/126d, reb 5d)
  4. FAM_EVENTOS_FOMC_DRIFT    : drift calendario pre-FOMC (t+1 en {0,1}) multi-activo 1/vol (ES, ZB, GLD)
  5. FAM_SECTORES_XSEC_MOM     : momentum L/S neutral al mercado 6m-1m en 9 SPDR (reb 21d)

Todas estrictamente causales (`shift(1)`), exceso de caja K66, costos K34/K33, tamiz con
`|corr_normal_DESC| <= 0.30` contra Carril2_Sell16 y HOLDOUT A5 / TERMINAL >= 2026-10-01 -> NaN.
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
    _cme_fric_pct_df,
    _sellar_a5,
    aplicar_posiciones_y_costos_d1,
    cargar_cme_d1_limpio,
    tamizar_y_empaquetar_prop,
)
from edgelab.fabrica_primas_prop_v2 import (  # noqa: E402
    SECTORES_SPDR,
    _cargar_yahoo_v2,
    _rf_diaria,
)
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.metasimu.bloques_transferidos import _xsec_pesos_normalizados  # noqa: E402

CME_V3_INSTS: tuple[str, ...] = ("ES", "ZB", "ZN", "GC", "SI", "HG", "CL", "NG")
COMMOD_V3_INSTS: tuple[str, ...] = ("GC", "SI", "HG", "CL", "NG")


def _norm_idx_df(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.index = pd.to_datetime(out.index).tz_localize(None).normalize()
    return out[~out.index.duplicated(keep="last")].sort_index()


def generar_curva_tasas_steepener(cme_bars: dict[str, pd.DataFrame], reb_cada: int = 5) -> dict[str, pd.Series]:
    """Familia 1 V3: Steepener/Flattener ZN vs ZB vol-neutral con banda muerta |sig| >= 0.33."""
    idx = cme_bars["ZN"].index.intersection(cme_bars["ZB"].index)
    C_df = pd.DataFrame(
        {"ZN": cme_bars["ZN"]["c"].reindex(idx).ffill(), "ZB": cme_bars["ZB"]["c"].reindex(idx).ffill()},
        index=idx,
    )
    R_df = C_df.pct_change().clip(-0.15, 0.15)
    vol30 = R_df.rolling(30, min_periods=15).std().clip(lower=1e-4)

    r_sp = (R_df["ZN"] / vol30["ZN"]) - (R_df["ZB"] / vol30["ZB"])
    sig_raw = sum(np.sign(r_sp.rolling(lb, min_periods=lb).sum()) for lb in (21, 63, 126)) / 3.0
    sig = sig_raw.iloc[:: max(int(reb_cada), 1)].reindex(idx).ffill().fillna(0.0)
    sig = sig.where(sig.abs() >= 0.33, 0.0)

    w_zn = sig / vol30["ZN"]
    w_zb = -sig / vol30["ZB"]
    gross = (w_zn.abs() + w_zb.abs()).replace(0.0, np.nan)
    W = pd.DataFrame({"ZN": (w_zn / gross).fillna(0.0), "ZB": (w_zb / gross).fillna(0.0)}, index=idx)

    fric = _cme_fric_pct_df({"ZN": cme_bars["ZN"], "ZB": cme_bars["ZB"]}, idx)
    return {
        "net_1x": aplicar_posiciones_y_costos_d1(R_df, W, fric, 1.0),
        "net_2x": aplicar_posiciones_y_costos_d1(R_df, W, fric, 2.0),
    }


def generar_commod_xsec_mom(cme_bars: dict[str, pd.DataFrame], reb_cada: int = 10) -> dict[str, pd.Series]:
    """Familia 2 V3: Momentum cross-sectional L/S (k=2) en commodities CME (GC, SI, HG, CL, NG)."""
    keys = [k for k in COMMOD_V3_INSTS if k in cme_bars]
    idx = pd.DatetimeIndex(sorted({d for k in keys for d in cme_bars[k].index}))
    C_df = pd.DataFrame({k: cme_bars[k]["c"].reindex(idx).ffill() for k in keys}, index=idx)
    R_df = C_df.pct_change().clip(-0.20, 0.20)
    vol30 = R_df.rolling(30, min_periods=15).std().clip(lower=1e-4)
    inv_vol = 1.0 / vol30

    score = 0.5 * ((C_df / C_df.shift(63) - 1.0) / vol30) + 0.5 * ((C_df / C_df.shift(126) - 1.0) / vol30)
    W = _xsec_pesos_normalizados(score, inv_vol, k=2, reb_cada=reb_cada)
    fric = _cme_fric_pct_df({k: cme_bars[k] for k in keys}, idx)
    return {
        "net_1x": aplicar_posiciones_y_costos_d1(R_df, W, fric, 1.0),
        "net_2x": aplicar_posiciones_y_costos_d1(R_df, W, fric, 2.0),
    }


def generar_metales_ratio_macro(cme_bars: dict[str, pd.DataFrame], reb_cada: int = 5) -> dict[str, pd.Series]:
    """Familia 3 V3: Relative-value vol-neutral sobre ratios de metales GC/HG y GC/SI."""
    pares = [("GC", "HG"), ("GC", "SI")]
    s1, s2 = [], []
    for a, b in pares:
        if a not in cme_bars or b not in cme_bars:
            continue
        idx = cme_bars[a].index.intersection(cme_bars[b].index)
        C_df = pd.DataFrame({a: cme_bars[a]["c"].reindex(idx).ffill(), b: cme_bars[b]["c"].reindex(idx).ffill()}, index=idx)
        R_df = C_df.pct_change().clip(-0.20, 0.20)
        vol30 = R_df.rolling(30, min_periods=15).std().clip(lower=1e-4)

        ratio = C_df[a] / C_df[b].clip(lower=1e-6)
        sig_raw = (
            0.5 * np.sign(ratio / ratio.rolling(63, min_periods=30).mean() - 1.0)
            + 0.5 * np.sign(ratio / ratio.rolling(126, min_periods=60).mean() - 1.0)
        )
        sig = sig_raw.iloc[:: max(int(reb_cada), 1)].reindex(idx).ffill().fillna(0.0)

        wa = sig / vol30[a]
        wb = -sig / vol30[b]
        gross = (wa.abs() + wb.abs()).replace(0.0, np.nan)
        W = pd.DataFrame({a: (wa / gross).fillna(0.0), b: (wb / gross).fillna(0.0)}, index=idx)
        fric = _cme_fric_pct_df({a: cme_bars[a], b: cme_bars[b]}, idx)
        s1.append(aplicar_posiciones_y_costos_d1(R_df, W, fric, 1.0))
        s2.append(aplicar_posiciones_y_costos_d1(R_df, W, fric, 2.0))

    return {"net_1x": pd.concat(s1, axis=1).mean(axis=1), "net_2x": pd.concat(s2, axis=1).mean(axis=1)}


def generar_eventos_fomc_drift(
    cme_bars: dict[str, pd.DataFrame],
    yahoo_bars: dict[str, pd.DataFrame],
    events_df: pd.DataFrame,
    cboe_df: pd.DataFrame | None = None,
) -> dict[str, pd.Series]:
    """Familia 4 V3: Drift pre-FOMC determinista (t+1 en {0,1}) en canasta 1/vol (ES, ZB, GLD)."""
    idx = cme_bars["ES"].index.intersection(cme_bars["ZB"].index)
    if "GLD" in yahoo_bars:
        idx = idx.intersection(yahoo_bars["GLD"].index)

    rf = _rf_diaria(cboe_df, idx)
    ret_cols: dict[str, pd.Series] = {
        "ES": cme_bars["ES"]["c"].reindex(idx).ffill().pct_change().clip(-0.20, 0.20),
        "ZB": cme_bars["ZB"]["c"].reindex(idx).ffill().pct_change().clip(-0.20, 0.20),
    }
    fric_cme = _cme_fric_pct_df({"ES": cme_bars["ES"], "ZB": cme_bars["ZB"]}, idx)
    fric_cols: dict[str, pd.Series] = {"ES": fric_cme["ES"], "ZB": fric_cme["ZB"]}

    if "GLD" in yahoo_bars:
        ret_cols["GLD"] = yahoo_bars["GLD"]["c"].reindex(idx).ffill().pct_change().clip(-0.20, 0.20) - rf
        fric_cols["GLD"] = pd.Series(FRIC_ETF_BPS / 1e4, index=idx)

    R_df = pd.DataFrame(ret_cols, index=idx)
    F_df = pd.DataFrame(fric_cols, index=idx)
    vol30 = R_df.rolling(30, min_periods=15).std().clip(lower=1e-4)

    ev_norm = _norm_idx_df(events_df)
    next_fomc_d = ev_norm["market_days_to_next_fomc"].reindex(idx).shift(-1)
    active = next_fomc_d.isin([0, 1]).fillna(False)

    inv_vol = (1.0 / vol30).where(active, 0.0).fillna(0.0)
    tot_iv = inv_vol.sum(axis=1).replace(0.0, np.nan)
    W = inv_vol.div(tot_iv, axis=0).fillna(0.0)
    return {
        "net_1x": aplicar_posiciones_y_costos_d1(R_df, W, F_df, 1.0),
        "net_2x": aplicar_posiciones_y_costos_d1(R_df, W, F_df, 2.0),
    }


def generar_sectores_xsec_mom(
    yahoo_bars: dict[str, pd.DataFrame],
    cboe_df: pd.DataFrame | None = None,
    reb_cada: int = 21,
) -> dict[str, pd.Series]:
    """Familia 5 V3: Momentum L/S neutral al mercado 6m-1m (k=3) en 9 sectores SPDR US."""
    keys = [k for k in SECTORES_SPDR if k in yahoo_bars]
    idx = yahoo_bars[keys[0]].index
    rf = _rf_diaria(cboe_df, idx)
    C_df = pd.DataFrame({k: yahoo_bars[k]["c"].reindex(idx).ffill() for k in keys}, index=idx)
    R_ex = C_df.pct_change().clip(-0.20, 0.20).sub(rf, axis=0)
    vol63 = R_ex.rolling(63, min_periods=30).std().clip(lower=1e-4)
    inv_vol = 1.0 / vol63

    score = (C_df / C_df.shift(126) - 1.0) - (C_df / C_df.shift(21) - 1.0)
    W = _xsec_pesos_normalizados(score, inv_vol, k=3, reb_cada=reb_cada)
    return {
        "net_1x": aplicar_posiciones_y_costos_d1(R_ex, W, FRIC_ETF_BPS / 1e4, 1.0),
        "net_2x": aplicar_posiciones_y_costos_d1(R_ex, W, FRIC_ETF_BPS / 1e4, 2.0),
    }


def tamizar_v3_ortogonal(
    df_1x: pd.DataFrame,
    df_2x: pd.DataFrame,
    blq: pd.Series,
    c2_anchor: pd.Series,
    max_corr_normal_desc: float = 0.30,
) -> dict[str, Any]:
    """Tamiz DESC V3: exige tamiz base (Sh>0.15, Sh_2x>0, |corr_cola|<=0.25) y |corr_normal_DESC|<=0.30."""
    res = tamizar_y_empaquetar_prop(df_1x, df_2x, blq, c2_anchor)
    diag = res["diagnostico"]
    sobreviven: list[str] = []
    pesos_conf: dict[str, float] = {}

    for col in df_1x.columns:
        d = diag[col]
        c_norm_desc = float(d["DESC"]["corr_norm"])
        d["corr_normal_desc"] = c_norm_desc
        pasa_v3 = bool(d["pasa_tamiz_desc"] and abs(c_norm_desc) <= max_corr_normal_desc)
        d["pasa_tamiz_desc"] = pasa_v3
        if pasa_v3:
            sobreviven.append(col)
            pesos_conf[col] = d["mult_confianza"]
        else:
            d["banda_confianza"] = "C4_DESCARTE"
            d["mult_confianza"] = 0.0

    return {"diagnostico": diag, "sobreviven": sobreviven, "pesos_conf": pesos_conf}


def generar_familias_v3_dr(
    cme_dir: Path | None = None,
    primas_dir: Path | None = None,
    fecha_ini: str = "2011-01-01",
    fecha_fin: str = "2026-09-30",
) -> dict[str, Any]:
    """Construye las 5 familias V3 con sellado estricto A5 (HOLDOUT -> NaN)."""
    ffecha = int(fecha_fin.replace("-", ""))
    if ffecha >= 20261001:
        raise ValueError(f"Violacion TERMINAL en fecha_fin={fecha_fin}")

    base_cme = cme_dir or (ROOT / "data/m1nt8")
    cme_all = cargar_cme_d1_limpio(CME_V3_INSTS, m1_dir=base_cme, fecha_fin=ffecha)
    yahoo_all = _cargar_yahoo_v2(primas_dir=primas_dir, fecha_fin=ffecha)
    cboe_p = base_cme / "cboe_volatility_daily.parquet"
    cboe_df = pd.read_parquet(cboe_p) if cboe_p.exists() else None
    ev_p = base_cme / "us_market_events_calendar_2006_2026.parquet"
    events_df = pd.read_parquet(ev_p)

    raw = {
        "FAM_CURVA_TASAS_STEEPENER": generar_curva_tasas_steepener(cme_all),
        "FAM_COMMOD_XSEC_MOM": generar_commod_xsec_mom(cme_all),
        "FAM_METALES_RATIO_MACRO": generar_metales_ratio_macro(cme_all),
        "FAM_EVENTOS_FOMC_DRIFT": generar_eventos_fomc_drift(cme_all, yahoo_all, events_df, cboe_df),
        "FAM_SECTORES_XSEC_MOM": generar_sectores_xsec_mom(yahoo_all, cboe_df),
    }

    s1 = {k: _sellar_a5(v["net_1x"], fecha_ini, fecha_fin) for k, v in raw.items()}
    s2 = {k: _sellar_a5(v["net_2x"], fecha_ini, fecha_fin) for k, v in raw.items()}
    df_1x = pd.DataFrame(s1).sort_index()
    df_2x = pd.DataFrame(s2).sort_index()
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in df_1x.index], index=df_1x.index)
    mask_dr = blq.isin(["DESC", "REP"])
    return {"df_1x": df_1x.where(mask_dr, np.nan), "df_2x": df_2x.where(mask_dr, np.nan), "blq": blq}
