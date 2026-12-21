"""Motor de fills pasivos tick a tick (2026-11-10, `PLAN_OPERABLE_Y_CUERDAS.md` §4.1): una orden límite en el libro, con máquina de
estados causal, y la operación que sigue al fill. Lo pedía la regla del 2026-10-21 («fills pasivos sólo por replay tick a tick con
máquina de estados causal»); el informe k32 midió +0,64 ticks/op de optimismo del modelo «tocó el precio» en ES, pero el motor
nunca entró al repo.

Estados: ESPERA (la orden todavía no está: el precio no se alejó lo suficiente) → EN_LIBRO (orden límite en `limite`) → LLENA →
CERRADA (objetivo, stop o tiempo) | VENCIDA (la orden nunca se llenó dentro de su vida).
Modelos de fill (se informan los dos; las decisiones usan el conservador):
  "toca"       se llena cuando un trade imprime en el límite (optimista: supone primera posición en la cola)
  "atraviesa"  se llena sólo cuando un trade imprime AL MENOS un tick más allá del límite (conservador: la cola se consumió)
Después del fill: stop y objetivo a distancias fijas; si un mismo tick cruza los dos, gana el stop (adverso); al vencer `t_max_s` se
sale al último precio. R bruto en unidades del stop; el neto resta los costos aparte (`edgelab/costos.py`).
"""
from __future__ import annotations

import numpy as np

NS = 1_000_000_000
MODELOS = ("toca", "atraviesa")


def _primer_cruce(px, j_activa, j_vence, limite, lado, tick, modelo):
    if modelo not in MODELOS:
        raise ValueError(f"modelo {modelo}: usar {MODELOS}")
    umbral = limite - lado * (tick if modelo == "atraviesa" else 0.0)
    hit = np.flatnonzero(lado * (px[j_activa:j_vence] - umbral) <= 1e-12)
    return j_activa + int(hit[0]) if hit.size else None


def auditar_orden(ts_ns, precio_ticks, *, disponible_ns, vence_ns, limite_ticks, lado, latencia_ns=0):
    """Sólo ejecución. Ticks enteros ordenados. Excluye empates con alta o vencimiento.

    El primer trade posterior a la activación es una referencia, no una cotización ejecutable.
    No supone la cola ni asigna un costo cero a una orden sin fill. Exige cobertura por ambos extremos.
    """
    t, p = np.asarray(ts_ns), np.asarray(precio_ticks)
    if t.ndim != 1 or t.shape != p.shape or t.dtype.kind != "i" or p.dtype.kind != "i":
        raise ValueError("se requieren vectores de enteros con signo")
    if lado not in (-1, 1) or not all(isinstance(v, (int, np.integer)) for v in
            (disponible_ns, vence_ns, latencia_ns, limite_ticks)):
        raise ValueError("lado, precio o reloj inválido")
    alta = int(disponible_ns) + int(latencia_ns)
    if latencia_ns < 0 or alta >= vence_ns or np.any(t[1:] < t[:-1]):
        raise ValueError("ventana o cronología inválida")
    if not t.size or t[0] > alta or t[-1] < vence_ns:
        return {"estado": "SIN_COBERTURA"}
    a = int(np.searchsorted(t, alta, side="right"))
    b = int(np.searchsorted(t, vence_ns, side="left"))
    if a == b:
        return {"estado": "SIN_IMPRESIONES"}
    touch, fill = (_primer_cruce(p, a, b, limite_ticks, lado, 1, m) for m in MODELOS)
    return dict(estado="PENETRA" if fill is not None else "SOLO_TOQUE" if touch is not None else "VENCE",
                j_toca=touch, j_penetra=fill, referencia_ticks=int(p[a]),
                espera_ns=None if fill is None else int(t[fill]) - alta,
                diferencia_ticks=None if fill is None else lado * (int(limite_ticks) - int(p[a])))


def operar(ts, px, j_activa: int, j_vence: int, limite: float, lado: int, stop: float, objetivo: float, t_max_s: float,
           tick: float, modelo: str = "atraviesa") -> dict:
    """`lado` = +1 compra límite (el precio baja al límite y se espera rebote hacia arriba), −1 venta límite.
    La orden está en el libro desde `j_activa` (incluido) hasta `j_vence` (excluido). Índices absolutos en `ts`/`px`."""
    jf = _primer_cruce(px, j_activa, j_vence, limite, lado, tick, modelo)
    if jf is None: return dict(llena=False, r_bruto=0.0, salida="vencida", t_fill_s=np.nan, t_dur_s=np.nan)
    entrada = limite
    j_fin = int(np.searchsorted(ts, ts[jf] + int(t_max_s * NS), side="right"))
    post = px[jf + 1:j_fin]                                                  # el tick del fill no cuenta para stop/objetivo
    m = lado * (post - entrada)
    s = np.flatnonzero(m <= -stop); g = np.flatnonzero(m >= objetivo)
    if s.size and (not g.size or s[0] <= g[0]): r, sal, k = -1.0, "stop", s[0]
    elif g.size: r, sal, k = objetivo / stop, "objetivo", g[0]
    else:
        k = len(post) - 1
        r, sal = (float(m[-1]) / stop, "tiempo") if len(post) else (0.0, "tiempo")
    jx = jf + 1 + k if len(post) else jf
    return dict(llena=True, r_bruto=float(r), salida=sal, t_fill_s=float((ts[jf] - ts[j_activa]) / NS), t_dur_s=float((ts[jx] - ts[jf]) / NS))


def operar_mercado(ts, px, j: int, lado: int, stop: float, objetivo: float, t_max_s: float) -> dict:
    """Entrada a MERCADO en el tick `j` (el que dispara la señal: el precio de ese trade, sin mejora) en la dirección `lado`
    (+1 compra, −1 venta). Stop y objetivo a distancias fijas desde la entrada; empate = stop; salida por tiempo al último precio.
    El slippage del escenario de costos va aparte (en `edgelab/costos.py`, dentro de la fricción)."""
    entrada = float(px[j]); j_fin = int(np.searchsorted(ts, ts[j] + int(t_max_s * NS), side="right"))
    post = px[j + 1:j_fin]; m = lado * (post - entrada)
    s = np.flatnonzero(m <= -stop); g = np.flatnonzero(m >= objetivo)
    if s.size and (not g.size or s[0] <= g[0]): return dict(r_bruto=-1.0, salida="stop")
    if g.size: return dict(r_bruto=objetivo / stop, salida="objetivo")
    return dict(r_bruto=float(m[-1]) / stop if len(post) else 0.0, salida="tiempo")
