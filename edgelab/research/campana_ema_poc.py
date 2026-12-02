"""CAMPANA-EMA-POC (2026-12-02): campana de volumen previa (`POC`, `VAL`, `VAH`) + 2 EMAs + picos sin tocar -> `POC`.

Evalúa en tablas A5 (`DESC <= 2018-12-31`, `REP 2019-01-01..2025-07-31`, `HOLDOUT` sellado) de forma estrictamente causal:
1. Campana de volumen de la sesión previa `d-1` (100 % cerrada al abrir `d`): `POC`, `VAH`, `VAL` (área 70 % de
   volumen en bins de `0,10 * ATR20_D1`).
2. Secuencia sobre velas M5 cerradas:
   - Alejamiento: el precio se aleja `> 0,50 * ATR20_D1` fuera de `[VAL, VAH]`;
   - Acercamiento sin tocar: regresa a `< 0,35 * ATR20_D1` del borde de la campana SIN tocar `[VAL, VAH]`;
   - Picos en retroceso: rebota dejando `>= 2` extremos locales cercanos (`pico_dist_atr <= 0,35` y `pico_dist_rel`);
   - Interacción con pares de EMA (`9/21` y `20/50`) y rebote hacia el `POC`.
3. Compara contra `CAMP_CTRL_SIN_EMA` y filtra características particulares de las EMAs: alineación hacia POC,
   pendiente hacia POC, compresión/separación entre EMAs y distancia relativa de picos.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.research.orb_v2_multiclase import FUENTE_COSTO
from edgelab.research.orb_v3_mecanica import cerrar_velas_m5, iterar_sesiones_causales

NOMBRE = "CAMPANA-EMA-POC"
ACEPTA_SPREAD_ESTIMADO = (
    "docs/research/campana_ema_poc_20261202/PREREGISTRO.md — CL usa spread estimado 1 tick (K33)"
)
EJECUCIONES = [("PRECIOS", "obj", "stop", "fin_t")]
DEFINICIONES = [
    "CAMP_EMA9_21",
    "CAMP_EMA20_50",
    "CAMP_EMA_CRUCE",
]
CONTROLES = ["CAMP_CTRL_SIN_EMA"]
CONTROL = {d: "CAMP_CTRL_SIN_EMA" for d in DEFINICIONES}
FILTROS = {
    "emas_alineadas_poc": ("ema_aligned", "==", 1.0),
    "emas_pendiente_poc": ("ema_slope_poc", "==", 1.0),
    "emas_comprimidas": ("ema_spread_atr", "<=", 0.25),
    "emas_separadas": ("ema_spread_atr", ">=", 0.50),
    "pico_rel_chico": ("pico_dist_rel", "<=", 0.25),
    "rebote_fuerte": ("rebote_atr", ">=", 0.25),
}
PREFLIGHT_PRECIO = (None, 0.25)


def _perfil_volumen_prev(
    h_seg: np.ndarray, l_seg: np.ndarray, c_seg: np.ndarray, v_seg: np.ndarray, atr_d: float
) -> tuple[float, float, float] | None:
    """Calcula `(poc, val, vah)` de una sesión ya cerrada usando bins de `0.10 * ATR20_D1`."""
    if len(c_seg) < 10 or not np.isfinite(atr_d) or atr_d <= 0.0:
        return None
    step = max(0.10 * atr_d, 1e-6)
    lo = float(np.min(l_seg))
    hi = float(np.max(h_seg))
    if hi <= lo:
        return float(c_seg[-1]), float(lo), float(hi)
    n_bins = int(min(max(np.ceil((hi - lo) / step), 3), 500))
    idx = np.clip(((c_seg - lo) / step).astype(np.int64), 0, n_bins - 1)
    vols = np.asarray(v_seg, float)
    pesos = vols if float(np.sum(vols)) > 0.0 else np.ones_like(c_seg, dtype=float)
    hist = np.bincount(idx, weights=pesos, minlength=n_bins)
    tot = float(np.sum(hist))
    if tot <= 0.0:
        return None
    poc_i = int(np.argmax(hist))
    acc = float(hist[poc_i])
    li = ri = poc_i
    objetivo = 0.70 * tot
    while acc < objetivo and (li > 0 or ri < n_bins - 1):
        lv = float(hist[li - 1]) if li > 0 else -1.0
        rv = float(hist[ri + 1]) if ri < n_bins - 1 else -1.0
        if rv >= lv and ri < n_bins - 1:
            ri += 1
            acc += max(rv, 0.0)
        elif li > 0:
            li -= 1
            acc += max(lv, 0.0)
        else:
            break
    poc = lo + (poc_i + 0.5) * step
    val = lo + li * step
    vah = lo + (ri + 1.0) * step
    return float(poc), float(val), float(vah)


def _emas_causales(velas: list[dict], periodos: tuple[int, ...] = (9, 20, 21, 50)) -> dict[int, list[float]]:
    """Calcula EMAs causales sobre los cierres de velas M5 ya cerradas."""
    out: dict[int, list[float]] = {p: [] for p in periodos}
    if not velas:
        return out
    c0 = float(velas[0]["c"])
    vals = {p: c0 for p in periodos}
    for bar in velas:
        c_val = float(bar["c"])
        for p in periodos:
            alpha = 2.0 / (p + 1.0)
            vals[p] = alpha * c_val + (1.0 - alpha) * vals[p]
            out[p].append(vals[p])
    return out


def eventos(ctx: dict) -> pd.DataFrame:
    """Detecta secuencias campana previa -> alejamiento -> acercamiento sin toque -> picos -> EMA -> POC."""
    all_defs = DEFINICIONES + CONTROLES
    rasgos = ["ema_aligned", "ema_slope_poc", "ema_spread_atr", "pico_dist_atr", "pico_dist_rel", "rebote_atr"]
    cols = ["k", "lado", "ref", "ext", "rg", "obj", "stop", "fin_t"] + rasgos + all_defs

    filas: list[dict] = []
    camp_prev: tuple[float, float, float] | None = None

    for s in iterar_sesiones_causales(ctx):
        atr_d = s["atr_d"]
        rel_idx = s["rel_idx"]

        if s["puede_emitir"] and camp_prev is not None and np.isfinite(atr_d) and atr_d > 0.0:
            poc, val, vah = camp_prev
            stop_piso = 0.60 * atr_d
            velas = cerrar_velas_m5(
                rel_idx, s["open_mo"], s["o"], s["h"], s["l"], s["c"], s["v"], s["mo"]
            )
            if len(velas) >= 8:
                emas = _emas_causales(velas)
                st = 0  # 0: inicial, 1: alejado, 2: acercó sin tocar, 3: retroceso con picos
                lado_op = 0  # -1 si encima de VAH (opera hacia abajo a POC), +1 si debajo de VAL
                exc_max = 0.0
                cerca_ext = np.nan
                picos_cerca: list[float] = []
                done_ctrl = False
                done_e9 = False
                done_e20 = False
                done_cr = False

                def _emit(
                    defn: str,
                    bar: dict,
                    lado: int,
                    stop_anchor: float,
                    aligned: float,
                    slope_ok: float,
                    spread_atr: float,
                    p_atr: float,
                    p_rel: float,
                    reb_atr: float,
                ) -> None:
                    ref = float(bar["c"])
                    rg_pos = max(abs(ref - stop_anchor), stop_piso)
                    stop_px = max(1e-6, ref - lado * rg_pos) if lado > 0 else (ref - lado * rg_pos)
                    # Objetivo es el POC de la campana previa (siempre del lado de lado_op)
                    if (lado > 0 and poc > ref) or (lado < 0 and poc < ref):
                        obj_px = max(1e-6, poc) if lado < 0 else poc
                    else:
                        obj_px = ref + lado * 1.5 * rg_pos
                    fin_t = int(s["t_arr"][bar["k"]]) + int(s["fin_mo"] - bar["mo"]) * 60
                    row = {
                        "k": int(bar["k"]),
                        "lado": int(lado),
                        "ref": ref,
                        "ext": float(stop_anchor),
                        "rg": float(rg_pos),
                        "obj": float(obj_px),
                        "stop": float(stop_px),
                        "fin_t": fin_t,
                        "ema_aligned": float(aligned),
                        "ema_slope_poc": float(slope_ok),
                        "ema_spread_atr": float(spread_atr),
                        "pico_dist_atr": float(p_atr),
                        "pico_dist_rel": float(p_rel),
                        "rebote_atr": float(reb_atr),
                    }
                    for dn in all_defs:
                        row[dn] = (dn == defn)
                    filas.append(row)

                for i, bar in enumerate(velas):
                    if bar["mo"] > s["ent_end"]:
                        break
                    c_i, h_i, l_i = float(bar["c"]), float(bar["h"]), float(bar["l"])

                    # Reinicia si toca el área de valor `[VAL, VAH]` (ya tocó la campana)
                    if val <= h_i and l_i <= vah:
                        if st >= 1:
                            st = 0
                            lado_op = 0
                            exc_max = 0.0
                            picos_cerca = []
                        continue

                    # Picos locales M5 confirmados al cierre de `i` (pivote en `i-1`)
                    if i >= 2:
                        pm1, p0, p2 = velas[i - 2], velas[i - 1], bar
                        if st >= 2:
                            if lado_op < 0 and p0["l"] <= pm1["l"] and p0["l"] <= p2["l"]:
                                picos_cerca.append(float(p0["l"]))
                            elif lado_op > 0 and p0["h"] >= pm1["h"] and p0["h"] >= p2["h"]:
                                picos_cerca.append(float(p0["h"]))

                    if st == 0:
                        if c_i > vah + 0.50 * atr_d:
                            st = 1
                            lado_op = -1
                            exc_max = (c_i - vah) / atr_d
                        elif c_i < val - 0.50 * atr_d:
                            st = 1
                            lado_op = 1
                            exc_max = (val - c_i) / atr_d
                        continue

                    edge = vah if lado_op < 0 else val
                    dist_edge = ((l_i - vah) if lado_op < 0 else (val - h_i)) / atr_d
                    if st == 1:
                        exc_max = max(exc_max, ((h_i - vah) if lado_op < 0 else (val - l_i)) / atr_d)
                        if 0.0 < dist_edge <= 0.35:
                            st = 2
                            cerca_ext = l_i if lado_op < 0 else h_i
                            picos_cerca = [cerca_ext]
                        continue

                    if st == 2:
                        if len(picos_cerca) >= 2:
                            p_span = max(picos_cerca) - min(picos_cerca)
                            p_atr = p_span / atr_d
                            p_rel = p_atr / max(exc_max, 0.25)
                            if p_atr <= 0.35 and (
                                (lado_op < 0 and c_i > cerca_ext + 0.15 * atr_d)
                                or (lado_op > 0 and c_i < cerca_ext - 0.15 * atr_d)
                            ):
                                st = 3
                        continue

                    if st == 3:
                        # Ya hay acercamiento sin tocar + picos en retroceso; mide interacción EMA y rebote hacia POC
                        e9, e21 = emas[9][i], emas[21][i]
                        e20, e50 = emas[20][i], emas[50][i]
                        p_atr = (max(picos_cerca) - min(picos_cerca)) / atr_d if picos_cerca else 0.0
                        p_rel = p_atr / max(exc_max, 0.25)
                        reb_atr = (
                            max(0.0, (max(picos_cerca) - c_i) / atr_d)
                            if lado_op < 0
                            else max(0.0, (c_i - min(picos_cerca)) / atr_d)
                        )
                        stop_anchor = (
                            max(c_i + stop_piso, max(picos_cerca))
                            if lado_op < 0
                            else min(c_i - stop_piso, min(picos_cerca))
                        )

                        al_9 = 1.0 if ((lado_op < 0 and e9 < e21) or (lado_op > 0 and e9 > e21)) else 0.0
                        al_20 = 1.0 if ((lado_op < 0 and e20 < e50) or (lado_op > 0 and e20 > e50)) else 0.0
                        slp_9 = (
                            1.0
                            if i >= 2
                            and ((lado_op < 0 and e9 < emas[9][i - 2]) or (lado_op > 0 and e9 > emas[9][i - 2]))
                            else 0.0
                        )
                        slp_20 = (
                            1.0
                            if i >= 2
                            and ((lado_op < 0 and e20 < emas[20][i - 2]) or (lado_op > 0 and e20 > emas[20][i - 2]))
                            else 0.0
                        )
                        spr9 = abs(e9 - e21) / atr_d
                        spr20 = abs(e20 - e50) / atr_d

                        if not done_ctrl:
                            _emit("CAMP_CTRL_SIN_EMA", bar, lado_op, stop_anchor, al_9, slp_9, spr9, p_atr, p_rel, reb_atr)
                            done_ctrl = True

                        toca_9 = (l_i <= e9 <= h_i) or (l_i <= e21 <= h_i)
                        toca_20 = (l_i <= e20 <= h_i) or (l_i <= e50 <= h_i)
                        hacia_poc = (lado_op < 0 and c_i < bar["o"]) or (lado_op > 0 and c_i > bar["o"])

                        if toca_9 and hacia_poc and reb_atr >= 0.15 and not done_e9:
                            _emit("CAMP_EMA9_21", bar, lado_op, stop_anchor, al_9, slp_9, spr9, p_atr, p_rel, reb_atr)
                            done_e9 = True
                        if toca_20 and hacia_poc and reb_atr >= 0.15 and not done_e20:
                            _emit("CAMP_EMA20_50", bar, lado_op, stop_anchor, al_20, slp_20, spr20, p_atr, p_rel, reb_atr)
                            done_e20 = True
                        if (al_9 == 1.0 or al_20 == 1.0) and hacia_poc and reb_atr >= 0.20 and not done_cr:
                            _emit("CAMP_EMA_CRUCE", bar, lado_op, stop_anchor, 1.0, max(slp_9, slp_20), min(spr9, spr20), p_atr, p_rel, reb_atr)
                            done_cr = True

        # Actualiza campana de volumen estrictamente con la sesión YA terminada para la sesión siguiente
        if np.isfinite(atr_d) and atr_d > 0.0:
            camp_prev = _perfil_volumen_prev(
                s["h"][rel_idx], s["l"][rel_idx], s["c"][rel_idx], s["v"][rel_idx], atr_d
            )
        else:
            # En los primeros 15 días de calentamiento de ATR, aún permite perfil usando rango de sesión
            r_ses = float(np.max(s["h"][rel_idx]) - np.min(s["l"][rel_idx]))
            if r_ses > 0.0:
                camp_prev = _perfil_volumen_prev(
                    s["h"][rel_idx], s["l"][rel_idx], s["c"][rel_idx], s["v"][rel_idx], r_ses
                )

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
