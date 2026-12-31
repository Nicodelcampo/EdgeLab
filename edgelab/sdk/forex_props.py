"""Utilidades para props de Forex/CFDs: costos con swap asimétrico y órdenes límite fill-through."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
COSTOS_FX_PATH = "config/costos/forex_props_costos.json"


def tabla_costos_fx(root: Path | None = None) -> dict[str, Any]:
    base = Path(root) if root else ROOT
    return json.loads((base / COSTOS_FX_PATH).read_text(encoding="utf-8"))


def costo_fx_prop(
    simbolo: str,
    *,
    sesion: str = "solape_ldn_ny",
    dias_hold: float = 0.0,
    lado: int = 1,
    multiplicador: float = 1.0,
    root: Path | None = None,
) -> dict[str, Any]:
    """Devuelve costo RT (spread+comisión ajustado por sesión) + swap asimétrico estimado (pb).

    En `lado = 1` (largo) usa `swap_long_bps_dia`; en `lado = -1` (corto) usa `swap_short_bps_dia`.
    Swap negativo representa costo; positivo representa crédito (no se descuenta el costo total).
    """
    t = tabla_costos_fx(root)
    sym = simbolo.upper()
    if sym not in t["pares"]:
        raise KeyError(f"{sym}: sin costos estimados en {COSTOS_FX_PATH}")
    if sesion not in t["multiplicador_sesion"]:
        raise ValueError(f"sesion {sesion!r} inválida; válidas: {sorted(t['multiplicador_sesion'])}")
    info = t["pares"][sym]
    mult_s = float(t["multiplicador_sesion"][sesion])
    rt_bps = float(info["rt_bps"]) * mult_s * float(multiplicador)
    swap_dia = float(info["swap_long_bps_dia"] if lado >= 0 else info["swap_short_bps_dia"])
    # Swap asimétrico total (en bps de PnL: negativo = pérdida/costo, positivo = abono)
    swap_pnl_bps = swap_dia * float(dias_hold)
    # Costo neto efectivo (positivo = costo que resta al bruto)
    costo_total_bps = rt_bps - swap_pnl_bps
    return {
        "simbolo": sym,
        "sesion": sesion,
        "lado": int(1 if lado >= 0 else -1),
        "dias_hold": float(dias_hold),
        "multiplicador": float(multiplicador),
        "rt_bps": round(rt_bps, 3),
        "swap_dia_bps": round(swap_dia, 3),
        "swap_pnl_bps": round(swap_pnl_bps, 3),
        "costo_total_bps": round(costo_total_bps, 3),
        "estimado": bool(info.get("estimado", True)),
    }


def simular_limite_ticks(
    sec: np.ndarray,
    bid: np.ndarray,
    ask: np.ndarray,
    *,
    side: int,
    p_lim: float,
    t_start: int,
    t_end: int,
    h_s: int,
    comm_rt_bps: float = 0.6,
    max_stale_s: int = 30,
) -> dict[str, Any]:
    """Simula una orden límite pasiva exigiendo FILL-THROUGH estricto (sin llenados fantasía).

    - BUY LIMIT (`side == 1`): llena sólo en el primer `s` con `ask[s] < p_lim`.
    - SELL LIMIT (`side == -1`): llena sólo en el primer `s` con `bid[s] > p_lim`.
    - Salida a mercado en `t_fill + h_s` (largo vende al `bid`, corto compra al `ask`) menos `comm_rt_bps`.
    """
    if side not in (1, -1):
        raise ValueError("side debe ser 1 o -1")
    i0 = int(np.searchsorted(sec, t_start, side="left"))
    i1 = int(np.searchsorted(sec, t_end, side="right"))
    if i1 <= i0:
        return {"filled": False, "motivo": "sin_ticks_en_ventana"}
    if side == 1:
        hits = np.flatnonzero(ask[i0:i1] < p_lim)
    else:
        hits = np.flatnonzero(bid[i0:i1] > p_lim)
    if hits.size == 0:
        return {"filled": False, "motivo": "sin_fill_through"}
    t_fill = int(sec[i0 + int(hits[0])])
    target = t_fill + int(h_s)
    pos = int(np.searchsorted(sec, target, side="right")) - 1
    if pos < 0 or target - int(sec[pos]) > max_stale_s:
        return {"filled": False, "motivo": "sin_salida_en_horizonte"}
    exit_px = float(bid[pos]) if side == 1 else float(ask[pos])
    gross_bps = ((exit_px / p_lim - 1.0) if side == 1 else (p_lim / exit_px - 1.0)) * 1e4
    return {
        "filled": True,
        "t_fill": t_fill,
        "t_exit": int(sec[pos]),
        "p_lim": float(p_lim),
        "exit_px": exit_px,
        "gross_bps": round(float(gross_bps), 4),
        "net_bps": round(float(gross_bps - comm_rt_bps), 4),
        "net2x_bps": round(float(gross_bps - 2.0 * comm_rt_bps), 4),
    }


def resumir_seleccion_adversa(
    mkt_all_bps: list[float] | np.ndarray,
    lim_filled_bps: list[float] | np.ndarray,
    mkt_unfilled_bps: list[float] | np.ndarray,
) -> dict[str, Any]:
    """Contabilidad obligatoria de selección adversa: MKT_ALL vs LIM_FILLED vs MKT_ON_UNFILLED."""
    def _stat(arr: list[float] | np.ndarray) -> dict[str, Any]:
        x = np.asarray(arr, dtype=np.float64)
        x = x[np.isfinite(x)]
        if x.size == 0:
            return {"n": 0, "mean_bps": None, "t": None, "wr_pct": None}
        mu = float(x.mean())
        sd = float(x.std(ddof=1)) if x.size > 1 else 0.0
        t = mu / (sd / math.sqrt(x.size)) if sd > 0 else 0.0
        return {
            "n": int(x.size),
            "mean_bps": round(mu, 3),
            "t": round(t, 3),
            "wr_pct": round(float((x > 0).mean()) * 100.0, 2),
        }

    s_m = _stat(mkt_all_bps)
    s_l = _stat(lim_filled_bps)
    s_u = _stat(mkt_unfilled_bps)
    fill_rate = round(100.0 * s_l["n"] / s_m["n"], 1) if s_m["n"] > 0 else 0.0
    delta = (
        round(s_l["mean_bps"] - s_m["mean_bps"], 3)
        if (s_l["mean_bps"] is not None and s_m["mean_bps"] is not None)
        else None
    )
    adversa = bool(
        s_u["mean_bps"] is not None
        and s_l["mean_bps"] is not None
        and s_u["mean_bps"] > s_l["mean_bps"]
    )
    return {
        "fill_rate_pct": fill_rate,
        "MKT_ALL": s_m,
        "LIM_FILLED": s_l,
        "MKT_ON_UNFILLED": s_u,
        "delta_lim_vs_mkt_bps": delta,
        "hay_seleccion_adversa": adv_flag if (adv_flag := adversa) else False,
    }
