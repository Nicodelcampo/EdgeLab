"""ORB-30M-RR1 (2026-12-02): ORB 30m NY Open, vela M5 con cuerpo fuera, SL opuesto vs 125 % y RR 1:1.

Evalúa en tablas A5 (`DESC <= 2018-12-31`, `REP 2019-01-01..2025-07-31`, `HOLDOUT` sellado):
1. Rango inicial de 30 minutos tras la apertura regular de Nueva York (`09:30–10:00 America/New_York`),
   usando `minuto_ny` (`tz_convert("America/New_York")`, adaptación automática de cambio de horario DST).
2. Ruptura por primera vela M5 cerrada (`10:00+ NY`) con cierre **y cuerpo** del lado externo:
   - Long: `Close > OR30_High` y `Close > Open`
   - Short: `Close < OR30_Low` y `Close < Open`
3. Comparación de stop estructural y target exacto `1:1` (tamaño de contrato normalizado a riesgo constante en R):
   - `OR30_SL100_RR1`: SL en el extremo opuesto del rango 30m (`OR30_Low` / `OR30_High`), target `1:1` (`rg = |ref - stop|`).
   - `OR30_SL125_RR1`: SL un `25 %` del rango más allá del extremo opuesto (`or_lo - 0.25*or_rg` / `or_hi + 0.25*or_rg`),
     target `1:1` (`rg = |ref - stop|`).
   - `OR30_CTRL_OPUESTO`: control pareado en dirección contraria en la misma vela y con el mismo riesgo.
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

from edgelab.research.ib_madonna import minuto_ny
from edgelab.research.orb_v2_multiclase import FUENTE_COSTO
from edgelab.research.orb_v3_mecanica import cerrar_velas_m5, iterar_sesiones_causales

NOMBRE = "ORB-30M-RR1"
ACEPTA_SPREAD_ESTIMADO = (
    "docs/research/orb_30m_rr1_20261202/PREREGISTRO.md — CL usa spread estimado 1 tick (K33)"
)
EJECUCIONES = [("PRECIOS", "obj", "stop", "fin_t")]
DEFINICIONES = [
    "OR30_SL100_RR1",
    "OR30_SL125_RR1",
]
CONTROLES = ["OR30_CTRL_OPUESTO"]
CONTROL = {
    "OR30_SL100_RR1": "OR30_CTRL_OPUESTO",
    "OR30_SL125_RR1": "OR30_CTRL_OPUESTO",
}
FILTROS = {
    "rango_chico": ("or_rg_atr", "<=", 0.40),
    "rango_medio": ("or_rg_atr", ">=", 0.40),
    "rango_grande": ("or_rg_atr", ">=", 0.75),
    "cuerpo_fuerte": ("cuerpo_pct", ">=", 0.60),
}
PREFLIGHT_PRECIO = (None, 0.25)

NY_OPEN_MO = 570   # 09:30 NY
NY_OR30_END = 599  # cierre del último minuto de 09:30–10:00 NY
NY_ENT_END = 930   # 15:30 NY
NY_FIN_MO = 955    # 15:55 NY


def eventos(ctx: dict) -> pd.DataFrame:
    """Genera eventos ORB 30m NY Open con vela M5 de cuerpo externo y SL 100%/125% RR 1:1."""
    all_defs = DEFINICIONES + CONTROLES
    rasgos = ["or_rg_atr", "cuerpo_pct"]
    cols = ["k", "lado", "ref", "ext", "rg", "obj", "stop", "fin_t"] + rasgos + all_defs

    filas: list[dict] = []

    for s in iterar_sesiones_causales(ctx):
        if not s["puede_emitir"] or not np.isfinite(s["atr_d"]) or s["atr_d"] <= 0.0:
            continue
        atr_d = s["atr_d"]
        o, h, l, c, v, mo, t_arr = s["o"], s["h"], s["l"], s["c"], s["v"], s["mo"], s["t_arr"]

        # Filtra velas dentro de la sesión regular/extendida desde 09:30 NY (DST-aware vía minuto_ny)
        rel_ny = s["rel_idx"][mo[s["rel_idx"]] >= NY_OPEN_MO]
        if not len(rel_ny):
            continue
        velas_m5 = cerrar_velas_m5(rel_ny, NY_OPEN_MO, o, h, l, c, v, mo)
        if not velas_m5:
            continue

        or_hi = -np.inf
        or_lo = np.inf
        or_ok = False
        done_dia = False

        for bar in velas_m5:
            mk = bar["mo"]
            if mk <= NY_OR30_END:
                or_hi = max(or_hi, bar["h"])
                or_lo = min(or_lo, bar["l"])
                if mk == NY_OR30_END:
                    or_ok = True
                continue
            if not or_ok or done_dia or mk > NY_ENT_END:
                continue

            or_rg = float(or_hi - or_lo)
            if not np.isfinite(or_rg) or or_rg <= 0.0:
                continue

            # Vela de 5m cerrada con cuerpo del lado externo del rango 30m
            lado = 0
            if bar["c"] > or_hi and bar["c"] > bar["o"]:
                lado = 1
            elif bar["c"] < or_lo and bar["c"] < bar["o"]:
                lado = -1
            if lado == 0:
                continue

            ref = float(bar["c"])
            vrng = max(float(bar["h"] - bar["l"]), 1e-12)
            cuerpo_pct = float(abs(bar["c"] - bar["o"]) / vrng)
            or_rg_atr = float(or_rg / atr_d)
            fin_t = int(t_arr[bar["k"]]) + max(60, int(NY_FIN_MO - mk) * 60)

            def _emit(defn: str, ld: int, stop_px: float) -> None:
                stop_use = max(1e-6, float(stop_px)) if ld > 0 else float(stop_px)
                rg_pos = abs(ref - stop_use)
                if not (np.isfinite(rg_pos) and rg_pos > 0.0):
                    return
                obj_px = ref + ld * rg_pos  # RR exacto 1:1
                if obj_px <= 0.0 and ld < 0:
                    obj_px = max(1e-6, obj_px)
                row = {
                    "k": int(bar["k"]),
                    "lado": int(ld),
                    "ref": ref,
                    "ext": ref,
                    "rg": float(rg_pos),
                    "obj": float(obj_px),
                    "stop": float(stop_use),
                    "fin_t": fin_t,
                    "or_rg_atr": or_rg_atr,
                    "cuerpo_pct": cuerpo_pct,
                }
                for dn in all_defs:
                    row[dn] = (dn == defn)
                filas.append(row)

            sl100 = or_lo if lado > 0 else or_hi
            sl125 = (or_lo - 0.25 * or_rg) if lado > 0 else (or_hi + 0.25 * or_rg)

            _emit("OR30_SL100_RR1", lado, sl100)
            _emit("OR30_SL125_RR1", lado, sl125)
            _emit("OR30_CTRL_OPUESTO", -lado, ref + lado * abs(ref - sl100))
            done_dia = True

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
