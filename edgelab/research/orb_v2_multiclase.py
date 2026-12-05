"""ORB-V2-MC (2026-12-01): Open Range Breakout estructural multi-clase para tablas A5.

Diseñado tras auditar los fracasos históricos de ORB (`F-ORB5-BRUTO-ESTABLE`,
`F-ORB-EMA20-NQ-STOP-OPUESTO`, `F-REELS-20261108`) y su superación en
`EXTERNAS-ESTRUCTURALES-A5` (`ES5N`, `Dual Thrust`):
1. Todo stop inicial tiene piso estructural `>= 0.60 * ATR20_D1` (pasa Fase 0 <= 0.08 R
   en NQ, ES, YM, RTY, GC, CL, EURUSD y USDJPY; verificado antes de mirar retornos).
2. Salida al cierre de sesión (`fin_t` aritmético en segundos UTC, sin lookup al índice
   futuro ni TPs técnicos tempranos que regalen la cola derecha).
3. Ventanas nativas de apertura según clase de activo (ET / NY):
   - Renta variable US (`NQ, ES, YM, RTY, EMD, SINT`): 09:30–15:55 NY
   - Oro (`GC`): 08:20–16:30 NY
   - Crudo (`CL`): 09:00–16:30 NY
   - Divisas Londres+NY (`EURUSD / 6E`, `USDJPY / 6J`): 03:00–16:30 NY
4. Causalidad estricta (`K48`): todo estado diario (`ATR20_D1`, `rng4`, `ER14`,
   `RSI10_D1`, `prev_close`) se actualiza exclusivamente al finalizar la sesión `d - 1`.
5. Custodia A5 estricta: fuera de datos sintéticos (`<= 19000101`), nunca se emiten
   eventos en `ses >= HOLDOUT_PRIMERA_SESION_INT` salvo que `A5_MODO == 'HOLDOUT'` o `'COMPLETO'`.
"""
from __future__ import annotations

import os
from collections import deque

import numpy as np
import pandas as pd

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque
from edgelab.research.ib_madonna import minuto_ny

NOMBRE = "ORB-V2-MC"
ACEPTA_SPREAD_ESTIMADO = (
    "docs/research/orb_v2_multiclase_20261201/PREREGISTRO.md y "
    "docs/research/orb_v2_multiclase_20261201/PREREGISTRO_M1NT8_EXPANSION.md — "
    "CL, NG, SI, HG, 6J, ZB y ZN usan spread estimado (K33)"
)
EJECUCIONES = [("PRECIOS", "obj", "stop", "fin_t")]
DEFINICIONES = [
    "V1_ORB5_ATR",
    "V2_NOISE_STRUCT",
    "V3_DUAL_THRUST_EOD",
    "V4_DRIVE30_NEUTRO",
    "V5_ORB30_GAP",
    "V6_ORB30_FADE",
]
CONTROL = {
    "V1_ORB5_ATR": "V1_CTRL",
    "V2_NOISE_STRUCT": "V1_CTRL",
    "V3_DUAL_THRUST_EOD": "V1_CTRL",
    "V4_DRIVE30_NEUTRO": "V4_EXTREMO",
    "V5_ORB30_GAP": "V1_CTRL",
    "V6_ORB30_FADE": "V1_CTRL",
}
CONTROLES = sorted(set(CONTROL.values()))
FUENTE_COSTO = {
    "M1NT8:NQ": "NQ",
    "M1NT8:ES": "ES",
    "M1NT8:YM": "YM",
    "M1NT8:RTY": "RTY",
    "M1NT8:EMD": "EMD",
    "M1NT8:GC": "GC",
    "M1NT8:CL": "CL",
    "M1NT8:NG": "NG",
    "M1NT8:SI": "SI",
    "M1NT8:HG": "HG",
    "M1NT8:6E": "6E",
    "M1NT8:6B": "6B",
    "M1NT8:ZB": "ZB",
    "M1NT8:ZN": "ZN",
    "M1DK:LIGHTCMDUSD": "CL",
    "M1DK:EURUSD_M1_dukas": "6E",
    "M1DK:USDJPY_M1_dukas": "6J",
    "M1DK:NQ_M1_dukas": "NQ",
    "M1DK:SP_M1_dukas": "ES",
    "M1DK:DJ_M1_dukas": "YM",
    "M1DK:USSC2000IDXUSD": "RTY",
    "M1DK:XAUUSD_M1_dukas": "GC",
    "SINT": "NQ",
}
PREFLIGHT_PRECIO = (None, 0.25)

# (open_mo, or5_eval, or30_eval, ent_end, fin_mo, ses_hi) en minutos desde 00:00 NY
_VENTANAS = {
    "GC": (500, 504, 529, 900, 990, 1000),
    "CL": (540, 544, 569, 900, 990, 1000),
    "FX": (180, 184, 209, 900, 990, 1000),
    "BONO": (500, 504, 529, 840, 900, 905),
    "EQ": (570, 574, 599, 870, 955, 960),
}


def _perfil_fuente(fuente: str, c_arr: np.ndarray) -> tuple[int, int, int, int, int, int]:
    f = str(fuente or "").upper()
    sym = f.split(":", 1)[-1]
    if sym in {"GC", "SI", "HG"} or "XAUUSD" in f:
        return _VENTANAS["GC"]
    if sym in {"CL", "NG"} or "LIGHTCMDUSD" in f:
        return _VENTANAS["CL"]
    if sym in {"6E", "6B", "6J"} or any(k in f for k in ("EURUSD", "USDJPY")):
        return _VENTANAS["FX"]
    if sym in {"ZB", "ZN"}:
        return _VENTANAS["BONO"]
    if sym in {"NQ", "ES", "YM", "RTY", "EMD", "SINT"} or any(
        k in f for k in ("NQ_M1", "SP_M1", "DJ_M1", "USATECH", "USA500", "USA30", "USSC2000")
    ):
        return _VENTANAS["EQ"]
    # Respaldo por escala de precio sólo si no viene FUENTE declarada
    if len(c_arr):
        med = float(np.median(c_arr[: min(500, len(c_arr))]))
        if med < 5.0:
            return _VENTANAS["FX"]
    return _VENTANAS["EQ"]


def _rsi_step(prev_c: float | None, cur_c: float, avg_g: float | None, avg_l: float | None, n: int):
    if prev_c is None:
        return avg_g, avg_l, 50.0
    d = cur_c - prev_c
    g = max(d, 0.0)
    l = max(-d, 0.0)
    if avg_g is None or avg_l is None:
        return g, l, 50.0
    ag = (avg_g * (n - 1) + g) / n
    al = (avg_l * (n - 1) + l) / n
    if al <= 1e-12:
        return ag, al, (100.0 if ag > 1e-12 else 50.0)
    rs = ag / al
    return ag, al, 100.0 - 100.0 / (1.0 + rs)


def eventos(ctx: dict) -> pd.DataFrame:
    """Genera los eventos diarios causales de ORB-V2-MC sobre contexto M1."""
    o = np.asarray(ctx["o"], float)
    h = np.asarray(ctx["h"], float)
    l = np.asarray(ctx["l"], float)
    c = np.asarray(ctx["c"], float)
    ses = np.asarray(ctx["ses"], np.int64)
    t_arr = np.asarray(ctx["t"], np.int64)
    mo = minuto_ny(t_arr)

    fuente = str(ctx.get("fuente") or os.environ.get("FUENTE", "") or "")
    open_mo, or5_eval, or30_eval, ent_end, fin_mo, ses_hi = _perfil_fuente(fuente, c)
    all_defs = DEFINICIONES + CONTROLES
    cols = ["k", "lado", "ref", "ext", "rg", "obj", "stop", "fin_t"] + all_defs
    if len(ses) == 0:
        return pd.DataFrame(columns=cols)

    a5_modo = os.environ.get("A5_MODO", "").upper()
    permitir_ho = a5_modo in ("HOLDOUT", "COMPLETO")

    cambios = np.flatnonzero(ses[1:] != ses[:-1]) + 1
    inicios = np.concatenate(([0], cambios))
    fines = np.concatenate((cambios, [len(ses)]))

    atr20 = deque(maxlen=20)
    closes15 = deque(maxlen=15)
    highs4 = deque(maxlen=4)
    lows4 = deque(maxlen=4)
    prev_close: float | None = None
    rsi10_g: float | None = None
    rsi10_l: float | None = None
    rsi10_val: float = 50.0

    filas: list[dict] = []

    def emit(defn: str, k: int, lado: int, rg_stop: float) -> None:
        ref = float(c[k])
        rg_pos = float(rg_stop)
        if not (np.isfinite(ref) and np.isfinite(rg_pos) and rg_pos > 0.0):
            return
        stop_px = ref - lado * rg_pos
        if stop_px <= 0.0 and lado > 0:
            # Guardia de precio positivo para FX/commodities (stop estructural nunca negativo)
            stop_px = max(stop_px, 1e-6)
        obj_px = ref + lado * (100.0 * rg_pos)
        fin_t = int(t_arr[k]) + int(fin_mo - mo[k]) * 60
        row = {
            "k": int(k),
            "lado": int(lado),
            "ref": ref,
            "ext": ref,
            "rg": rg_pos,
            "obj": float(obj_px),
            "stop": float(stop_px),
            "fin_t": fin_t,
        }
        for d_name in all_defs:
            row[d_name] = (d_name == defn)
        filas.append(row)

    for s_idx in range(len(inicios)):
        a = int(inicios[s_idx])
        b = int(fines[s_idx])
        s_val = int(ses[a])
        # Custodia estricta A5: fuera de sintéticos (<= 19000101), bloquea >= holdout salvo autorización explícita
        en_holdout = (s_val > 19000101) and (s_val >= HOLDOUT_PRIMERA_SESION_INT)
        puede_emitir = (not en_holdout) or permitir_ho
        if s_val > 19000101 and not permitir_ho and a5_bloque(s_val) == "HOLDOUT":
            puede_emitir = False

        mo_s = mo[a:b]
        in_ses = (mo_s >= open_mo) & (mo_s < ses_hi)
        if not np.any(in_ses):
            continue

        rel_idx = np.flatnonzero(in_ses) + a
        k_first = int(rel_idx[0])
        k_last = int(rel_idx[-1])
        open_px = float(o[k_first])
        hi_ses = float(np.max(h[rel_idx]))
        lo_ses = float(np.min(l[rel_idx]))
        cl_ses = float(c[k_last])

        # Evaluar señales únicamente cuando hay historial diario suficiente (20 sesiones previas)
        if puede_emitir and len(atr20) >= 20 and prev_close is not None and len(highs4) >= 4:
            atr_d = float(np.mean(atr20))
            if np.isfinite(atr_d) and atr_d > 0.0:
                stop_75 = 0.75 * atr_d
                stop_70 = 0.70 * atr_d
                stop_65 = 0.65 * atr_d

                # ER14 estrictamente causal (cierres de las 15 sesiones previas -> 14 retornos)
                er14 = 0.0
                if len(closes15) >= 15:
                    arr_c = np.asarray(closes15, dtype=float)
                    diffs = np.abs(np.diff(arr_c))
                    denom = float(np.sum(diffs))
                    if denom > 1e-12:
                        er14 = abs(float(arr_c[-1] - arr_c[0])) / denom

                # Dual Thrust 4-session range causal
                hh4 = float(max(highs4))
                ll4 = float(min(lows4))
                c_list = list(closes15)[-4:]
                hc4 = float(max(c_list))
                lc4 = float(min(c_list))
                rng4 = max(hh4 - lc4, hc4 - ll4)
                dt_off = 0.65 * rng4
                dt_stop = max(dt_off, stop_65)

                gap = open_px - float(prev_close)
                gap_dir = 1 if gap >= 0.15 * atr_d else (-1 if gap <= -0.15 * atr_d else 0)

                or5_hi = -np.inf
                or5_lo = np.inf
                or5_listo = False
                or30_hi = -np.inf
                or30_lo = np.inf
                or30_listo = False

                done_v1 = False
                done_v2 = False
                done_v3 = False
                done_v4 = False
                done_v5 = False
                done_v6 = False

                for k in rel_idx:
                    m_k = int(mo[k])
                    hi_k = float(h[k])
                    lo_k = float(l[k])
                    cl_k = float(c[k])

                    if m_k <= or5_eval:
                        if hi_k > or5_hi:
                            or5_hi = hi_k
                        if lo_k < or5_lo:
                            or5_lo = lo_k
                        if m_k == or5_eval:
                            or5_listo = True

                    if m_k <= or30_eval:
                        if hi_k > or30_hi:
                            or30_hi = hi_k
                        if lo_k < or30_lo:
                            or30_lo = lo_k
                        if m_k == or30_eval:
                            or30_listo = True

                            # V4 / V4_EXTREMO justo al cierre del bloque 30m (mo == or30_eval)
                            if not done_v4 and m_k <= ent_end:
                                ret30 = cl_k - open_px
                                if abs(ret30) >= 0.15 * atr_d:
                                    lado4 = 1 if ret30 > 0.0 else -1
                                    defn4 = "V4_DRIVE30_NEUTRO" if (40.0 <= rsi10_val <= 60.0) else "V4_EXTREMO"
                                    emit(defn4, int(k), lado4, stop_65)
                                    done_v4 = True

                            # V6 fade de extensión exhausta (> 0.90 ATR20 desde cierre previo) al cierre 30m
                            if not done_v6 and m_k <= ent_end:
                                ext_move = cl_k - float(prev_close)
                                if abs(ext_move) >= 0.90 * atr_d:
                                    lado6 = -1 if ext_move > 0.0 else 1
                                    emit("V6_ORB30_FADE", int(k), lado6, stop_75)
                                    done_v6 = True

                    # V1 / V1_CTRL / V2 después del rango 5m (m_k > or5_eval)
                    if or5_listo and (or5_eval < m_k <= ent_end):
                        or5_rg = max(0.0, or5_hi - or5_lo)
                        if not done_v1:
                            lado1 = 1 if cl_k > or5_hi else (-1 if cl_k < or5_lo else 0)
                            if lado1 != 0:
                                rg1 = max(or5_rg, stop_75)
                                emit("V1_ORB5_ATR", int(k), lado1, rg1)
                                emit("V1_CTRL", int(k), -lado1, rg1)
                                done_v1 = True
                        if not done_v2 and er14 >= 0.25 and or5_rg <= 0.45 * atr_d:
                            lado2 = 1 if cl_k > or5_hi else (-1 if cl_k < or5_lo else 0)
                            if lado2 != 0:
                                emit("V2_NOISE_STRUCT", int(k), lado2, stop_75)
                                done_v2 = True

                    # V3 Dual Thrust desde open_mo+5 hasta ent_end
                    if not done_v3 and (open_mo + 5 <= m_k <= ent_end) and dt_off > 0.0:
                        if cl_k > open_px + dt_off:
                            emit("V3_DUAL_THRUST_EOD", int(k), 1, dt_stop)
                            done_v3 = True
                        elif cl_k < open_px - dt_off:
                            emit("V3_DUAL_THRUST_EOD", int(k), -1, dt_stop)
                            done_v3 = True

                    # V5 ORB 30m alineado con gap causal previo
                    if or30_listo and not done_v5 and (or30_eval < m_k <= ent_end) and gap_dir != 0:
                        or30_rg = max(0.0, or30_hi - or30_lo)
                        if gap_dir > 0 and cl_k > or30_hi:
                            emit("V5_ORB30_GAP", int(k), 1, max(or30_rg, stop_70))
                            done_v5 = True
                        elif gap_dir < 0 and cl_k < or30_lo:
                            emit("V5_ORB30_GAP", int(k), -1, max(or30_rg, stop_70))
                            done_v5 = True

                    if m_k > ent_end:
                        break

        # Actualización diaria estrictamente al cierre de la sesión (`d` cerrado -> listo para `d+1`)
        tr = (
            max(hi_ses - lo_ses, abs(hi_ses - prev_close), abs(lo_ses - prev_close))
            if prev_close is not None
            else (hi_ses - lo_ses)
        )
        if np.isfinite(tr) and tr > 0.0:
            atr20.append(tr)
        rsi10_g, rsi10_l, rsi10_val = _rsi_step(prev_close, cl_ses, rsi10_g, rsi10_l, 10)
        prev_close = cl_ses
        closes15.append(cl_ses)
        highs4.append(hi_ses)
        lows4.append(lo_ses)

    E = pd.DataFrame(filas)
    for col in cols:
        if col not in E:
            E[col] = False if col in all_defs else np.nan
    for col in all_defs:
        E[col] = E[col].fillna(False).astype(bool)
    if not len(E):
        return pd.DataFrame(columns=cols)
    return (
        E[cols]
        .astype({"k": np.int64, "lado": np.int64, "fin_t": np.int64})
        .sort_values(["k", "lado"] + all_defs, kind="mergesort")
        .reset_index(drop=True)
    )
