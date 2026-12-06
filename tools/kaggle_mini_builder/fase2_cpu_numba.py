"""Fase 2 (CPU Numba con fallback Python): simulación secuencial estricta para sobrevivientes de Fase 1.

Diseñado para reglas con dependencia de trayectoria (orden intrabarra SL/TP, trailing stop,
1 posición simultánea) sobre CPU multi-core (4 vCPUs en Kaggle).
Reporta `pnl_total` (`pnl_R`), `n_trades`, `t_trade` y `max_dd` (`max_dd_R`) en unidades de riesgo inicial `R`.
"""
from __future__ import annotations

import math

import numpy as np

try:
    from numba import njit, prange  # type: ignore
    NUMBA_DISPONIBLE = True
except Exception:  # pragma: no cover
    NUMBA_DISPONIBLE = False

    def njit(*_args, **_kwargs):
        def _wrap(fn):
            return fn
        return _wrap

    prange = range


@njit(parallel=True)
def _kernel_estado_sl_tp(
    open_: np.ndarray,
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    atr: np.ndarray,
    senales_TM: np.ndarray,
    sl_atr: float,
    tp_atr: float,
    max_barras: int,
    friccion: float,
    trail_atr: float = 0.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Evalúa `M` columnas en paralelo: entrada al `open[t+1]`, SL conservador primero si ambos tocan."""
    T, M = senales_TM.shape
    pnl_total = np.zeros(M, dtype=np.float64)
    n_trades = np.zeros(M, dtype=np.int64)
    t_trade = np.zeros(M, dtype=np.float64)
    max_dd = np.zeros(M, dtype=np.float64)

    for m in prange(M):
        t = 0
        acc = 0.0
        acc_sq = 0.0
        peak = 0.0
        mdd = 0.0
        cnt = 0
        while t < T - 2:
            sig = senales_TM[t, m]
            if sig == 0:
                t += 1
                continue
            lado = 1.0 if sig > 0 else -1.0
            entrada = open_[t + 1]
            a = atr[t]
            if (sl_atr > 0.0 or tp_atr > 0.0 or trail_atr > 0.0) and (a != a or a <= 0.0):
                t += 1
                continue
            riesgo_pts = sl_atr * a if sl_atr > 0.0 else (trail_atr * a if trail_atr > 0.0 else a)
            if riesgo_pts != riesgo_pts or riesgo_pts <= 1e-9:
                t += 1
                continue
            sl = entrada - lado * sl_atr * a if sl_atr > 0.0 else -1e18 * lado
            tp = entrada + lado * tp_atr * a if tp_atr > 0.0 else 1e18 * lado
            salida = close[min(t + max_barras, T - 1)]
            fin = min(t + max_barras, T - 1)
            k = t + 1
            while k <= fin:
                if lado > 0.0:
                    if sl_atr > 0.0 and low[k] <= sl:
                        salida = sl
                        break
                    if tp_atr > 0.0 and high[k] >= tp:
                        salida = tp
                        break
                    if trail_atr > 0.0:
                        cand = high[k] - trail_atr * a
                        if cand > sl:
                            sl = cand
                else:
                    if sl_atr > 0.0 and high[k] >= sl:
                        salida = sl
                        break
                    if tp_atr > 0.0 and low[k] <= tp:
                        salida = tp
                        break
                    if trail_atr > 0.0:
                        cand = low[k] + trail_atr * a
                        if cand < sl:
                            sl = cand
                if k == fin:
                    salida = close[k]
                k += 1
            r_tr = (lado * (salida - entrada) - friccion) / riesgo_pts
            acc += r_tr
            acc_sq += r_tr * r_tr
            cnt += 1
            if acc > peak:
                peak = acc
            dd = peak - acc
            if dd > mdd:
                mdd = dd
            t = k + 1
        pnl_total[m] = acc
        n_trades[m] = cnt
        max_dd[m] = mdd
        if cnt > 2:
            mu = acc / cnt
            var = (acc_sq - cnt * mu * mu) / (cnt - 1)
            if var > 1e-12:
                t_trade[m] = mu / math.sqrt(var / cnt)
    return pnl_total, n_trades, t_trade, max_dd


def simular_estado_cpu(
    open_: np.ndarray,
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    atr: np.ndarray,
    senales_TM: np.ndarray,
    sl_atr: float = 1.5,
    tp_atr: float = 3.0,
    max_barras: int = 24,
    friccion: float = 0.0,
    trail_atr: float = 0.0,
) -> dict[str, np.ndarray | str]:
    """Ejecuta simulación secuencial estricta SL/TP conservador para `M` candidatas."""
    pnl_total, n_trades, t_trade, max_dd = _kernel_estado_sl_tp(
        np.ascontiguousarray(open_, dtype=np.float64),
        np.ascontiguousarray(high, dtype=np.float64),
        np.ascontiguousarray(low, dtype=np.float64),
        np.ascontiguousarray(close, dtype=np.float64),
        np.ascontiguousarray(atr, dtype=np.float64),
        np.ascontiguousarray(senales_TM, dtype=np.int8),
        float(sl_atr),
        float(tp_atr),
        int(max_barras),
        float(friccion),
        float(trail_atr),
    )
    return {
        "backend": "numba" if NUMBA_DISPONIBLE else "python",
        "unidad": "R",
        "pnl_total": pnl_total,
        "pnl_R": pnl_total,
        "n_trades": n_trades,
        "t_trade": t_trade,
        "max_dd": max_dd,
        "max_dd_R": max_dd,
    }


@njit(parallel=True)
def _kernel_por_entrada(open_, high, low, close, atr, lado, sl_atr, tp_atr, max_barras, trail_atr):
    """Resultado en puntos (sin fricción) y barra de salida de UNA operación por cada barra de señal t (entrada `open[t+1]`), con la
    misma lógica intrabarra que `_kernel_estado_sl_tp` (SL primero si ambos tocan; trailing desde el extremo de la barra). NaN si el ATR
    no es válido o no hay barra de entrada."""
    T = open_.shape[0]
    pts = np.full(T, np.nan)
    sal = np.full(T, -1, dtype=np.int64)
    for t in prange(T - 2):
        a = atr[t]
        if a != a or a <= 0.0:
            continue
        entrada = open_[t + 1]
        sl = entrada - lado * sl_atr * a if sl_atr > 0.0 else -1e18 * lado
        tp = entrada + lado * tp_atr * a if tp_atr > 0.0 else 1e18 * lado
        fin = min(t + max_barras, T - 1)
        salida = close[fin]
        k = t + 1
        while k <= fin:
            if lado > 0.0:
                if sl_atr > 0.0 and low[k] <= sl:
                    salida = sl
                    break
                if tp_atr > 0.0 and high[k] >= tp:
                    salida = tp
                    break
                if trail_atr > 0.0:
                    cand = high[k] - trail_atr * a
                    if cand > sl:
                        sl = cand
            else:
                if sl_atr > 0.0 and high[k] >= sl:
                    salida = sl
                    break
                if tp_atr > 0.0 and low[k] <= tp:
                    salida = tp
                    break
                if trail_atr > 0.0:
                    cand = low[k] + trail_atr * a
                    if cand < sl:
                        sl = cand
            if k == fin:
                salida = close[k]
            k += 1
        pts[t] = lado * (salida - entrada)
        sal[t] = min(k, fin)
    return pts, sal


def resultado_por_entrada(open_, high, low, close, atr, lado: int, sl_atr: float, tp_atr: float, max_barras: int,
                          trail_atr: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """(puntos a favor de `lado` sin fricción, índice de la barra de salida) de una operación por barra de señal. Mismo motor que
    `simular_estado_cpu` (calibrado K28) pero sin estado: para que la Fase 1 matricial evalúe salidas que dependen de la dirección."""
    f = lambda x: np.ascontiguousarray(x, dtype=np.float64)  # noqa: E731
    return _kernel_por_entrada(f(open_), f(high), f(low), f(close), f(atr), float(lado), float(sl_atr), float(tp_atr),
                               int(max_barras), float(trail_atr))


@njit(parallel=True)
def _kernel_estado_stop(
    open_: np.ndarray,
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    atr: np.ndarray,
    senales_TM: np.ndarray,
    niveles_TM: np.ndarray,
    sl_atr: float,
    tp_atr: float,
    max_barras: int,
    friccion: float,
    trail_atr: float = 0.0,
    expiracion_barras: int = 1,
    cierre_eod_mask: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Simulador secuencial estricto para órdenes STOP intrabarra (K28/K40: relleno al max/min con apertura y SL conservador)."""
    T, M = senales_TM.shape
    pnl_total = np.zeros(M, dtype=np.float64)
    n_trades = np.zeros(M, dtype=np.int64)
    t_trade = np.zeros(M, dtype=np.float64)
    max_dd = np.zeros(M, dtype=np.float64)
    n_activadas = np.zeros(M, dtype=np.int64)

    for m in prange(M):
        t = 0
        acc = 0.0
        acc_sq = 0.0
        peak = 0.0
        mdd = 0.0
        cnt = 0
        act = 0
        while t < T - 1:
            sig = senales_TM[t, m]
            if sig == 0:
                t += 1
                continue
            nivel = niveles_TM[t, m]
            a = atr[t]
            if nivel != nivel or a != a or a <= 0.0:
                t += 1
                continue
            riesgo_pts = sl_atr * a if sl_atr > 0.0 else (trail_atr * a if trail_atr > 0.0 else a)
            if riesgo_pts != riesgo_pts or riesgo_pts <= 1e-9:
                t += 1
                continue

            lado = 1.0 if sig > 0 else -1.0
            e_lim = min(t + max(expiracion_barras, 1), T - 1)
            e = t + 1
            entrada = np.nan
            bar_ent = -1
            while e <= e_lim:
                if lado > 0.0:
                    if high[e] >= nivel:
                        entrada = open_[e] if open_[e] > nivel else nivel
                        bar_ent = e
                        break
                else:
                    if low[e] <= nivel:
                        entrada = open_[e] if open_[e] < nivel else nivel
                        bar_ent = e
                        break
                e += 1

            if bar_ent < 0:
                t += 1
                continue

            act += 1
            sl = entrada - lado * sl_atr * a if sl_atr > 0.0 else -1e18 * lado
            tp = entrada + lado * tp_atr * a if tp_atr > 0.0 else 1e18 * lado
            fin = min(bar_ent + max(max_barras, 1) - 1, T - 1)
            salida = close[fin]
            k = bar_ent
            while k <= fin:
                if lado > 0.0:
                    if sl_atr > 0.0 and low[k] <= sl:
                        salida = sl
                        break
                    if tp_atr > 0.0 and high[k] >= tp and k > bar_ent:
                        salida = tp
                        break
                    if cierre_eod_mask is not None and cierre_eod_mask[k] != 0:
                        salida = close[k]
                        break
                    if tp_atr > 0.0 and high[k] >= tp and k == bar_ent:
                        salida = tp
                        break
                    if trail_atr > 0.0:
                        cand = high[k] - trail_atr * a
                        if cand > sl:
                            sl = cand
                else:
                    if sl_atr > 0.0 and high[k] >= sl:
                        salida = sl
                        break
                    if tp_atr > 0.0 and low[k] <= tp and k > bar_ent:
                        salida = tp
                        break
                    if cierre_eod_mask is not None and cierre_eod_mask[k] != 0:
                        salida = close[k]
                        break
                    if tp_atr > 0.0 and low[k] <= tp and k == bar_ent:
                        salida = tp
                        break
                    if trail_atr > 0.0:
                        cand = low[k] + trail_atr * a
                        if cand < sl:
                            sl = cand
                if k == fin:
                    salida = close[k]
                k += 1
            bar_sal = min(k, fin)
            r_tr = (lado * (salida - entrada) - friccion) / riesgo_pts
            acc += r_tr
            acc_sq += r_tr * r_tr
            cnt += 1
            if acc > peak:
                peak = acc
            dd = peak - acc
            if dd > mdd:
                mdd = dd
            t = bar_sal + 1
        pnl_total[m] = acc
        n_trades[m] = cnt
        max_dd[m] = mdd
        n_activadas[m] = act
        if cnt > 2:
            mu = acc / cnt
            var = (acc_sq - cnt * mu * mu) / (cnt - 1)
            if var > 1e-12:
                t_trade[m] = mu / math.sqrt(var / cnt)
    return pnl_total, n_trades, t_trade, max_dd, n_activadas


def simular_estado_stop_cpu(
    open_: np.ndarray,
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    atr: np.ndarray,
    senales_TM: np.ndarray,
    niveles_TM: np.ndarray,
    sl_atr: float = 1.5,
    tp_atr: float = 3.0,
    max_barras: int = 24,
    friccion: float = 0.0,
    trail_atr: float = 0.0,
    expiracion_barras: int = 1,
    cierre_eod_mask: np.ndarray | None = None,
) -> dict[str, np.ndarray | str]:
    """Ejecuta simulación secuencial estricta por orden STOP (K28/K40) para `M` candidatas."""
    T = len(open_)
    eod = np.zeros(T, dtype=np.int8) if cierre_eod_mask is None else np.ascontiguousarray(cierre_eod_mask, dtype=np.int8)
    pnl_total, n_trades, t_trade, max_dd, n_activadas = _kernel_estado_stop(
        np.ascontiguousarray(open_, dtype=np.float64),
        np.ascontiguousarray(high, dtype=np.float64),
        np.ascontiguousarray(low, dtype=np.float64),
        np.ascontiguousarray(close, dtype=np.float64),
        np.ascontiguousarray(atr, dtype=np.float64),
        np.ascontiguousarray(senales_TM, dtype=np.int8),
        np.ascontiguousarray(niveles_TM, dtype=np.float64),
        float(sl_atr),
        float(tp_atr),
        int(max_barras),
        float(friccion),
        float(trail_atr),
        int(expiracion_barras),
        eod,
    )
    return {
        "backend": "numba" if NUMBA_DISPONIBLE else "python",
        "unidad": "R",
        "pnl_total": pnl_total,
        "pnl_R": pnl_total,
        "n_trades": n_trades,
        "n_activadas": n_activadas,
        "t_trade": t_trade,
        "max_dd": max_dd,
        "max_dd_R": max_dd,
    }


@njit(parallel=True)
def _kernel_por_entrada_stop(
    open_: np.ndarray,
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    atr: np.ndarray,
    nivel_T: np.ndarray,
    lado: float,
    sl_atr: float,
    tp_atr: float,
    max_barras: int,
    trail_atr: float,
    expiracion_barras: int,
    cierre_eod_mask: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Resultado en puntos (sin fricción), barra de salida y bandera de activación por barra de señal STOP `t`."""
    T = open_.shape[0]
    pts = np.full(T, np.nan)
    sal = np.full(T, -1, dtype=np.int64)
    activada = np.zeros(T, dtype=np.int8)
    for t in prange(T - 1):
        a = atr[t]
        nivel = nivel_T[t]
        if a != a or a <= 0.0 or nivel != nivel:
            continue
        e_lim = min(t + max(expiracion_barras, 1), T - 1)
        e = t + 1
        entrada = np.nan
        bar_ent = -1
        while e <= e_lim:
            if lado > 0.0:
                if high[e] >= nivel:
                    entrada = open_[e] if open_[e] > nivel else nivel
                    bar_ent = e
                    break
            else:
                if low[e] <= nivel:
                    entrada = open_[e] if open_[e] < nivel else nivel
                    bar_ent = e
                    break
            e += 1
        if bar_ent < 0:
            continue
        activada[t] = 1
        sl = entrada - lado * sl_atr * a if sl_atr > 0.0 else -1e18 * lado
        tp = entrada + lado * tp_atr * a if tp_atr > 0.0 else 1e18 * lado
        fin = min(bar_ent + max(max_barras, 1) - 1, T - 1)
        salida = close[fin]
        k = bar_ent
        while k <= fin:
            if lado > 0.0:
                if sl_atr > 0.0 and low[k] <= sl:
                    salida = sl
                    break
                if tp_atr > 0.0 and high[k] >= tp and k > bar_ent:
                    salida = tp
                    break
                if cierre_eod_mask[k] != 0:
                    salida = close[k]
                    break
                if tp_atr > 0.0 and high[k] >= tp and k == bar_ent:
                    salida = tp
                    break
                if trail_atr > 0.0:
                    cand = high[k] - trail_atr * a
                    if cand > sl:
                        sl = cand
            else:
                if sl_atr > 0.0 and high[k] >= sl:
                    salida = sl
                    break
                if tp_atr > 0.0 and low[k] <= tp and k > bar_ent:
                    salida = tp
                    break
                if cierre_eod_mask[k] != 0:
                    salida = close[k]
                    break
                if tp_atr > 0.0 and low[k] <= tp and k == bar_ent:
                    salida = tp
                    break
                if trail_atr > 0.0:
                    cand = low[k] + trail_atr * a
                    if cand < sl:
                        sl = cand
            if k == fin:
                salida = close[k]
            k += 1
        pts[t] = lado * (salida - entrada)
        sal[t] = min(k, fin)
    return pts, sal, activada


def resultado_por_entrada_stop(
    open_: np.ndarray,
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    atr: np.ndarray,
    nivel_T: np.ndarray,
    lado: int,
    sl_atr: float,
    tp_atr: float,
    max_barras: int,
    trail_atr: float = 0.0,
    expiracion_barras: int = 1,
    cierre_eod_mask: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(puntos a favor sin fricción, barra de salida, activada int8) con lógica idéntica a `simular_estado_stop_cpu`."""
    f = lambda x: np.ascontiguousarray(x, dtype=np.float64)  # noqa: E731
    T = len(open_)
    eod = np.zeros(T, dtype=np.int8) if cierre_eod_mask is None else np.ascontiguousarray(cierre_eod_mask, dtype=np.int8)
    return _kernel_por_entrada_stop(
        f(open_), f(high), f(low), f(close), f(atr), f(nivel_T), float(lado),
        float(sl_atr), float(tp_atr), int(max_barras), float(trail_atr), int(expiracion_barras), eod,
    )
