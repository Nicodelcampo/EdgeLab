"""Costos de ejecución CANÓNICOS: una sola fuente para spread, comisión y slippage (pedido de Nico, 2026-10-22).

Los números viven en `config/costos/costos_canonicos.json` (citado a `docs/research/REFERENCIA_COSTOS_PROPS_BROKERS_20261014.md`);
este módulo sólo los lee y compone. Antes había ~20 tablas locales en scripts que daban para NQ entre 0,9 y 6,18 ticks por viaje.

    from edgelab import costos
    costos.friccion_rt_ticks("NQ")                        # 6,18: spread + comisión máx. + 2 ticks (escenario base)
    costos.friccion_rt_ticks("NQ", "adverso")             # slippage 2 ticks por pata
    costos.friccion_rt_ticks("NQ", incluye_spread=False)  # para simuladores que ya llenan contra bid/ask
    costos.friccion_rt_puntos("NQ")                       # lo mismo en puntos de precio
    costos.desglose("NQ")                                 # componentes, rango min-max y fuentes

Regla dura: un instrumento sin un componente medido NO recibe el de otro (CostoNoMedido).
"""
from __future__ import annotations

import json
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

RUTA = Path(__file__).resolve().parents[1] / "config" / "costos" / "costos_canonicos.json"
ESCENARIOS = ("ideal", "base", "adverso", "severo")


class CostoNoMedido(KeyError):
    """Falta un componente medido para ese instrumento: no se transporta de otro."""


@lru_cache(maxsize=1)
def tabla() -> dict:
    return json.loads(RUTA.read_text(encoding="utf-8"))


def _inst(instrumento: str) -> dict:
    t = tabla()["instrumentos"]; k = str(instrumento).upper()
    if k not in t:
        raise CostoNoMedido(f"{instrumento}: sin costos canónicos (agregarlo a {RUTA.name} con su fuente; no se presta de otro)")
    return t[k]


def comision_rt_usd(instrumento: str, criterio: str = "max") -> float:
    """Comisión ida y vuelta por contrato. criterio: 'max' (techo, el de decisión) o 'min', sobre las firmas que admiten algoritmos."""
    c = _inst(instrumento)["comision_rt_usd"]; ok = set(tabla()["firmas_que_admiten_algoritmos"])
    v = [x for f, x in c.items() if f in ok]
    if not v:
        raise CostoNoMedido(f"{instrumento}: ninguna firma que admita algoritmos publica su comisión")
    return float(max(v) if criterio == "max" else min(v))


def tick_value_usd(instrumento: str) -> float:
    return float(_inst(instrumento)["tick_value_usd"])


def tick_size(instrumento: str) -> float:
    return float(_inst(instrumento)["tick_size"])


_ESTIMADOS: list = []          # pila de motivos declarados (K33): sólo dentro de `estimados_permitidos` cuenta un spread estimado


@contextmanager
def estimados_permitidos(motivo: str):
    """K33 (2026-11-17): un spread ESTIMADO (`spread_estimado: true`, p. ej. buscado en Internet por pedido de Nico) NO es un costo medido:
    fuera de este bloque cuenta como sin medir (CostoNoMedido), así el embudo, el autopilot y la promoción siguen frenando. Se usa sólo en
    una medición cuyo pre-registro declara los spreads estimados; `motivo` cita ese pre-registro."""
    if not motivo: raise ValueError("estimados_permitidos exige el motivo (el pre-registro que declara los spreads estimados)")
    _ESTIMADOS.append(motivo)
    try: yield
    finally: _ESTIMADOS.pop()


_AL: list = []                 # fechas AAAA-MM-DD de `costos_al`


@contextmanager
def costos_al(fecha: str):
    """El spread que regía en `fecha` (AAAA-MM-DD). Para lo ya pre-registrado o publicado: volver a medir un spread no cambia su costo.
    Al cambiar un spread en la tabla, el viejo pasa a `spread_anterior` con su `hasta` (primer día en que ya no rige)."""
    _AL.append(fecha)
    try: yield
    finally: _AL.pop()


def spread_ticks(instrumento: str) -> float:
    d = _inst(instrumento)
    for v in sorted(d.get("spread_anterior", []), key=lambda x: x["hasta"]) if _AL else []:
        if _AL[-1] < v["hasta"]: d = dict(d, spread_ticks=v["ticks"], spread_estimado=v.get("estimado", False)); break
    s = d["spread_ticks"]
    if s is None:
        raise CostoNoMedido(f"{instrumento}: spread sin medir; medirlo antes (no se presta de otro instrumento)")
    if d.get("spread_estimado") and not _ESTIMADOS:
        raise CostoNoMedido(f"{instrumento}: spread ESTIMADO, no medido; sólo vale dentro de costos.estimados_permitidos(<pre-registro>) (K33)")
    return float(s)


def slippage_rt_ticks(escenario: str = "base") -> float:
    if escenario not in ESCENARIOS:
        raise ValueError(f"escenario {escenario!r}: válidos {ESCENARIOS}")
    return 2.0 * tabla()["escenarios_slippage_ticks_por_pata"][escenario]


def friccion_rt_ticks(instrumento: str, escenario: str = "base", incluye_spread: bool = True, criterio: str = "max") -> float:
    """Fricción por viaje redondo en ticks = spread (si corresponde) + comisión + slippage del escenario. 'ideal' es 0 (sólo diagnóstico)."""
    if escenario == "ideal":
        return 0.0
    com = comision_rt_usd(instrumento, criterio) / tick_value_usd(instrumento)
    return (spread_ticks(instrumento) if incluye_spread else 0.0) + com + slippage_rt_ticks(escenario)


def friccion_rt_puntos(instrumento: str, escenario: str = "base", incluye_spread: bool = True, criterio: str = "max") -> float:
    return friccion_rt_ticks(instrumento, escenario, incluye_spread, criterio) * tick_size(instrumento)


def friccion_rt_usd(instrumento: str, escenario: str = "base", incluye_spread: bool = True, criterio: str = "max") -> float:
    return friccion_rt_ticks(instrumento, escenario, incluye_spread, criterio) * tick_value_usd(instrumento)


def desglose(instrumento: str) -> dict:
    """Todo lo que hace falta para citar el costo en un manifiesto."""
    d = dict(instrumento=str(instrumento).upper(), tick_size=tick_size(instrumento), tick_value_usd=tick_value_usd(instrumento),
             comision_rt_ticks=dict(min=comision_rt_usd(instrumento, "min") / tick_value_usd(instrumento),
                                    max=comision_rt_usd(instrumento, "max") / tick_value_usd(instrumento)),
             fuentes=tabla()["fuentes"], schema=tabla()["schema"])
    try:
        d["spread_ticks"] = spread_ticks(instrumento)
        d["friccion_rt_ticks"] = {e: friccion_rt_ticks(instrumento, e) for e in ESCENARIOS}
        d["friccion_rt_ticks_min_comision"] = friccion_rt_ticks(instrumento, "base", criterio="min")
    except CostoNoMedido as e:
        d["spread_ticks"] = None; d["friccion_rt_ticks"] = None; d["falta"] = str(e)
    return d


def swap_overnight_r(
    precio_entrada: float,
    atr_entrada: float,
    dias_calendario: float,
    tasa_rf: float = 0.0415,
    recargo_broker: float = 0.0250,
) -> float:
    """Costo de financiamiento overnight en unidades de R para un largo financiado en CFD.

    Usa el apalancamiento nocional por unidad de riesgo (precio_entrada / atr_entrada)
    prorrateado por días calendario / 365. Retorna valor positivo (>= 0) a restar de R.
    """
    if atr_entrada <= 0 or precio_entrada <= 0 or dias_calendario <= 0:
        return 0.0
    tasa_total = max(float(tasa_rf) + float(recargo_broker), 0.0)
    return float((precio_entrada / atr_entrada) * tasa_total * (dias_calendario / 365.0))


def carry_anual_venue(
    venue: str,
    apalancamiento_medio: float,
    tasa_rf: float = 0.0415,
    recargo_cfd: float = 0.0250,
    recargo_margen_ibkr: float = 0.0150,
    fraccion_capital_ibkr: float = 0.75,
    exceso_sobre_1x_ibkr: float = 0.0,
) -> float:
    """Efecto anual neto de carry/swap (fracción sobre capital total) según estructura de cuenta."""
    v = str(venue).lower().strip()
    if v in ("ibkr_futuros", "futuros", "futuros_tbills"):
        return float(fraccion_capital_ibkr * 0.85 * tasa_rf)
    if v in ("ibkr_etfs", "etfs", "etfs_1x_cash"):
        lev_ibkr = apalancamiento_medio / max(fraccion_capital_ibkr, 1e-6)
        ocioso = max(1.0 - lev_ibkr, 0.0)
        return float(fraccion_capital_ibkr * (ocioso * tasa_rf - max(exceso_sobre_1x_ibkr, 0.0) * (tasa_rf + recargo_margen_ibkr)))
    if v in ("cfd", "cfd_personal", "ftmo_swing"):
        return float(-apalancamiento_medio * (tasa_rf + recargo_cfd))
    if v in ("cripto_neutral", "lighter", "binance_usdt"):
        return 0.0
    raise ValueError(f"venue desconocido para carry_anual_venue: {venue!r}")



def taker_kxbtc15m_centavos(precio: float) -> int:
    """Estimación de comisión por una orden inmediata de un contrato, en centavos."""
    from decimal import Decimal, ROUND_CEILING

    if not 0 < precio < 100:
        raise ValueError("precio fuera del intervalo abierto (0, 100)")
    cfg = tabla()["kalshi_kxbtc15m"]
    p = Decimal(str(precio)) / 100
    fee = Decimal(str(cfg["taker"])) * cfg["multiplicador"] * 100 * p * (1 - p)
    return int(fee.to_integral_value(rounding=ROUND_CEILING))


def costo_all_bp(hl_ratio, bn_ratio, hl_libro, bn_libro, x0, y0):
    """Escenario taker por nocional inicial común, ratios por bolsa."""
    cfg = tabla()["all_escenario_bp"]
    return x0 * (cfg["hl"] + hl_libro / 2) * (1 + hl_ratio) + y0 * (cfg["bn"] + bn_libro / 2) * (1 + bn_ratio)


def extremo_all_bp(x, y, hl, bn, maker=False):
    """Costo de un extremo. HL es medio spread capturado o barrido unilateral pagado."""
    cfg = tabla()["all_escenario_bp"]
    local = cfg["hl_maker"] - hl if maker else cfg["hl"] + hl
    return x * local + y * (cfg["bn"] + bn)


def friccion_funding59(venue, ratio, libro=None):
    """Costo RT por nominal inicial, en bp. Barrido del libro expresado ida y vuelta."""
    if venue == "bb":
        cfg = tabla()["bybit_59"]
        return (cfg["taker"] + cfg["barrido"]) * (1 + ratio)
    if venue not in ("bn", "hl") or libro is None:
        raise CostoNoMedido(venue)
    return (tabla()["all_escenario_bp"][venue] + libro / 2) * (1 + ratio)
