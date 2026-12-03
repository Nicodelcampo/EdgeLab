"""ORB-V3-MEC (2026-12-02): mecánica de ruptura ORB, día anterior, velas/mechas, retrocesos y consolidación.

Evalúa en tablas A5 (`DESC <= 2018-12-31`, `REP 2019-01-01..2025-07-31`, `HOLDOUT` sellado) las preguntas de
diseño ORB solicitadas sobre futuros multi-clase (`NQ, ES, GC, CL, 6E`):
1. Temporalidad del rango inicial (`OR5`, `OR15`, `OR30`) y vela de ruptura cerrada (`M1`, `M5`).
2. Tipos de día anterior (`d-1` estrictamente causal al cierre): tendencia (`body_ratio >= 0,60`), rango
   (`<= 0,30`), `inside day`, compresión (`<= 0,75 ATR20`), expansión (`>= 1,25 ATR20`), cierre extremo.
3. Geometría de la vela de ruptura: tamaño en `ATR20_D1` (`vela_atr`) y % de mecha contraria (`mecha_contra_pct`).
4. Mecánica de entrada post-ruptura:
   - `RETRO`: pullback causal `>= 35 %` del impulso de ruptura, con timeout `<= 45 min` y cancelamiento si se
     extiende `> 0,75 ATR20` antes de retroceder.
   - `CONSOL`: `>= 3` velas cerradas M5 en rango `< 0,35 ATR20` y distancia `< 0,60 ATR20` del OR dentro de
     `<= 60 min`, entrando sólo si rompe a favor de la primera ruptura.
   - `OR_MEZCLA_DIA`: mezcla por régimen `d-1` (día previo rango/compresión/inside -> consolidación o ruptura
     directa; día previo tendencia/expansión -> retroceso controlado).
5. Piso estructural `rg >= 0,65 * ATR20_D1`, salida al cierre nativo de sesión (`fin_t`) y VWAP vía `rasgos_comunes`.
"""
from __future__ import annotations

import os
from collections import deque

import numpy as np
import pandas as pd

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque
from edgelab.research.ib_madonna import minuto_ny
from edgelab.research.orb_v2_multiclase import FUENTE_COSTO, _perfil_fuente

NOMBRE = "ORB-V3-MEC"
ACEPTA_SPREAD_ESTIMADO = (
    "docs/research/orb_v3_mecanica_20261202/PREREGISTRO.md — CL usa spread estimado 1 tick (K33)"
)
EJECUCIONES = [("PRECIOS", "obj", "stop", "fin_t")]
DEFINICIONES = [
    "OR5_M1_DIR",
    "OR15_M5_DIR",
    "OR30_M5_DIR",
    "OR15_RETRO",
    "OR30_RETRO",
    "OR15_CONSOL",
    "OR30_CONSOL",
    "OR_MEZCLA_DIA",
]
CONTROLES = ["ORB_CTRL"]
CONTROL = {d: "ORB_CTRL" for d in DEFINICIONES}

FILTROS = {
    "prev_trend": ("prev_body_ratio", ">=", 0.60),
    "prev_range": ("prev_body_ratio", "<=", 0.30),
    "prev_inside": ("prev_inside", "==", 1.0),
    "prev_compresion": ("prev_rng_atr", "<=", 0.75),
    "prev_expansion": ("prev_rng_atr", ">=", 1.25),
    "prev_cierre_ext": ("prev_cierre_ext", "==", 1.0),
    "vela_grande": ("vela_atr", ">=", 0.15),
    "mecha_chica": ("mecha_contra_pct", "<=", 0.25),
    "mecha_grande": ("mecha_contra_pct", ">=", 0.40),
}
PREFLIGHT_PRECIO = (None, 0.25)


def iterar_sesiones_causales(
    ctx: dict,
):
    """Genera `(s_val, puede_emitir, rel_idx, open_mo, ent_end, fin_mo, atr_d, prev_meta)` por sesión.

    Toda variable diaria (`atr_d`, rasgos `d-1`) se actualiza exclusivamente tras terminar cada sesión.
    """
    o = np.asarray(ctx["o"], float)
    h = np.asarray(ctx["h"], float)
    l = np.asarray(ctx["l"], float)
    c = np.asarray(ctx["c"], float)
    v = np.asarray(ctx.get("v", np.ones_like(c)), float)
    ses = np.asarray(ctx["ses"], np.int64)
    t_arr = np.asarray(ctx["t"], np.int64)
    if len(ses) == 0:
        return

    mo = minuto_ny(t_arr)
    fuente = str(ctx.get("fuente") or os.environ.get("FUENTE", "") or "")
    open_mo, _, _, ent_end, fin_mo, ses_hi = _perfil_fuente(fuente, c)

    a5_modo = os.environ.get("A5_MODO", "").upper()
    permitir_ho = a5_modo in ("HOLDOUT", "COMPLETO")

    cambios = np.flatnonzero(ses[1:] != ses[:-1]) + 1
    inicios = np.concatenate(([0], cambios))
    fines = np.concatenate((cambios, [len(ses)]))

    atr20 = deque(maxlen=20)
    prev_close: float | None = None
    prev_hi: float | None = None
    prev_lo: float | None = None
    prev_open: float | None = None
    prev2_hi: float | None = None
    prev2_lo: float | None = None

    for s_idx in range(len(inicios)):
        a = int(inicios[s_idx])
        b = int(fines[s_idx])
        s_val = int(ses[a])
        en_holdout = (s_val > 19000101) and (s_val >= HOLDOUT_PRIMERA_SESION_INT)
        puede_emitir = (not en_holdout) or permitir_ho
        if s_val > 19000101 and not permitir_ho and a5_bloque(s_val) == "HOLDOUT":
            puede_emitir = False

        mo_s = mo[a:b]
        in_ses = (mo_s >= open_mo) & (mo_s < ses_hi)
        if not np.any(in_ses):
            continue

        rel_idx = np.flatnonzero(in_ses) + a
        open_px = float(o[rel_idx[0]])
        hi_ses = float(np.max(h[rel_idx]))
        lo_ses = float(np.min(l[rel_idx]))
        cl_ses = float(c[rel_idx[-1]])

        atr_d = float(np.mean(atr20)) if len(atr20) >= 15 else np.nan
        prev_meta = None
        if (
            np.isfinite(atr_d)
            and atr_d > 0.0
            and prev_close is not None
            and prev_hi is not None
            and prev_lo is not None
            and prev_open is not None
        ):
            rng1 = max(prev_hi - prev_lo, 1e-12)
            body_ratio = abs(prev_close - prev_open) / rng1
            close_pos = (prev_close - prev_lo) / rng1
            inside = (
                1.0
                if (prev2_hi is not None and prev2_lo is not None and prev_hi < prev2_hi and prev_lo > prev2_lo)
                else 0.0
            )
            prev_meta = {
                "prev_body_ratio": float(body_ratio),
                "prev_inside": float(inside),
                "prev_rng_atr": float(rng1 / atr_d),
                "prev_cierre_ext": 1.0 if (close_pos <= 0.25 or close_pos >= 0.75) else 0.0,
                "prev_close": float(prev_close),
            }

        yield {
            "ses_val": s_val,
            "puede_emitir": puede_emitir,
            "rel_idx": rel_idx,
            "open_mo": open_mo,
            "ent_end": ent_end,
            "fin_mo": fin_mo,
            "atr_d": atr_d,
            "prev_meta": prev_meta,
            "o": o,
            "h": h,
            "l": l,
            "c": c,
            "v": v,
            "mo": mo,
            "t_arr": t_arr,
        }

        tr = (
            max(hi_ses - lo_ses, abs(hi_ses - prev_close), abs(lo_ses - prev_close))
            if prev_close is not None
            else (hi_ses - lo_ses)
        )
        if np.isfinite(tr) and tr > 0.0:
            atr20.append(tr)
        prev2_hi, prev2_lo = prev_hi, prev_lo
        prev_hi, prev_lo, prev_open, prev_close = hi_ses, lo_ses, open_px, cl_ses


def cerrar_velas_m5(
    rel_idx: np.ndarray,
    open_mo: int,
    o: np.ndarray,
    h: np.ndarray,
    l: np.ndarray,
    c: np.ndarray,
    v: np.ndarray,
    mo: np.ndarray,
) -> list[dict]:
    """Construye velas M5 cerradas en orden causal: sólo se emite al minuto 4 del bloque."""
    velas: list[dict] = []
    cur_bucket = -1
    b_o = b_h = b_l = b_v = 0.0
    for k in rel_idx:
        mk = int(mo[k])
        bucket = (mk - open_mo) // 5
        rem = (mk - open_mo) % 5
        hk, lk, ck, vk = float(h[k]), float(l[k]), float(c[k]), float(v[k])
        if bucket != cur_bucket:
            cur_bucket = bucket
            b_o = float(o[k])
            b_h = hk
            b_l = lk
            b_v = vk
        else:
            if hk > b_h:
                b_h = hk
            if lk < b_l:
                b_l = lk
            b_v += vk
        if rem == 4:
            velas.append(
                {
                    "k": int(k),
                    "mo": mk,
                    "o": b_o,
                    "h": b_h,
                    "l": b_l,
                    "c": ck,
                    "v": b_v,
                }
            )
    return velas


def _mecha_contra(o_v: float, h_v: float, l_v: float, c_v: float, lado: int) -> float:
    rng = max(h_v - l_v, 1e-12)
    if lado > 0:
        mecha = max(0.0, min(o_v, c_v) - l_v)
    else:
        mecha = max(0.0, h_v - max(o_v, c_v))
    return float(mecha / rng)


def eventos(ctx: dict) -> pd.DataFrame:
    """Genera eventos ORB-V3-MEC con temporalidad de rango/vela, día previo, retrocesos y consolidación."""
    all_defs = DEFINICIONES + CONTROLES
    rasgo_cols = ["prev_body_ratio", "prev_inside", "prev_rng_atr", "prev_cierre_ext", "vela_atr", "mecha_contra_pct"]
    cols = ["k", "lado", "ref", "ext", "rg", "obj", "stop", "fin_t"] + rasgo_cols + all_defs

    filas: list[dict] = []

    for s in iterar_sesiones_causales(ctx):
        if not s["puede_emitir"] or s["prev_meta"] is None:
            continue
        atr_d = s["atr_d"]
        stop_piso = 0.65 * atr_d
        rel_idx = s["rel_idx"]
        open_mo = s["open_mo"]
        ent_end = s["ent_end"]
        fin_mo = s["fin_mo"]
        o, h, l, c, v, mo, t_arr = s["o"], s["h"], s["l"], s["c"], s["v"], s["mo"], s["t_arr"]
        pm = s["prev_meta"]

        def emit(defn: str, k: int, lado: int, rg_stop: float, vela_rng: float, mecha_pct: float) -> None:
            ref = float(c[k])
            rg_pos = max(float(rg_stop), stop_piso)
            if not (np.isfinite(ref) and np.isfinite(rg_pos) and rg_pos > 0.0):
                return
            stop_px = max(1e-6, ref - lado * rg_pos) if lado > 0 else (ref - lado * rg_pos)
            obj_px = ref + lado * 3.0 * rg_pos
            fin_t = int(t_arr[k]) + int(fin_mo - mo[k]) * 60
            row = {
                "k": int(k),
                "lado": int(lado),
                "ref": ref,
                "ext": ref,
                "rg": float(rg_pos),
                "obj": float(obj_px),
                "stop": float(stop_px),
                "fin_t": fin_t,
                "prev_body_ratio": pm["prev_body_ratio"],
                "prev_inside": pm["prev_inside"],
                "prev_rng_atr": pm["prev_rng_atr"],
                "prev_cierre_ext": pm["prev_cierre_ext"],
                "vela_atr": float(vela_rng / atr_d),
                "mecha_contra_pct": float(mecha_pct),
            }
            for dn in all_defs:
                row[dn] = (dn == defn)
            filas.append(row)

        # --- 1) OR5 con ruptura en M1 ---
        or5_eval = open_mo + 4
        or5_hi, or5_lo = -np.inf, np.inf
        or5_listo = False
        done_or5 = False
        for k in rel_idx:
            mk = int(mo[k])
            hk, lk, ck = float(h[k]), float(l[k]), float(c[k])
            if mk <= or5_eval:
                or5_hi = max(or5_hi, hk)
                or5_lo = min(or5_lo, lk)
                if mk == or5_eval:
                    or5_listo = True
                continue
            if or5_listo and not done_or5 and mk <= ent_end:
                lado = 1 if ck > or5_hi else (-1 if ck < or5_lo else 0)
                if lado != 0:
                    vrng = max(0.0, hk - lk)
                    mecha = _mecha_contra(float(o[k]), hk, lk, ck, lado)
                    if (vrng / atr_d) >= 0.08 and mecha <= 0.35:
                        emit("OR5_M1_DIR", int(k), lado, max(or5_hi - or5_lo, stop_piso), vrng, mecha)
                    done_or5 = True
            if mk > ent_end:
                break

        # --- 2) OR15 y OR30 sobre velas M5 cerradas ---
        velas_m5 = cerrar_velas_m5(rel_idx, open_mo, o, h, l, c, v, mo)
        for or_mins, tag_dir, tag_ret, tag_con, es_or15 in (
            (15, "OR15_M5_DIR", "OR15_RETRO", "OR15_CONSOL", True),
            (30, "OR30_M5_DIR", "OR30_RETRO", "OR30_CONSOL", False),
        ):
            or_eval = open_mo + or_mins - 1
            or_hi, or_lo = -np.inf, np.inf
            or_ok = False
            bo_estado = None  # dict con primer breakout para RETRO y CONSOL
            done_dir = False
            done_ctrl = False
            done_ret = False
            done_con = False
            done_mix = False
            consol_velas: list[dict] = []
            cancel_ret = False
            cancel_con = False

            dia_comp = (pm["prev_body_ratio"] <= 0.30) or (pm["prev_inside"] == 1.0) or (pm["prev_rng_atr"] <= 0.75)

            for bar in velas_m5:
                mk = bar["mo"]
                if mk <= or_eval:
                    or_hi = max(or_hi, bar["h"])
                    or_lo = min(or_lo, bar["l"])
                    if mk == or_eval:
                        or_ok = True
                    continue
                if not or_ok or mk > ent_end:
                    continue
                or_rg = max(0.0, or_hi - or_lo)
                vrng = max(0.0, bar["h"] - bar["l"])

                if bo_estado is None:
                    lado = 1 if bar["c"] > or_hi else (-1 if bar["c"] < or_lo else 0)
                    if lado != 0:
                        mecha = _mecha_contra(bar["o"], bar["h"], bar["l"], bar["c"], lado)
                        edge = or_hi if lado > 0 else or_lo
                        ext_bo = bar["h"] if lado > 0 else bar["l"]
                        bo_move = max(abs(ext_bo - edge), 1e-12)
                        bo_estado = {
                            "lado": lado,
                            "mo": mk,
                            "edge": edge,
                            "ext": ext_bo,
                            "move": bo_move,
                            "vrng": vrng,
                            "mecha": mecha,
                        }
                        if es_or15 and not done_ctrl:
                            emit("ORB_CTRL", bar["k"], lado, max(or_rg, stop_piso), vrng, mecha)
                            done_ctrl = True
                        if not done_dir and mecha <= 0.35:
                            emit(tag_dir, bar["k"], lado, max(or_rg, stop_piso), vrng, mecha)
                            done_dir = True
                            if es_or15 and dia_comp and not done_mix and mecha <= 0.25:
                                emit("OR_MEZCLA_DIA", bar["k"], lado, max(or_rg, stop_piso), vrng, mecha)
                                done_mix = True
                    continue

                lado0 = bo_estado["lado"]
                edge0 = bo_estado["edge"]
                dt_min = mk - bo_estado["mo"]

                # Mecánica A: RETRO (>= 35% pullback, timeout <= 45 min, cancelamiento > 0.75 ATR20)
                if not done_ret and not cancel_ret:
                    dist_ext = lado0 * ((bar["h"] if lado0 > 0 else bar["l"]) - edge0)
                    if dist_ext > 0.75 * atr_d:
                        cancel_ret = True
                    elif dt_min > 45:
                        cancel_ret = True
                    else:
                        if lado0 > 0:
                            bo_estado["ext"] = max(bo_estado["ext"], bar["h"])
                            bo_estado["move"] = max(bo_estado["ext"] - edge0, 1e-12)
                            ret_px = bo_estado["ext"] - bar["c"]
                        else:
                            bo_estado["ext"] = min(bo_estado["ext"], bar["l"])
                            bo_estado["move"] = max(edge0 - bo_estado["ext"], 1e-12)
                            ret_px = bar["c"] - bo_estado["ext"]
                        if (ret_px / bo_estado["move"]) >= 0.35 and (lado0 * (bar["c"] - edge0) >= 0.0):
                            m_ret = _mecha_contra(bar["o"], bar["h"], bar["l"], bar["c"], lado0)
                            emit(tag_ret, bar["k"], lado0, max(or_rg, stop_piso), vrng, m_ret)
                            done_ret = True
                            if es_or15 and (not dia_comp) and not done_mix:
                                emit("OR_MEZCLA_DIA", bar["k"], lado0, max(or_rg, stop_piso), vrng, m_ret)
                                done_mix = True

                # Mecánica B: CONSOL (>= 3 velas M5 en caja < 0.35 ATR20 y distancia < 0.60 ATR20, <= 60 min)
                if not done_con and not cancel_con:
                    dist_c = lado0 * (bar["c"] - edge0)
                    if dt_min > 60 or dist_c > 0.60 * atr_d:
                        cancel_con = True
                    else:
                        if len(consol_velas) >= 3:
                            c_hi = max(x["h"] for x in consol_velas)
                            c_lo = min(x["l"] for x in consol_velas)
                            if (c_hi - c_lo) < 0.35 * atr_d:
                                if (lado0 > 0 and bar["c"] > c_hi) or (lado0 < 0 and bar["c"] < c_lo):
                                    m_con = _mecha_contra(bar["o"], bar["h"], bar["l"], bar["c"], lado0)
                                    emit(tag_con, bar["k"], lado0, max(or_rg, stop_piso), vrng, m_con)
                                    done_con = True
                                    if es_or15 and dia_comp and not done_mix:
                                        emit("OR_MEZCLA_DIA", bar["k"], lado0, max(or_rg, stop_piso), vrng, m_con)
                                        done_mix = True
                                    continue
                        consol_velas.append(bar)
                        if len(consol_velas) >= 2:
                            c_hi = max(x["h"] for x in consol_velas)
                            c_lo = min(x["l"] for x in consol_velas)
                            if (c_hi - c_lo) >= 0.35 * atr_d:
                                consol_velas = consol_velas[-1:]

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
