"""Simulador Cripto Realista (K28) para carteras Binance USDT-M / Hyperliquid / Lighter.

Modela:
- Costos explicitos por venue (maker, taker, spread por liquidez ADV20, impacto sqrt(USD/ADV20)).
- Ejecucion realista `post_only_fallback` (regla conservadora `atraviesa` en O/H/L + fallback TWAP-taker + seleccion adversa).
- Funding diario acumulado, penalidad de delisting (-30%) y riesgo intradia (H/L short-squeeze y excursion adversa).
- Custodia estricta anti-holdout >= 2026-10-01.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from cripto_pit_v2 import _safe_close_returns  # noqa: E402
from edgelab.cripto_builder_flujo import _assert_sin_terminal  # noqa: E402

PERFILES_VENUE: dict[str, dict[str, Any]] = {
    "binance_taker": {
        "mode": "taker",
        "maker_bps": 2.0,
        "taker_bps": 5.0,
        "base_spread_bps": 3.0,
        "k_impact": 0.15,
        "k_chase": 0.0,
        "adverse_bps": 0.0,
    },
    "binance_bnb_postonly": {
        "mode": "post_only_fallback",
        "maker_bps": 1.5,
        "taker_bps": 3.75,
        "base_spread_bps": 3.0,
        "k_impact": 0.15,
        "k_chase": 0.10,
        "adverse_bps": 1.0,
    },
    "hyperliquid_postonly": {
        "mode": "post_only_fallback",
        "maker_bps": 1.5,
        "taker_bps": 4.5,
        "base_spread_bps": 3.5,
        "k_impact": 0.18,
        "k_chase": 0.10,
        "adverse_bps": 1.0,
    },
    "lighter_postonly": {
        "mode": "post_only_fallback",
        "maker_bps": 0.0,
        "taker_bps": 0.0,
        "base_spread_bps": 4.0,
        "k_impact": 0.22,
        "k_chase": 0.12,
        "adverse_bps": 1.5,
    },
    "binance_bnb_po_60m": {
        "mode": "post_only_fallback",
        "maker_bps": 1.5,
        "taker_bps": 3.75,
        "base_spread_bps": 3.0,
        "k_impact": 0.15,
        "k_chase": 0.10,
        "adverse_bps": 1.5,
        "p_fill_cap": 0.80,
        "chase_bps_fijo": 1.0,
    },
    "hyperliquid_po_60m": {
        "mode": "post_only_fallback",
        "maker_bps": 1.5,
        "taker_bps": 4.5,
        "base_spread_bps": 3.5,
        "k_impact": 0.18,
        "k_chase": 0.10,
        "adverse_bps": 1.5,
        "p_fill_cap": 0.80,
        "chase_bps_fijo": 1.0,
    },
    "lighter_po_60m": {
        "mode": "post_only_fallback",
        "maker_bps": 0.0,
        "taker_bps": 0.0,
        "base_spread_bps": 4.0,
        "k_impact": 0.22,
        "k_chase": 0.12,
        "adverse_bps": 2.0,
        "p_fill_cap": 0.80,
        "chase_bps_fijo": 1.0,
    },
    "stress_40bps": {
        "mode": "taker",
        "maker_bps": 10.0,
        "taker_bps": 15.0,
        "base_spread_bps": 5.0,
        "k_impact": 0.30,
        "k_chase": 0.0,
        "adverse_bps": 0.0,
    },
}


def simular_cartera_cripto(
    O: pd.DataFrame,
    H: pd.DataFrame,
    L: pd.DataFrame,
    C: pd.DataFrame,
    QV: pd.DataFrame,
    F: pd.DataFrame,
    pos_w: pd.DataFrame,
    perfil: str = "binance_taker",
    capital_usd: float = 10_000.0,
    dinamico: bool = True,
    r_override: pd.DataFrame | None = None,
    overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Simula PnL y riesgo intradia causal de una matriz de pesos objetivo `pos_w`."""
    _assert_sin_terminal(C.index)
    if perfil not in PERFILES_VENUE:
        raise ValueError(f"Perfil desconocido {perfil!r}; usar {sorted(PERFILES_VENUE)}")

    cfg = dict(PERFILES_VENUE[perfil])
    if overrides:
        cfg.update(overrides)

    w = pos_w.reindex(index=C.index, columns=C.columns).shift(1).fillna(0.0)
    dw = w - w.shift(1).fillna(0.0)
    abs_dw = dw.abs()

    r_raw = r_override.reindex(index=C.index, columns=C.columns) if r_override is not None else _safe_close_returns(C, max_gap=5)
    delist_mask = (w != 0.0) & r_raw.isna()
    delist_hits = int(delist_mask.to_numpy().sum())
    r_clean = r_raw.fillna(0.0)

    if len(C.index) >= 3:
        med_h = float(pd.Series(C.index).diff().dropna().median().total_seconds()) / 3600.0
        bpd = max(1, int(round(24.0 / med_h))) if med_h > 0 else 1
    else:
        bpd = 1

    adv20 = (
        (
            QV.reindex(index=C.index, columns=C.columns)
            .rolling(20 * bpd, min_periods=5 * bpd)
            .median()
            .shift(1)
            * float(bpd)
        )
        .fillna(5e7)
        .clip(lower=1e5)
    )
    sigma_d = (
        (
            r_clean.rolling(20 * bpd, min_periods=10 * bpd)
            .std()
            .shift(1)
            * np.sqrt(float(bpd))
        )
        .fillna(0.03)
        .clip(lower=0.005, upper=0.25)
    )

    base_sp = float(cfg["base_spread_bps"])
    k_imp = float(cfg["k_impact"])
    if dinamico:
        half_spread_bps = base_sp * np.clip(np.sqrt(5e7 / adv20), 0.5, 4.0)
        trade_usd = abs_dw * float(capital_usd)
        impact_bps = (10_000.0 * k_imp * sigma_d * np.sqrt(trade_usd / adv20)).clip(upper=150.0)
    else:
        half_spread_bps = pd.DataFrame(base_sp, index=C.index, columns=C.columns)
        impact_bps = pd.DataFrame(0.0, index=C.index, columns=C.columns)

    taker_bps = float(cfg["taker_bps"])
    maker_bps = float(cfg["maker_bps"])
    adverse_bps = float(cfg["adverse_bps"])
    k_chase = float(cfg["k_chase"])

    taker_cost_1w = taker_bps + half_spread_bps + impact_bps

    if cfg["mode"] == "post_only_fallback":
        O_a = O.reindex(index=C.index, columns=C.columns)
        H_a = H.reindex(index=C.index, columns=C.columns)
        L_a = L.reindex(index=C.index, columns=C.columns)
        # Regla conservadora "atraviesa" (sin llenar si solo toca el nivel)
        fill_buy = (L_a < O_a * (1.0 - 0.0005)).fillna(False)
        fill_sell = (H_a > O_a * (1.0 + 0.0005)).fillna(False)
        is_maker = pd.DataFrame(
            np.where(dw > 0.0, fill_buy, np.where(dw < 0.0, fill_sell, False)),
            index=C.index,
            columns=C.columns,
            dtype=bool,
        )
        maker_cost_1w = maker_bps + adverse_bps + 0.5 * impact_bps
        chase_extra = float(cfg.get("chase_bps_fijo", 0.0))
        fallback_cost_1w = taker_cost_1w + 10_000.0 * k_chase * sigma_d + chase_extra
        p_cap = cfg.get("p_fill_cap")
        if p_cap is not None:
            # Limita el % de fill pasivo a la tasa medida intradia (p. ej. 60m)
            p_eff = np.clip(float(p_cap), 0.0, 1.0)
            blended_maker_1w = p_eff * maker_cost_1w + (1.0 - p_eff) * fallback_cost_1w
            cost_1w_bps = blended_maker_1w.where(is_maker, fallback_cost_1w)
            total_abs_dw = float(abs_dw.to_numpy().sum())
            maker_fill_rate = (
                float((abs_dw.where(is_maker, 0.0) * p_eff).to_numpy().sum() / total_abs_dw)
                if total_abs_dw > 1e-12
                else 0.0
            )
        else:
            cost_1w_bps = maker_cost_1w.where(is_maker, fallback_cost_1w)
            total_abs_dw = float(abs_dw.to_numpy().sum())
            maker_fill_rate = (
                float(abs_dw.where(is_maker, 0.0).to_numpy().sum() / total_abs_dw)
                if total_abs_dw > 1e-12
                else 0.0
            )
    else:
        cost_1w_bps = taker_cost_1w
        total_abs_dw = float(abs_dw.to_numpy().sum())
        maker_fill_rate = 0.0

    pnl_precio = (w * r_clean).sum(axis=1) * float(capital_usd)
    pnl_funding = (-w * F.reindex(index=C.index, columns=C.columns).fillna(0.0)).sum(axis=1) * float(capital_usd)
    pnl_costos = -(abs_dw * (cost_1w_bps / 10_000.0)).sum(axis=1) * float(capital_usd)
    pnl_delist = (delist_mask * (-0.30 * w.abs())).sum(axis=1) * float(capital_usd)

    pnl_neto = pnl_precio + pnl_funding + pnl_costos
    pnl_stress = pnl_neto + pnl_delist

    # Excursion adversa intradia (riesgo de short-squeeze y mechas adversas)
    c_prev = C.shift(1)
    L_a = L.reindex(index=C.index, columns=C.columns)
    H_a = H.reindex(index=C.index, columns=C.columns)
    adv_long = ((L_a / c_prev) - 1.0).clip(upper=0.0, lower=-0.95).fillna(0.0)
    adv_short = -((H_a / c_prev) - 1.0).clip(lower=0.0, upper=3.0).fillna(0.0)
    squeeze_diario = ((-w).clip(lower=0.0) * adv_short).sum(axis=1) * float(capital_usd)
    peor_dia_intradia = (
        w.clip(lower=0.0) * adv_long + (-w).clip(lower=0.0) * adv_short
    ).sum(axis=1) * float(capital_usd)
    eq_cum = pnl_neto.cumsum()
    eq_intradia_min = eq_cum.shift(1).fillna(0.0) + peor_dia_intradia
    mdd_intradia_usd = float((eq_intradia_min - eq_cum.cummax()).min()) if len(eq_cum) else 0.0
    max_squeeze_usd = float(squeeze_diario.min()) if len(squeeze_diario) else 0.0

    turnover_x_mes = float(total_abs_dw * 0.5) / max(1.0, (len(C) / float(bpd)) / 30.4)
    total_cost_usd = float((-pnl_costos).sum())
    avg_cost_bps_rt = (
        2.0 * (total_cost_usd / (total_abs_dw * float(capital_usd))) * 10_000.0
        if total_abs_dw > 1e-12
        else 0.0
    )

    return {
        "perfil": perfil,
        "capital_usd": float(capital_usd),
        "pnl_neto": pnl_neto,
        "pnl_stress": pnl_stress,
        "pnl_precio": pnl_precio,
        "pnl_funding": pnl_funding,
        "pnl_costos": pnl_costos,
        "peor_dia_intradia": peor_dia_intradia,
        "turnover_x_mes": round(turnover_x_mes, 2),
        "delist_hits": delist_hits,
        "maker_fill_rate": round(maker_fill_rate, 4),
        "avg_cost_bps_rt": round(avg_cost_bps_rt, 2),
        "max_squeeze_usd": round(max_squeeze_usd, 1),
        "mdd_intradia_usd": round(mdd_intradia_usd, 1),
    }
