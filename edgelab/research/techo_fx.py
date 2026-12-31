"""Techo de costo previo para Forex Props y Opciones Binarias (`python -m edgelab techo-fx`).

Informativo / guía antes de diseñar una regla: calcula spread+comisión por sesión,
swap asimétrico estimado y tasa de acierto de equilibrio (`pBE`) en binarias.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from edgelab.sdk.forex_props import costo_fx_prop


def calcular_techo_fx(
    simbolo: str,
    *,
    sesion: str = "solape_ldn_ny",
    dias_hold: float = 0.0,
    lado: int = 1,
    payouts: tuple[float, ...] = (75.0, 80.0, 85.0, 90.0),
    tie: str = "refund",
    empate_pct: float = 0.0,
    root: Path | None = None,
) -> dict[str, Any]:
    """Devuelve costos FX prop (1x/2x) + piso bruto recomendado + tabla pBE binaria."""
    c1 = costo_fx_prop(simbolo, sesion=sesion, dias_hold=dias_hold, lado=lado, multiplicador=1.0, root=root)
    c2 = costo_fx_prop(simbolo, sesion=sesion, dias_hold=dias_hold, lado=lado, multiplicador=2.0, root=root)
    bruto_min_2x = round(max(0.0, c2["costo_total_bps"]), 3)
    t = max(0.0, min(0.5, empate_pct / 100.0))
    tabla_bin = []
    for pay in payouts:
        p = float(pay) / 100.0
        if tie == "refund":
            # w*p - (1-t-w) = 0 -> w = (1-t)/(1+p)
            pbe = (1.0 - t) / (1.0 + p)
            w_ev5 = (1.0 - t + 0.05) / (1.0 + p)
        else:
            # empate pierde 100%
            pbe = 1.0 / (1.0 + p)
            w_ev5 = 1.05 / (1.0 + p)
        tabla_bin.append(
            {
                "payout_pct": float(pay),
                "tie_mode": tie,
                "pBE_wr_pct": round(pbe * 100.0, 2),
                "wr_para_ev_mas5_pct": round(w_ev5 * 100.0, 2),
            }
        )
    return {
        "simbolo": c1["simbolo"],
        "sesion": sesion,
        "dias_hold": dias_hold,
        "lado": c1["lado"],
        "estimado_k33": c1["estimado"],
        "costo_1x": c1,
        "costo_2x": c2,
        "bruto_minimo_recomendado_2x_bps": bruto_min_2x,
        "binarias": tabla_bin,
    }


def formatear_techo_fx(info: dict[str, Any]) -> str:
    c1, c2 = info["costo_1x"], info["costo_2x"]
    lines = [
        f"TECHO DE COSTO — {info['simbolo']} | sesión={info['sesion']} | hold={info['dias_hold']}d | lado={'LONG' if info['lado'] > 0 else 'SHORT'} (estimado K33={info['estimado_k33']})",
        f"  Spot/Prop 1x: RT {c1['rt_bps']:.2f} pb | swap total {c1['swap_pnl_bps']:+.2f} pb | costo efectivo {c1['costo_total_bps']:.2f} pb",
        f"  Spot/Prop 2x: RT {c2['rt_bps']:.2f} pb | swap total {c2['swap_pnl_bps']:+.2f} pb | costo efectivo {c2['costo_total_bps']:.2f} pb",
        f"  Guía bruto mínimo (>= 2x costo): {info['bruto_minimo_recomendado_2x_bps']:.2f} pb",
        "",
        "  Binarias (guía de WR mínimo):",
    ]
    for b in info["binarias"]:
        lines.append(f"    Payout {b['payout_pct']:4.0f}% ({b['tie_mode']}): equilibrio WR {b['pBE_wr_pct']:.2f}% | para EV +5%: {b['wr_para_ev_mas5_pct']:.2f}%")
    return "\n".join(lines)
