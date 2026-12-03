"""EUROPE-BREAK (2026-12-02): Europe Session Break (@hooper.algo.fxx) con horario europeo DST-aware.

Reglas base adaptadas al motor EdgeLab (`tablas.py` / `ejecucion.py`) en A5 (`DESC <= 2018-12-31`, `REP <= 2025-07-31`):
1. Reloj europeo exacto con cambio de horario automático (`Europe/London` GMT/BST = `08:00 Londres` / `09:00 CET` todo el año):
   - Invierno (GMT): apertura `08:00 UTC` (`03:00 ET`).
   - Verano (BST): apertura `07:00 UTC` (`03:00 EDT`).
2. Quiet Stretch pre-Europa: `01:00–08:00 Europe/London` (`60 <= mo_lon < 480`).
3. Apertura europea (`mo_lon >= 480`) y ventana hasta `16:00 Europe/London` (`mo_lon <= 960`):
   vela M15 cerrada (`(mo_lon - 480) % 15 == 14`) con **cierre** claramente fuera (mecha no cuenta).
4. Máximo `1` operación por día, stop por volatilidad (`0,75 * ATR20_D1`) y objetivo fijo en R (`1.5 R` / `2.0 R`),
   comparando `EUR_BRK_M15_RR15`, `EUR_BRK_M15_BUF01` (buffer `0,10 ATR20`) y `EUR_BRK_M15_RR20` vs `EUR_BRK_CTRL`.
"""
from __future__ import annotations

import os
from collections import deque

import numpy as np
import pandas as pd

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque
from edgelab.research.orb_v2_multiclase import FUENTE_COSTO

NOMBRE = "EUROPE-BREAK"
ACEPTA_SPREAD_ESTIMADO = (
    "docs/research/europe_session_break_20261202/PREREGISTRO.md — CL usa spread estimado 1 tick (K33)"
)
EJECUCIONES = [("PRECIOS", "obj", "stop", "fin_t")]
DEFINICIONES = [
    "EUR_BRK_M15_RR15",
    "EUR_BRK_M15_BUF01",
    "EUR_BRK_M15_RR20",
]
CONTROLES = ["EUR_BRK_CTRL"]
CONTROL = {d: "EUR_BRK_CTRL" for d in DEFINICIONES}
FILTROS = {
    "rango_chico": ("pre_rg_atr", "<=", 0.35),
    "rango_medio": ("pre_rg_atr", ">=", 0.35),
    "rango_acotado": ("pre_rg_atr", "<=", 0.80),
    "ventana_2h": ("min_desde_open", "<=", 120.0),
}
PREFLIGHT_PRECIO = (None, 0.25)

LON_QUIET_INI = 60   # 01:00 Europe/London
LON_OPEN_MO = 480    # 08:00 Europe/London (= 09:00 CET todo el año; 07:00 UTC verano / 08:00 UTC invierno)
LON_FIN_MO = 960     # 16:00 Europe/London


def minuto_londres(t) -> np.ndarray:
    """Minuto del día de apertura de cada vela M1 en `Europe/London` (con cambio de horario GMT/BST)."""
    lon = pd.to_datetime(np.asarray(t, np.int64) - 60, unit="s", utc=True).tz_convert("Europe/London")
    return (lon.hour * 60 + lon.minute).to_numpy(np.int64)


def _cerrar_velas_m15(
    rel_idx: np.ndarray,
    h: np.ndarray,
    l: np.ndarray,
    c: np.ndarray,
    mo: np.ndarray,
) -> list[dict]:
    """Construye velas M15 cerradas después de `LON_OPEN_MO` en orden estrictamente causal."""
    velas: list[dict] = []
    cur_bucket = -1
    b_h = b_l = 0.0
    for k in rel_idx:
        mk = int(mo[k])
        if mk < LON_OPEN_MO or mk >= LON_FIN_MO:
            continue
        bucket = (mk - LON_OPEN_MO) // 15
        rem = (mk - LON_OPEN_MO) % 15
        hk, lk, ck = float(h[k]), float(l[k]), float(c[k])
        if bucket != cur_bucket:
            cur_bucket = bucket
            b_h, b_l = hk, lk
        else:
            if hk > b_h:
                b_h = hk
            if lk < b_l:
                b_l = lk
        if rem == 14:
            velas.append({"k": int(k), "mo": mk, "h": b_h, "l": b_l, "c": ck})
    return velas


def eventos(ctx: dict) -> pd.DataFrame:
    """Genera eventos Europe Session Break con rango quieto 01:00–08:00 Londres y cierre M15."""
    o = np.asarray(ctx["o"], float)
    h = np.asarray(ctx["h"], float)
    l = np.asarray(ctx["l"], float)
    c = np.asarray(ctx["c"], float)
    ses = np.asarray(ctx["ses"], np.int64)
    t_arr = np.asarray(ctx["t"], np.int64)

    all_defs = DEFINICIONES + CONTROLES
    rasgos = ["pre_rg_atr", "min_desde_open"]
    cols = ["k", "lado", "ref", "ext", "rg", "obj", "stop", "fin_t"] + rasgos + all_defs
    if len(ses) == 0:
        return pd.DataFrame(columns=cols)

    mo_lon = minuto_londres(t_arr)
    a5_modo = os.environ.get("A5_MODO", "").upper()
    permitir_ho = a5_modo in ("HOLDOUT", "COMPLETO")

    cambios = np.flatnonzero(ses[1:] != ses[:-1]) + 1
    inicios = np.concatenate(([0], cambios))
    fines = np.concatenate((cambios, [len(ses)]))

    atr20 = deque(maxlen=20)
    prev_close: float | None = None
    filas: list[dict] = []

    for s_idx in range(len(inicios)):
        a = int(inicios[s_idx])
        b = int(fines[s_idx])
        s_val = int(ses[a])
        en_holdout = (s_val > 19000101) and (s_val >= HOLDOUT_PRIMERA_SESION_INT)
        puede_emitir = (not en_holdout) or permitir_ho
        if s_val > 19000101 and not permitir_ho and a5_bloque(s_val) == "HOLDOUT":
            puede_emitir = False

        idx_all = np.arange(a, b, dtype=np.int64)
        hi_ses = float(np.max(h[idx_all]))
        lo_ses = float(np.min(l[idx_all]))
        cl_ses = float(c[idx_all[-1]])

        atr_d = float(np.mean(atr20)) if len(atr20) >= 15 else np.nan
        if puede_emitir and np.isfinite(atr_d) and atr_d > 0.0:
            rg_vol = 0.75 * atr_d
            buf_px = 0.10 * atr_d

            # Estado estrictamente cronológico dentro de la sesión: primero tramo quieto (01:00-08:00), luego apertura (08:00-16:00)
            quiet_hi, quiet_lo, quiet_n = -np.inf, np.inf, 0
            pre_hi, pre_lo, pre_ok = -np.inf, np.inf, False
            cur_bucket = -1
            b_h = b_l = 0.0
            done_0 = False
            done_buf = False

            def _emit(defn: str, k_bar: int, mk_bar: int, c_bar: float, ld: int, rr: float, p_rg_atr: float) -> None:
                ref = float(c_bar)
                stop_px = max(1e-6, ref - ld * rg_vol) if ld > 0 else (ref - ld * rg_vol)
                obj_px = ref + ld * rr * rg_vol
                if obj_px <= 0.0 and ld < 0:
                    obj_px = max(1e-6, obj_px)
                fin_t = int(t_arr[k_bar]) + max(60, int(LON_FIN_MO - mk_bar) * 60)
                row = {
                    "k": int(k_bar),
                    "lado": int(ld),
                    "ref": ref,
                    "ext": ref,
                    "rg": float(rg_vol),
                    "obj": float(obj_px),
                    "stop": float(stop_px),
                    "fin_t": fin_t,
                    "pre_rg_atr": p_rg_atr,
                    "min_desde_open": float(mk_bar - LON_OPEN_MO),
                }
                for dn in all_defs:
                    row[dn] = (dn == defn)
                filas.append(row)

            for k in idx_all:
                mk = int(mo_lon[k])
                hk, lk, ck = float(h[k]), float(l[k]), float(c[k])
                if LON_QUIET_INI <= mk < LON_OPEN_MO:
                    quiet_hi = max(quiet_hi, hk)
                    quiet_lo = min(quiet_lo, lk)
                    quiet_n += 1
                    continue
                if not pre_ok:
                    if quiet_n >= 30 and LON_OPEN_MO <= mk < LON_FIN_MO:
                        pre_hi, pre_lo, pre_ok = quiet_hi, quiet_lo, True
                    else:
                        continue
                if not (LON_OPEN_MO <= mk < LON_FIN_MO):
                    continue

                bucket = (mk - LON_OPEN_MO) // 15
                rem = (mk - LON_OPEN_MO) % 15
                if bucket != cur_bucket:
                    cur_bucket = bucket
                    b_h, b_l = hk, lk
                else:
                    b_h = max(b_h, hk)
                    b_l = min(b_l, lk)
                if rem != 14:
                    continue

                p_rg_atr = float(max(0.0, pre_hi - pre_lo) / atr_d)
                if not done_0:
                    lado0 = 1 if ck > pre_hi else (-1 if ck < pre_lo else 0)
                    if lado0 != 0:
                        _emit("EUR_BRK_M15_RR15", int(k), mk, ck, lado0, 1.5, p_rg_atr)
                        _emit("EUR_BRK_M15_RR20", int(k), mk, ck, lado0, 2.0, p_rg_atr)
                        _emit("EUR_BRK_CTRL", int(k), mk, ck, -lado0, 1.5, p_rg_atr)
                        done_0 = True
                if not done_buf:
                    ladob = 1 if ck > pre_hi + buf_px else (-1 if ck < pre_lo - buf_px else 0)
                    if ladob != 0:
                        _emit("EUR_BRK_M15_BUF01", int(k), mk, ck, ladob, 1.5, p_rg_atr)
                        done_buf = True
                if done_0 and done_buf:
                    break

        tr = (
            max(hi_ses - lo_ses, abs(hi_ses - prev_close), abs(lo_ses - prev_close))
            if prev_close is not None
            else (hi_ses - lo_ses)
        )
        if np.isfinite(tr) and tr > 0.0:
            atr20.append(tr)
        prev_close = cl_ses

    df = pd.DataFrame(filas)
    for col in cols:
        if col not in df:
            df[col] = False if col in all_defs else np.nan
    for col in all_defs:
        df[col] = df[col].fillna(False).astype(bool)
    if not len(df):
        return pd.DataFrame(columns=cols)
    return (
        df[cols]
        .astype({"k": np.int64, "lado": np.int64, "fin_t": np.int64})
        .sort_values(["k", "lado"] + all_defs, kind="mergesort")
        .reset_index(drop=True)
    )
