"""Ejecutor Re-Peg Dinamico (dry-run) para carteras neteadas cripto.

Maquina de estados determinista sin red ni envio real de ordenes:
- Calcula deltas neteados desde `pesos_actuales` -> `pesos_objetivo` (`capital_usd`).
- Genera ordenes Post-Only (`GTX` en Binance, `postOnly` en Hyperliquid, `Standard` en Lighter)
  pegadas al mejor nivel pasivo (+/- offset).
- En cada tick/paso `15m`, re-pega si `drift_bps <= cap_chase_bps` o corta inmediatamente a
  `TAKER_FALLBACK` si `drift_bps > cap_chase_bps` o si vence `max_minutos` (`60m`).
"""
from __future__ import annotations

from dataclasses import dataclass, field


VENUE_FLAGS: dict[str, dict[str, str]] = {
    "binance": {"time_in_force": "GTX", "mode_note": "BNB_discount_API"},
    "hyperliquid": {"time_in_force": "Alo", "mode_note": "zero_gas_postonly"},
    "lighter": {"time_in_force": "PostOnly", "mode_note": "standard_0fee_300ms"},
}


@dataclass
class OrdenRepeg:
    simbolo: str
    lado: int                  # +1 BUY, -1 SELL
    notional_usd: float
    precio_ref_0: float
    precio_activo: float
    estado: str = "POST_ONLY"  # POST_ONLY | TAKER_FALLBACK | LLENA_MAKER | LLENA_TAKER
    repeg_count: int = 0
    elapsed_min: int = 0
    motivo: str = "inicio"


@dataclass
class PlanificadorRepeg:
    """Maquina de estados dry-run para ejecutar rebalanceos con Re-Peg acotado."""

    venue: str = "binance"
    cap_chase_bps: float = 25.0
    max_minutos: int = 60
    paso_min: int = 15
    offset_pasivo_bps: float = 5.0
    min_trade_usd: float = 25.0
    ordenes: dict[str, OrdenRepeg] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.venue not in VENUE_FLAGS:
            raise ValueError(f"Venue no soportado {self.venue!r}; usar {sorted(VENUE_FLAGS)}")

    def planificar_rebalanceo(
        self,
        pesos_actuales: dict[str, float],
        pesos_objetivo: dict[str, float],
        precios_mid: dict[str, float],
        capital_usd: float,
    ) -> dict[str, OrdenRepeg]:
        """Construye las ordenes iniciales neteadas desde pesos actuales hacia objetivo."""
        syms = sorted(set(pesos_actuales) | set(pesos_objetivo))
        plan: dict[str, OrdenRepeg] = {}
        for s in syms:
            dw = float(pesos_objetivo.get(s, 0.0)) - float(pesos_actuales.get(s, 0.0))
            usd = abs(dw) * float(capital_usd)
            px = float(precios_mid.get(s, 0.0))
            if usd < self.min_trade_usd or px <= 0.0:
                continue
            lado = 1 if dw > 0.0 else -1
            px_lim = px * (1.0 - lado * self.offset_pasivo_bps / 10_000.0)
            plan[s] = OrdenRepeg(
                simbolo=s,
                lado=lado,
                notional_usd=round(usd, 2),
                precio_ref_0=px,
                precio_activo=round(px_lim, 8),
                estado="POST_ONLY",
                repeg_count=0,
                elapsed_min=0,
                motivo=f"init_{VENUE_FLAGS[self.venue]['time_in_force']}",
            )
        self.ordenes = plan
        return plan

    def paso_15m(
        self,
        precios_mid: dict[str, float],
        llenadas_maker: set[str] | None = None,
    ) -> list[dict]:
        """Actualiza ordenes en el paso siguiente de 15m (dry-run)."""
        llenadas = llenadas_maker or set()
        acciones: list[dict] = []
        for s, ord_obj in self.ordenes.items():
            if ord_obj.estado in ("LLENA_MAKER", "LLENA_TAKER"):
                continue
            if s in llenadas:
                ord_obj.estado = "LLENA_MAKER"
                ord_obj.motivo = "fill_postonly"
                acciones.append({"simbolo": s, "accion": "DONE_MAKER", "precio": ord_obj.precio_activo})
                continue

            ord_obj.elapsed_min += self.paso_min
            px = float(precios_mid.get(s, ord_obj.precio_activo))
            drift_bps = ord_obj.lado * (px - ord_obj.precio_ref_0) / ord_obj.precio_ref_0 * 10_000.0

            if ord_obj.elapsed_min >= self.max_minutos:
                ord_obj.estado = "TAKER_FALLBACK"
                ord_obj.precio_activo = px
                ord_obj.motivo = f"timeout_{self.max_minutos}m"
                acciones.append({"simbolo": s, "accion": "CROSS_TAKER", "precio": px, "motivo": ord_obj.motivo})
            elif drift_bps > self.cap_chase_bps:
                ord_obj.estado = "TAKER_FALLBACK"
                ord_obj.precio_activo = px
                ord_obj.motivo = f"cap_chase_{round(drift_bps, 1)}bps"
                acciones.append({"simbolo": s, "accion": "CROSS_TAKER", "precio": px, "motivo": ord_obj.motivo})
            else:
                new_lim = px * (1.0 - ord_obj.lado * self.offset_pasivo_bps / 10_000.0)
                ord_obj.precio_activo = round(new_lim, 8)
                ord_obj.repeg_count += 1
                ord_obj.motivo = f"repeg_{ord_obj.repeg_count}"
                acciones.append(
                    {
                        "simbolo": s,
                        "accion": f"REPLACE_{VENUE_FLAGS[self.venue]['time_in_force']}",
                        "precio": ord_obj.precio_activo,
                    }
                )
        return acciones
