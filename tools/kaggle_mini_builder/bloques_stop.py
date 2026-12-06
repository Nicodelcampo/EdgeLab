"""Módulo de órdenes STOP intrabarra (SQX + AlgoCloud ORDERS STOP) y selector por estabilidad temporal.

Transfiere al Mini-Builder Kaggle la mecánica ganadora encontrada en SQX (EURUSD/USDJPY 2003-2011):
  - órdenes STOP simétricas (BREAKOUT_HL, HIGH_LOW_ATR, BB_BAND, KC_CHANNEL) estrictamente causales (<= t);
  - relleno conservador K28/K40 (brechas de apertura y prioridad de SL intrabarra);
  - filtro estricto de fricción relativa (friccion/R <= 0.08, F-STOP-GRANDE-FRENTE-A-FRICCION);
  - modo prop opcional `sin_overnight=True` (cierre plano antes de 16:45 ET, F-LUCID-SIN-OVERNIGHT);
  - selección por estabilidad entre sub-períodos + información neta por mes en vez de t crudo.
"""
from __future__ import annotations

import math
from typing import Any, Callable

import numpy as np
import pandas as pd

from . import bloques_contexto as _ctx  # noqa: F401
from .bloques_base import REGISTRO_CONTEXTOS, DatosMercado
from .compositor import _tag_params, expandir_celdas
from .fase2_cpu_numba import simular_estado_stop_cpu

NivelStopFn = Callable[[DatosMercado, dict[str, Any]], tuple[np.ndarray, np.ndarray]]
REGISTRO_NIVELES_STOP: dict[str, NivelStopFn] = {}

HUECO_MIN_STOP = pd.Timedelta(days=4)


def registrar_nivel_stop(block_id: str) -> Callable[[NivelStopFn], NivelStopFn]:
    def _dec(fn: NivelStopFn) -> NivelStopFn:
        REGISTRO_NIVELES_STOP[block_id] = fn
        return fn
    return _dec


@registrar_nivel_stop("STOP_BREAKOUT_HL")
def stop_breakout_hl(datos: DatosMercado, params: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """Nivel STOP en máximo/mínimo móvil de `lookback` barras incluyendo `t` (SQX BREAKOUT_HL + AlgoCloud)."""
    lb = max(int(params.get("lookback", 20)), 2)
    up = pd.Series(datos.high, dtype=np.float64).rolling(lb, min_periods=lb).max().to_numpy(dtype=np.float64)
    lo = pd.Series(datos.low, dtype=np.float64).rolling(lb, min_periods=lb).min().to_numpy(dtype=np.float64)
    return up, lo


@registrar_nivel_stop("STOP_HIGH_LOW_ATR")
def stop_high_low_atr(datos: DatosMercado, params: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """Nivel STOP `high[t] + k*ATR(w)` / `low[t] - k*ATR(w)` (AlgoCloud lc Order High+ATR / Low-ATR)."""
    w = int(params.get("atr_w", 14))
    k = float(params.get("k_atr", 0.5))
    atr = datos.atr(w)
    up = np.where(np.isfinite(atr), datos.high + k * atr, np.nan)
    lo = np.where(np.isfinite(atr), datos.low - k * atr, np.nan)
    return up, lo


@registrar_nivel_stop("STOP_BB_BAND")
def stop_bb_band(datos: DatosMercado, params: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """Nivel STOP en banda Bollinger `SMA(w) ± k*std(w)` (SQX BB_BAND + AlgoCloud Order BB)."""
    w = max(int(params.get("ventana", 20)), 2)
    k = float(params.get("k_std", 2.0))
    s = pd.Series(datos.close, dtype=np.float64)
    ma = s.rolling(w, min_periods=w).mean().to_numpy(dtype=np.float64)
    sd = s.rolling(w, min_periods=w).std(ddof=1).to_numpy(dtype=np.float64)
    return ma + k * sd, ma - k * sd


@registrar_nivel_stop("STOP_KC_CHANNEL")
def stop_kc_channel(datos: DatosMercado, params: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """Nivel STOP en canal Keltner `EMA(w) ± k*ATR(w)` (SQX KC_CHANNEL + AlgoCloud Order KC)."""
    w = max(int(params.get("ventana", 20)), 2)
    k = float(params.get("k_atr", 1.5))
    ema = pd.Series(datos.close, dtype=np.float64).ewm(span=w, adjust=False, min_periods=w).mean().to_numpy(dtype=np.float64)
    atr = datos.atr(w)
    return ema + k * atr, ema - k * atr


def mascara_cierre_sesion(timestamps: pd.DatetimeIndex, hora_cierre: str = "16:00") -> np.ndarray:
    """Devuelve máscara int8 por sesión CME (18:00 → 17:00 NY): marca el último cierre `<= hora_cierre` sin cerrar domingos nocturnos."""
    ts = pd.DatetimeIndex(timestamps)
    n = len(ts)
    mask = np.zeros(n, dtype=np.int8)
    if n == 0:
        return mask
    h_str, m_str = str(hora_cierre).strip().split(":")
    lim_min_ses = ((int(h_str) - 18) % 24) * 60 + int(m_str)
    ses = (ts + pd.Timedelta(hours=6)).normalize().asi8
    min_ses = ((ts.hour.to_numpy(dtype=np.int32) - 18) % 24) * 60 + ts.minute.to_numpy(dtype=np.int32)
    ultimo_ses: dict[int, int] = {}
    for i in range(n):
        s = int(ses[i])
        if min_ses[i] <= lim_min_ses:
            ultimo_ses[s] = i
    for idx in ultimo_ses.values():
        if min_ses[idx] >= 600:  # >= 04:00 ET: evita cerrar en sesiones parciales solo nocturnas
            mask[idx] = 1
    return mask


def cortar_huecos_stop(timestamps: pd.DatetimeIndex, max_barras: int) -> np.ndarray:
    """True en las barras cercanas a huecos > 4 días entre bloques A5 para impedir operaciones fantasma."""
    ts = pd.DatetimeIndex(timestamps)
    m = np.zeros(len(ts), dtype=bool)
    if len(ts) < 2:
        return m
    huecos = np.flatnonzero((ts[1:] - ts[:-1]) > HUECO_MIN_STOP)
    margen = max(int(max_barras) + 2, 2)
    for i in huecos:
        m[max(0, i - margen): i + 1] = True
    return m


def _recorrer_salida(
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    eod: np.ndarray,
    bar_ent: int,
    entrada: float,
    a: float,
    lado: float,
    sl_atr: float,
    tp_atr: float,
    trail_atr: float,
    max_barras: int,
) -> tuple[float, int]:
    """Recorre barra a barra desde `bar_ent` aplicando SL conservador, TP, cierre EOD y trailing (K28)."""
    T = len(close)
    sl = entrada - lado * sl_atr * a if sl_atr > 0.0 else -1e18 * lado
    tp = entrada + lado * tp_atr * a if tp_atr > 0.0 else 1e18 * lado
    fin = min(bar_ent + max(int(max_barras), 1) - 1, T - 1)
    salida = float(close[fin])
    k = bar_ent
    while k <= fin:
        if lado > 0.0:
            if sl_atr > 0.0 and low[k] <= sl:
                salida = sl
                break
            if tp_atr > 0.0 and high[k] >= tp and k > bar_ent:
                salida = tp
                break
            if eod[k] != 0:
                salida = float(close[k])
                break
            if tp_atr > 0.0 and high[k] >= tp and k == bar_ent:
                salida = tp
                break
            if trail_atr > 0.0:
                cand = float(high[k]) - trail_atr * a
                if cand > sl:
                    sl = cand
        else:
            if sl_atr > 0.0 and high[k] >= sl:
                salida = sl
                break
            if tp_atr > 0.0 and low[k] <= tp and k > bar_ent:
                salida = tp
                break
            if eod[k] != 0:
                salida = float(close[k])
                break
            if tp_atr > 0.0 and low[k] <= tp and k == bar_ent:
                salida = tp
                break
            if trail_atr > 0.0:
                cand = float(low[k]) + trail_atr * a
                if cand < sl:
                    sl = cand
        if k == fin:
            salida = float(close[k])
        k += 1
    return salida, min(k, fin)


def simular_detalle_stop_secuencial(
    open_: np.ndarray,
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    atr: np.ndarray,
    senal_T: np.ndarray,
    nivel_T: np.ndarray,
    sl_atr: float,
    tp_atr: float,
    max_barras: int,
    friccion: float,
    trail_atr: float = 0.0,
    expiracion_barras: int = 1,
    cierre_eod_mask: np.ndarray | None = None,
) -> list[dict[str, float | int]]:
    """Extrae cada operación individual de una estrategia STOP con idéntica lógica K28/K40 a `simular_estado_stop_cpu`."""
    T = len(open_)
    eod = np.zeros(T, dtype=np.int8) if cierre_eod_mask is None else np.asarray(cierre_eod_mask, dtype=np.int8)
    trades: list[dict[str, float | int]] = []
    t = 0
    while t < T - 1:
        sig = int(senal_T[t])
        if sig == 0:
            t += 1
            continue
        nivel = float(nivel_T[t])
        a = float(atr[t])
        if not np.isfinite(nivel) or not np.isfinite(a) or a <= 0.0:
            t += 1
            continue
        riesgo_pts = sl_atr * a if sl_atr > 0.0 else (trail_atr * a if trail_atr > 0.0 else a)
        if not np.isfinite(riesgo_pts) or riesgo_pts <= 1e-9:
            t += 1
            continue

        lado = 1.0 if sig > 0 else -1.0
        e_lim = min(t + max(int(expiracion_barras), 1), T - 1)
        e = t + 1
        entrada = math.nan
        bar_ent = -1
        while e <= e_lim:
            if lado > 0.0:
                if high[e] >= nivel:
                    entrada = max(float(open_[e]), nivel)
                    bar_ent = e
                    break
            else:
                if low[e] <= nivel:
                    entrada = min(float(open_[e]), nivel)
                    bar_ent = e
                    break
            e += 1
        if bar_ent < 0:
            t += 1
            continue

        salida, bar_sal = _recorrer_salida(high, low, close, eod, bar_ent, entrada, a, lado, sl_atr, tp_atr, trail_atr, max_barras)
        salida_op, _ = _recorrer_salida(high, low, close, eod, bar_ent, entrada, a, -lado, sl_atr, tp_atr, trail_atr, max_barras)
        pnl_pts_bruto = lado * (salida - entrada)
        pnl_pts_opuesto = (-lado) * (salida_op - entrada)
        r_bruto = pnl_pts_bruto / riesgo_pts
        r_neto = (pnl_pts_bruto - friccion) / riesgo_pts
        r_bruto_op = pnl_pts_opuesto / riesgo_pts
        r_neto_op = (pnl_pts_opuesto - friccion) / riesgo_pts
        trades.append({
            "bar_sig": t,
            "bar_ent": bar_ent,
            "bar_sal": bar_sal,
            "lado": int(lado),
            "entrada": entrada,
            "salida": salida,
            "riesgo_pts": riesgo_pts,
            "r_bruto": r_bruto,
            "r_neto": r_neto,
            "r_bruto_opuesto": r_bruto_op,
            "r_neto_opuesto": r_neto_op,
        })
        t = bar_sal + 1
    return trades


def _estabilidad_subperiodos(r_ops: np.ndarray, n_subperiodos: int = 4) -> tuple[float, float, float]:
    """Calcula `(frac_subperiodos_pos, peor_subperiodo_R, estabilidad_score)` dividiendo cronológicamente los trades."""
    n = len(r_ops)
    if n < max(n_subperiodos, 4):
        tot = float(np.sum(r_ops)) if n else 0.0
        return (1.0 if tot > 0 else 0.0), tot, tot
    trozos = np.array_split(r_ops, n_subperiodos)
    sumas = [float(np.sum(tr)) for tr in trozos if len(tr) > 0]
    frac_pos = sum(1 for s in sumas if s > 0.0) / float(len(sumas))
    peor = min(sumas)
    medias = [float(np.mean(tr)) for tr in trozos if len(tr) > 0]
    sd_m = float(np.std(medias, ddof=1)) if len(medias) > 1 else 0.0
    score = float(np.mean(medias)) / (sd_m + 0.05)
    return frac_pos, peor, score


def evaluar_candidatas_stop(
    datos: DatosMercado,
    contextos: list[dict[str, Any]],
    niveles_stop: list[dict[str, Any]],
    salidas_stop: list[dict[str, Any]],
    friccion: float,
    barras_por_mes: float = 440.0,
    sin_overnight: bool = False,
    hora_cierre_eod: str = "16:00",
    max_friccion_r: float = 0.08,
    n_subperiodos: int = 4,
    expiracion_barras: int = 1,
) -> list[dict[str, Any]]:
    """Evalúa combinaciones `(ctx × stop × lado × salida_stop)` en CPU Numba con filtro de fricción y estabilidad."""
    atr = datos.atr(20)
    eod_mask = mascara_cierre_sesion(datos.timestamps, hora_cierre_eod) if sin_overnight else None
    n_meses = max(datos.n / max(float(barras_por_mes), 1.0), 1e-6)

    ctx_evals: list[tuple[str, np.ndarray]] = []
    for c in contextos:
        cid = c["id"]
        fn = REGISTRO_CONTEXTOS[cid]
        for p in expandir_celdas(c.get("parametros")):
            ctx_evals.append((f"{cid}{_tag_params(p)}", np.asarray(fn(datos, p), dtype=bool)))

    niv_evals: list[tuple[str, dict[str, Any], np.ndarray, np.ndarray]] = []
    for nv in niveles_stop:
        nid = nv["id"]
        fn = REGISTRO_NIVELES_STOP[nid]
        for p in expandir_celdas(nv.get("parametros")):
            up, lo = fn(datos, p)
            niv_evals.append((f"{nid}{_tag_params(p)}", p, np.asarray(up, dtype=np.float64), np.asarray(lo, dtype=np.float64)))

    resultados: list[dict[str, Any]] = []
    for sal in salidas_stop:
        sid = sal["id"]
        for s_params in expandir_celdas(sal.get("parametros")):
            sl_atr = float(s_params.get("sl_atr", s_params.get("trail_atr", 2.0)))
            tp_atr = float(s_params.get("tp_atr", 0.0))
            trail_atr = float(s_params.get("trail_atr", 0.0))
            max_barras = int(s_params.get("max_barras", 24))
            sal_tag = f"{sid}{_tag_params(s_params)}"
            hueco_mask = cortar_huecos_stop(datos.timestamps, max_barras)

            specs: list[tuple[str, int, str, dict[str, Any], str, dict[str, Any], np.ndarray, np.ndarray]] = []
            sig_cols: list[np.ndarray] = []
            niv_cols: list[np.ndarray] = []

            for ctag, cmask in ctx_evals:
                habilitada = cmask & (~hueco_mask)
                for ntag, np_dict, up, lo in niv_evals:
                    for lado_str, lado_int, niv_arr in (("LONG", 1, up), ("SHORT", -1, lo)):
                        firma = f"{ctag}|{ntag}_{lado_str}|{sal_tag}"
                        sig_col = np.where(habilitada, lado_int, 0).astype(np.int8)
                        sig_cols.append(sig_col)
                        niv_cols.append(niv_arr)
                        specs.append((firma, lado_int, ctag, {}, ntag, np_dict, sig_col, niv_arr))

            if not sig_cols:
                continue
            S_TM = np.column_stack(sig_cols)
            N_TM = np.column_stack(niv_cols)
            sim = simular_estado_stop_cpu(
                datos.open, datos.high, datos.low, datos.close, atr, S_TM, N_TM,
                sl_atr=sl_atr, tp_atr=tp_atr, max_barras=max_barras,
                friccion=float(friccion), trail_atr=trail_atr,
                expiracion_barras=int(expiracion_barras), cierre_eod_mask=eod_mask,
            )

            for i, (firma, lado_int, ctag, _, ntag, np_dict, sig_col, niv_arr) in enumerate(specs):
                n_tr = int(sim["n_trades"][i])
                pnl_r = float(sim["pnl_R"][i])
                t_tr = float(sim["t_trade"][i])
                mdd = float(sim["max_dd_R"][i])
                ops_mes = n_tr / n_meses

                trades = (
                    simular_detalle_stop_secuencial(
                        datos.open, datos.high, datos.low, datos.close, atr, sig_col, niv_arr,
                        sl_atr=sl_atr, tp_atr=tp_atr, max_barras=max_barras,
                        friccion=float(friccion), trail_atr=trail_atr,
                        expiracion_barras=int(expiracion_barras), cierre_eod_mask=eod_mask,
                    )
                    if n_tr > 0
                    else []
                )
                if trades:
                    r_arr = np.array([tr["r_neto"] for tr in trades], dtype=np.float64)
                    riesgos = np.array([tr["riesgo_pts"] for tr in trades], dtype=np.float64)
                    fric_r_med = float(np.median(float(friccion) / np.maximum(riesgos, 1e-9)))
                    r_op = float(np.mean(r_arr))
                    sd_r = float(np.std(r_arr, ddof=1)) if len(r_arr) > 1 else 0.0
                    info_mes = ops_mes * ((r_op / sd_r) ** 2) if sd_r > 1e-12 else 0.0
                    frac_pos, peor_sub, est_score = _estabilidad_subperiodos(r_arr, n_subperiodos=n_subperiodos)
                    # Serie diaria de R neto para deduplicación por correlación
                    fechas_sal = datos.timestamps[[int(tr["bar_sal"]) for tr in trades]].normalize()
                    s_diaria = pd.Series(r_arr, index=fechas_sal).groupby(level=0).sum()
                else:
                    fric_r_med = float("inf") if friccion > 0 else 0.0
                    r_op, sd_r, info_mes, frac_pos, peor_sub, est_score = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
                    s_diaria = pd.Series(dtype=np.float64)

                resultados.append({
                    "firma": firma,
                    "contexto_tag": ctag,
                    "nivel_tag": ntag,
                    "nivel_params": np_dict,
                    "salida_tag": sal_tag,
                    "salida_params": {"sl_atr": sl_atr, "tp_atr": tp_atr, "trail_atr": trail_atr, "max_barras": max_barras},
                    "lado": lado_int,
                    "n_trades": n_tr,
                    "ops_mes": float(ops_mes),
                    "pnl_R": pnl_r,
                    "r_op_neto": r_op,
                    "sd_r": sd_r,
                    "t_trade": t_tr,
                    "max_dd_R": mdd,
                    "info_mes": float(info_mes),
                    "friccion_r_mediana": fric_r_med,
                    "pasa_friccion": bool(fric_r_med <= float(max_friccion_r)),
                    "frac_subperiodos_pos": float(frac_pos),
                    "peor_subperiodo_R": float(peor_sub),
                    "estabilidad_score": float(est_score),
                    "sin_overnight": bool(sin_overnight),
                    "expiracion_barras": int(expiracion_barras),
                    "serie_diaria": s_diaria,
                    "sig_col": sig_col,
                    "niv_arr": niv_arr,
                })
    return resultados


def seleccionar_por_estabilidad(
    candidatas: list[dict[str, Any]],
    top_k: int = 10,
    ops_mes_min: float = 8.0,
    min_frac_pos: float = 0.50,
    max_friccion_r: float = 0.08,
    corr_max: float = 0.50,
    pctl_min: float | None = None,
) -> list[dict[str, Any]]:
    """Filtra por fricción, frecuencia y estabilidad temporal; deduplica por correlación diaria <= `corr_max`."""
    elegibles = []
    for c in candidatas:
        if float(c.get("friccion_r_mediana", math.inf)) > float(max_friccion_r):
            continue
        if float(c.get("ops_mes", 0.0)) < float(ops_mes_min):
            continue
        if float(c.get("frac_subperiodos_pos", 0.0)) < float(min_frac_pos):
            continue
        if float(c.get("r_op_neto", 0.0)) <= 0.0:
            continue
        if pctl_min is not None and float(c.get("pctl_nulo", 1.0)) < float(pctl_min):
            continue
        elegibles.append(c)

    elegibles.sort(
        key=lambda x: (
            float(x.get("frac_subperiodos_pos", 0.0)),
            float(x.get("info_mes", 0.0)),
            float(x.get("r_op_neto", 0.0)),
        ),
        reverse=True,
    )

    elegidas: list[dict[str, Any]] = []
    series_sel: list[pd.Series] = []
    for c in elegibles:
        s = c.get("serie_diaria")
        if corr_max < 1.0 and isinstance(s, pd.Series) and len(s) > 2 and series_sel:
            saltar = False
            for s_prev in series_sel:
                idx = s.index.union(s_prev.index)
                a = s.reindex(idx).fillna(0.0).to_numpy(dtype=np.float64)
                b = s_prev.reindex(idx).fillna(0.0).to_numpy(dtype=np.float64)
                if np.std(a) > 1e-12 and np.std(b) > 1e-12:
                    rho = abs(float(np.corrcoef(a, b)[0, 1]))
                    if np.isfinite(rho) and rho > float(corr_max):
                        saltar = True
                        break
            if saltar:
                continue
        elegidas.append(c)
        if isinstance(s, pd.Series):
            series_sel.append(s)
        if len(elegidas) >= int(top_k):
            break
    return elegidas
