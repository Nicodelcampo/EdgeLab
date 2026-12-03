"""IMP-ESF-PICOS (2026-12-02): asimetría de esfuerzo interno (recorrido, volumen, velas) y picos como objetivo.

Evalúa en tablas A5 (`DESC <= 2018-12-31`, `REP 2019-01-01..2025-07-31`, `HOLDOUT` sellado) sobre velas M5 cerradas:
1. Impulso previo `L1` (`>= 0,50 * ATR20_D1`) y retroceso/reversión posterior `L2` (`>= 0,25 * ATR20_D1`), midiendo
   de forma estrictamente causal:
   - `path_ratio = recorrido_interno(L2) / recorrido_interno(L1)` donde `recorrido_interno = sum(H - L)` de las velas;
   - `vol_ratio = volumen(L2) / volumen(L1)`;
   - `bar_ratio = velas(L2) / velas(L1)`.
2. Hipótesis directa (`REV_ESF_ALTO_CONT` vs `_FADE`): cuando el retroceso `L2` emplea mucho más esfuerzo interno
   (`>= 1,5x` recorrido, volumen o velas) que `L1`, ¿predice dirección posterior?
3. Hipótesis inversa (`IMP_ESF_ALTO_CONT` vs `_REV`): cuando el primer impulso `L1` tuvo el mayor esfuerzo y `L2`
   retrocede con poco recorrido interno (`path_ratio <= 0,65`), ¿continúa o revierte?
4. Picos previos confirmados como objetivo (`PICOS_TGT_ESF_ALTO` vs `PICOS_CTRL`): cuando `L1` parte tras una
   serie de `>= 2` picos confirmados cercanos (`<= 0,35 ATR20`), ¿hay alguna distancia `dist_picos_atr` recorrida
   en `L2` con mayor esfuerzo interno/volumen que llegue más frecuentemente al objetivo de picos?
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.research.orb_v2_multiclase import FUENTE_COSTO
from edgelab.research.orb_v3_mecanica import cerrar_velas_m5, iterar_sesiones_causales

NOMBRE = "IMP-ESF-PICOS"
ACEPTA_SPREAD_ESTIMADO = (
    "docs/research/impulso_esfuerzo_picos_20261202/PREREGISTRO.md — CL usa spread estimado 1 tick (K33)"
)
EJECUCIONES = [("PRECIOS", "obj", "stop", "fin_t")]
DEFINICIONES = [
    "REV_ESF_ALTO_CONT",
    "REV_ESF_ALTO_FADE",
    "IMP_ESF_ALTO_CONT",
    "IMP_ESF_ALTO_REV",
    "PICOS_TGT_ESF_ALTO",
]
CONTROLES = ["PICOS_CTRL"]
CONTROL = {
    "PICOS_TGT_ESF_ALTO": "PICOS_CTRL",
    "REV_ESF_ALTO_CONT": "REV_ESF_ALTO_FADE",
    "IMP_ESF_ALTO_CONT": "IMP_ESF_ALTO_REV",
}
FILTROS = {
    "path_alto": ("path_ratio", ">=", 1.5),
    "path_bajo": ("path_ratio", "<=", 0.65),
    "vol_alto": ("vol_ratio", ">=", 1.5),
    "velas_altas": ("bar_ratio", ">=", 1.5),
    "dist_lejos": ("dist_picos_atr", ">=", 1.5),
    "dist_media": ("dist_picos_atr", ">=", 0.8),
}
PREFLIGHT_PRECIO = (None, 0.25)


def _hay_cluster_picos(niveles: list[float], ref_px: float, atr_d: float) -> tuple[bool, float]:
    """Detecta >= 2 extremos previos confirmados cerca del origen `ref_px`."""
    cercanos = [p for p in niveles if abs(p - ref_px) <= 0.35 * atr_d]
    if len(cercanos) >= 2:
        return True, float(np.median(cercanos))
    return False, float(ref_px)


def eventos(ctx: dict) -> pd.DataFrame:
    """Detecta pares impulso/reversión (L1/L2) y picos confirmados en orden estrictamente causal."""
    all_defs = DEFINICIONES + CONTROLES
    rasgos = ["path_ratio", "vol_ratio", "bar_ratio", "dist_picos_atr", "tiene_picos_prev"]
    cols = ["k", "lado", "ref", "ext", "rg", "obj", "stop", "fin_t"] + rasgos + all_defs

    filas: list[dict] = []

    for s in iterar_sesiones_causales(ctx):
        if not s["puede_emitir"] or not np.isfinite(s["atr_d"]) or s["atr_d"] <= 0.0:
            continue
        atr_d = s["atr_d"]
        stop_piso = 0.60 * atr_d
        umbral_rev = 0.25 * atr_d
        velas = cerrar_velas_m5(
            s["rel_idx"], s["open_mo"], s["o"], s["h"], s["l"], s["c"], s["v"], s["mo"]
        )
        if len(velas) < 6:
            continue

        # Estado de tramos online (causal) dentro de la sesión
        swing_dir = 0
        start_px = velas[0]["o"]
        ext_px = velas[0]["c"]
        ext_bar_idx = 0
        leg_bars: list[dict] = []
        l1_prev: dict | None = None
        peaks: list[float] = []
        troughs: list[float] = []
        triggered_legs: set[int] = set()

        def _stats(bs: list[dict]) -> tuple[float, float, int]:
            path = float(sum(max(b["h"] - b["l"], 0.0) for b in bs))
            vol = float(sum(max(b["v"], 0.0) for b in bs))
            return max(path, 1e-12), vol, max(len(bs), 1)

        def _emit(
            defn: str,
            bar: dict,
            lado: int,
            obj_px: float,
            stop_anchor: float,
            pr: float,
            vr: float,
            br: float,
            dp: float,
            tp: float,
        ) -> None:
            ref = float(bar["c"])
            rg_pos = max(abs(ref - stop_anchor), stop_piso)
            stop_px = max(1e-6, ref - lado * rg_pos) if lado > 0 else (ref - lado * rg_pos)
            # Garantiza coherencia de dirección y distancia en PRECIOS
            if lado > 0 and obj_px <= ref:
                obj_use = ref + 2.0 * rg_pos
            elif lado < 0 and obj_px >= ref:
                obj_use = max(1e-6, ref - 2.0 * rg_pos)
            else:
                obj_use = max(1e-6, float(obj_px)) if lado < 0 else float(obj_px)
            fin_t = int(s["t_arr"][bar["k"]]) + int(s["fin_mo"] - bar["mo"]) * 60
            row = {
                "k": int(bar["k"]),
                "lado": int(lado),
                "ref": ref,
                "ext": float(stop_anchor),
                "rg": float(rg_pos),
                "obj": float(obj_use),
                "stop": float(stop_px),
                "fin_t": fin_t,
                "path_ratio": float(pr),
                "vol_ratio": float(vr),
                "bar_ratio": float(br),
                "dist_picos_atr": float(dp),
                "tiene_picos_prev": float(tp),
            }
            for dn in all_defs:
                row[dn] = (dn == defn)
            filas.append(row)

        for idx, bar in enumerate(velas):
            if bar["mo"] > s["ent_end"]:
                break
            leg_bars.append(bar)
            if swing_dir == 0:
                if bar["c"] - start_px >= umbral_rev:
                    swing_dir = 1
                    ext_px = bar["h"]
                    ext_bar_idx = idx
                elif start_px - bar["c"] >= umbral_rev:
                    swing_dir = -1
                    ext_px = bar["l"]
                    ext_bar_idx = idx
                continue

            if swing_dir > 0:
                if bar["h"] > ext_px:
                    ext_px = bar["h"]
                    ext_bar_idx = idx
                ret = ext_px - bar["c"]
            else:
                if bar["l"] < ext_px:
                    ext_px = bar["l"]
                    ext_bar_idx = idx
                ret = bar["c"] - ext_px

            # Retroceso vivo en curso `L2` respecto al último tramo `L1` previo (o contra la pierna activa)
            l1_cand = None
            if l1_prev is not None and swing_dir == -l1_prev["dir"]:
                l1_cand = l1_prev
                l2_bs = leg_bars
                l2_size = abs(bar["c"] - start_px)
                l2_dir = swing_dir
                stop_anchor = ext_px
            elif abs(ext_px - start_px) >= 0.50 * atr_d and ret >= 0.25 * atr_d:
                # L1 está terminando en ext_bar_idx; evaluar cuando L2 ya avanzó >= 0.25 ATR
                n_in_leg = idx - ext_bar_idx
                if n_in_leg >= 1:
                    split_pos = max(1, len(leg_bars) - n_in_leg)
                    l1_bs = leg_bars[:split_pos]
                    l2_bs = leg_bars[split_pos:]
                    p1, v1, b1 = _stats(l1_bs)
                    l1_cand = {
                        "id": ext_bar_idx,
                        "dir": swing_dir,
                        "start_px": start_px,
                        "ext_px": ext_px,
                        "size": abs(ext_px - start_px),
                        "path": p1,
                        "vol": v1,
                        "bars": b1,
                    }
                    l2_size = ret
                    l2_dir = -swing_dir
                    stop_anchor = ext_px

            if l1_cand is not None and l1_cand["id"] not in triggered_legs:
                if 0.25 * atr_d <= l2_size <= 0.95 * l1_cand["size"] and len(l2_bs) >= 1:
                    p2, v2, b2 = _stats(l2_bs)
                    pr = p2 / l1_cand["path"]
                    vr = (v2 / l1_cand["vol"]) if l1_cand["vol"] > 0.0 else 1.0
                    br = b2 / l1_cand["bars"]

                    buf = peaks if l1_cand["dir"] > 0 else troughs
                    ok_picos, lvl_picos = _hay_cluster_picos(buf, l1_cand["start_px"], atr_d)
                    tp_val = 1.0 if ok_picos else 0.0
                    dp_val = abs(l1_cand["ext_px"] - lvl_picos) / atr_d

                    # Pregunta 1: retroceso L2 con esfuerzo >= 1.5x (recorrido, volumen o velas)
                    esf_rev_alto = (pr >= 1.5) or (vr >= 1.5) or (br >= 1.5)
                    if esf_rev_alto:
                        _emit(
                            "REV_ESF_ALTO_CONT",
                            bar,
                            l2_dir,
                            bar["c"] + l2_dir * 2.0 * max(l1_cand["size"], stop_piso),
                            stop_anchor,
                            pr,
                            vr,
                            br,
                            dp_val,
                            tp_val,
                        )
                        _emit(
                            "REV_ESF_ALTO_FADE",
                            bar,
                            l1_cand["dir"],
                            bar["c"] + l1_cand["dir"] * 2.0 * max(l1_cand["size"], stop_piso),
                            bar["c"] - l1_cand["dir"] * stop_piso,
                            pr,
                            vr,
                            br,
                            dp_val,
                            tp_val,
                        )

                    # Pregunta 2 (inversa): impulso L1 alto esfuerzo y retroceso L2 bajo recorrido interno (<= 0.65)
                    if pr <= 0.65:
                        _emit(
                            "IMP_ESF_ALTO_CONT",
                            bar,
                            l1_cand["dir"],
                            bar["c"] + l1_cand["dir"] * 2.0 * max(l1_cand["size"], stop_piso),
                            bar["c"] - l1_cand["dir"] * stop_piso,
                            pr,
                            vr,
                            br,
                            dp_val,
                            tp_val,
                        )
                        _emit(
                            "IMP_ESF_ALTO_REV",
                            bar,
                            l2_dir,
                            bar["c"] + l2_dir * 2.0 * max(l1_cand["size"], stop_piso),
                            stop_anchor,
                            pr,
                            vr,
                            br,
                            dp_val,
                            tp_val,
                        )

                    # Pregunta 3: picos previos como target
                    if ok_picos:
                        _emit(
                            "PICOS_CTRL",
                            bar,
                            l2_dir,
                            lvl_picos,
                            stop_anchor,
                            pr,
                            vr,
                            br,
                            dp_val,
                            tp_val,
                        )
                        if esf_rev_alto:
                            _emit(
                                "PICOS_TGT_ESF_ALTO",
                                bar,
                                l2_dir,
                                lvl_picos,
                                stop_anchor,
                                pr,
                                vr,
                                br,
                                dp_val,
                                tp_val,
                            )

                    triggered_legs.add(l1_cand["id"])

            # Confirmación formal del fin de tramo cuando el retroceso supera umbral_rev
            if ret >= umbral_rev and ext_bar_idx < idx:
                n_tail = idx - ext_bar_idx
                split_pos = max(1, len(leg_bars) - n_tail)
                comp_bars = leg_bars[:split_pos]
                p_c, v_c, b_c = _stats(comp_bars)
                if abs(ext_px - start_px) >= 0.50 * atr_d:
                    l1_prev = {
                        "id": ext_bar_idx,
                        "dir": swing_dir,
                        "start_px": start_px,
                        "ext_px": ext_px,
                        "size": abs(ext_px - start_px),
                        "path": p_c,
                        "vol": v_c,
                        "bars": b_c,
                    }
                if swing_dir > 0:
                    peaks.append(ext_px)
                else:
                    troughs.append(ext_px)
                swing_dir = -swing_dir
                start_px = ext_px
                ext_px = bar["h"] if swing_dir > 0 else bar["l"]
                ext_bar_idx = idx
                leg_bars = leg_bars[split_pos:]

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
