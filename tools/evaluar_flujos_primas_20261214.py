#!/usr/bin/env python3
"""Campaña FLUJOS_PRIMAS_20261214: flujos forzados y primas económicas multi-día (DESC primero, REP condicional)."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
if str(REPO / "tools") not in sys.path:
    sys.path.insert(0, str(REPO / "tools"))

import registro_global as RG  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.research import diagnostico_grilla as DG  # noqa: E402
from edgelab.sdk.datos import cargar_sesiones_nt8  # noqa: E402
from edgelab.sdk.stats import (  # noqa: E402
    bh_fdr,
    bloques_contiguos,
    bootstrap_p_mensual,
    mdd_acumulado,
    sharpe_ic90_bloques,
)

CAMPANA_DIR = REPO / "docs" / "research" / "flujos_primas_20261214"
PREREG = CAMPANA_DIR / "PREREGISTRO.md"
SER_CRIPTO = REPO / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"

NO_EQUITY_9 = ("ZN", "ZB", "6E", "6B", "GC", "SI", "HG", "CL", "NG")
REBAL_4 = ("ES", "YM", "ZN", "ZB")
TODOS_SYMS = ("ES", "YM", "ZN", "ZB", "6E", "6B", "GC", "SI", "HG", "CL", "NG")
MESES_FIN_Q = (3, 6, 9, 12)


def _cargar_datos(syms: tuple[str, ...], bloques: tuple[str, ...]) -> tuple[dict[str, pd.DataFrame], dict[str, tuple[float, float]]]:
    sesiones = {s: cargar_sesiones_nt8(s, bloques=bloques) for s in syms}
    with costos.estimados_permitidos(PREREG):
        frics = {
            s: (
                float(costos.friccion_rt_puntos(s, "base")),
                float(costos.friccion_rt_puntos(s, "adverso")),
            )
            for s in syms
        }
    return sesiones, frics


def _resumir_mensual(
    nombre: str,
    df_ops: pd.DataFrame,
    serie_mensual: pd.Series,
    serie_mensual_adv: pd.Series,
    p_plac: float,
    plac_med: float,
    seed: int = 20261214,
) -> dict[str, Any]:
    arr = serie_mensual.sort_index().to_numpy(dtype=np.float64)
    arr_adv = serie_mensual_adv.reindex(serie_mensual.index).fillna(0.0).to_numpy(dtype=np.float64)
    sh, ic = sharpe_ic90_bloques(arr, seed=seed)
    sh_adv, _ = sharpe_ic90_bloques(arr_adv, seed=seed)
    p_b = bootstrap_p_mensual(arr, reps=5000, seed=seed)
    mdd = mdd_acumulado(arr)

    df_ep = df_ops[["mes", "R"]].copy()
    df_ep["mes"] = df_ep["mes"].astype(str)
    ep = DG.episodios(df_ep, valor="R", mes="mes", k=3)
    frec = DG.frecuencia(df_ep, meses_totales=max(len(arr), 1))

    return {
        "nombre": nombre,
        "n_ops": int(len(df_ops)),
        "meses": int(len(arr)),
        "ops_mes": round(float(len(df_ops) / max(len(arr), 1)), 2),
        "r_bruto_op": round(float(df_ops["R_bruto"].mean()) if len(df_ops) else 0.0, 4),
        "r_neto_op": round(float(df_ops["R"].mean()) if len(df_ops) else 0.0, 4),
        "r_adv_op": round(float(df_ops["R_adv"].mean()) if len(df_ops) else 0.0, 4),
        "r_mes": round(float(arr.mean()) if len(arr) else 0.0, 4),
        "sharpe": round(float(sh), 3),
        "ic90": [round(float(x), 3) for x in ic],
        "sharpe_adv": round(float(sh_adv), 3),
        "p_boot": round(float(p_b), 4),
        "p_plac": round(float(p_plac), 4),
        "plac_med": round(float(plac_med), 4),
        "mdd_R": round(float(mdd), 2),
        "pct_pos": round(float((arr > 0).mean() * 100.0) if len(arr) else 0.0, 1),
        "frecuencia": frec["linea"],
        "episodios": ep["linea"],
        "serie": serie_mensual.sort_index(),
    }


def _eval_quarter_end_rebal(
    sesiones: dict[str, pd.DataFrame],
    frics: dict[str, tuple[float, float]],
    b_plac: int = 400,
    seed: int = 20261214,
) -> dict[str, Any]:
    """Prueba 1: últimos 3 días de trimestre Mar/Jun/Sep/Dic, L/S (ZN+ZB) vs (ES+YM) opuesto a drift causal."""
    por_sym_ym: dict[str, dict[int, list[int]]] = {}
    meta: dict[str, dict[str, np.ndarray]] = {}
    pool_3d: list[float] = []

    for sym in REBAL_4:
        s = sesiones[sym]
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        emp = s["empalme"].to_numpy(bool)
        o, c16, atr = s["o"].to_numpy(float), s["c16"].to_numpy(float), s["atr"].to_numpy(float)
        fb, fa = frics[sym]
        meta[sym] = {"fe": fe, "blq": blq, "bid": bid, "emp": emp, "o": o, "c16": c16, "atr": atr, "fb": fb, "fa": fa}
        pm: dict[int, list[int]] = {}
        for i, f in enumerate(fe):
            pm.setdefault(int(f // 100), []).append(i)
        por_sym_ym[sym] = pm
        # Pool placebo: ventanas de 3 días en meses no fin-de-trimestre (con signo aleatorio)
        for ym, ii in pm.items():
            if (ym % 100) in MESES_FIN_Q or len(ii) < 10:
                continue
            for j in range(0, len(ii) - 3, 3):
                d, e = ii[j], ii[j + 2]
                if bid[e] == bid[d] and not emp[d : e + 1].any() and np.isfinite(atr[d]) and atr[d] > 0 and np.isfinite(o[d]) and np.isfinite(c16[e]):
                    pool_3d.append((c16[e] - o[d]) / atr[d])

    yms_comunes = sorted(
        set.intersection(*(set(por_sym_ym[s].keys()) for s in REBAL_4))
    )
    meses_activos = sorted({ym for sym in REBAL_4 for ym in por_sym_ym[sym]})

    ops: list[dict[str, Any]] = []
    for ym in yms_comunes:
        if (ym % 100) not in MESES_FIN_Q:
            continue
        ok = True
        drifts = {}
        wins = {}
        for sym in REBAL_4:
            ii = por_sym_ym[sym][ym]
            if len(ii) < 15:
                ok = False
                break
            d, e = ii[-3], ii[-1]
            mt = meta[sym]
            if (
                mt["bid"][e] != mt["bid"][d]
                or mt["emp"][d : e + 1].any()
                or not (np.isfinite(mt["atr"][d]) and mt["atr"][d] > 0 and np.isfinite(mt["o"][d]) and np.isfinite(mt["c16"][e]))
            ):
                ok = False
                break
            # Drift causal dentro de la historia DESC contigua del trimestre hasta d-1
            q_m0 = (ym // 100) * 100 + ((ym % 100) - 2)
            pos_ini = ii[0]
            for j in range(d - 1, -1, -1):
                if mt["bid"][j] == mt["bid"][d] and mt["fe"][j] // 100 >= q_m0:
                    pos_ini = j
                else:
                    break
            if pos_ini >= d or not (np.isfinite(mt["o"][pos_ini]) and np.isfinite(mt["c16"][d - 1])):
                ok = False
                break
            # Sumar retornos diarios limpios sin cruzar empalmes entre pos_ini y d-1
            drift_r = 0.0
            for j in range(pos_ini + 1, d):
                if mt["bid"][j] == mt["bid"][j - 1] and not mt["emp"][j] and np.isfinite(mt["c16"][j]) and np.isfinite(mt["c16"][j - 1]) and np.isfinite(mt["atr"][j]) and mt["atr"][j] > 0:
                    drift_r += (mt["c16"][j] - mt["c16"][j - 1]) / mt["atr"][j]
            drifts[sym] = drift_r
            wins[sym] = (d, e)
        if not ok:
            continue

        eq_drift = 0.5 * (drifts["ES"] + drifts["YM"])
        bd_drift = 0.5 * (drifts["ZN"] + drifts["ZB"])
        side_bd = 1.0 if eq_drift > bd_drift else -1.0
        for sym in REBAL_4:
            d, e = wins[sym]
            mt = meta[sym]
            sgn = side_bd if sym in ("ZN", "ZB") else -side_bd
            rb = sgn * (mt["c16"][e] - mt["o"][d]) / mt["atr"][d]
            rn = rb - mt["fb"] / mt["atr"][d]
            ra = rb - mt["fa"] / mt["atr"][d]
            ops.append({"act": sym, "entrada": int(mt["fe"][d]), "mes": ym, "R_bruto": rb, "R": rn, "R_adv": ra})

    df_ops = pd.DataFrame(ops)
    s_mes = df_ops.groupby("mes")["R"].mean().reindex(meses_activos).fillna(0.0) if len(df_ops) else pd.Series(0.0, index=meses_activos)
    s_adv = df_ops.groupby("mes")["R_adv"].mean().reindex(meses_activos).fillna(0.0) if len(df_ops) else pd.Series(0.0, index=meses_activos)

    # Placebo: muestreo aleatorio de pool_3d con signo +-1 y fricción mediana de REBAL_4
    med_fric_r = float(np.median([frics[s][0] / np.nanmedian(meta[s]["atr"]) for s in REBAL_4]))
    rng = np.random.default_rng(seed + 11)
    p_plac, plac_med = 1.0, 0.0
    if len(pool_3d) >= len(df_ops) >= 8:
        arr_p = np.asarray(pool_3d, dtype=np.float64)
        obs = float(df_ops["R"].mean())
        sims = np.empty(b_plac, dtype=np.float64)
        for b in range(b_plac):
            draw = rng.choice(arr_p, size=len(df_ops), replace=False) * rng.choice([-1.0, 1.0], size=len(df_ops)) - med_fric_r
            sims[b] = float(draw.mean())
        plac_med = float(sims.mean())
        p_plac = float((np.sum(sims >= obs) + 1) / (b_plac + 1))

    return _resumir_mensual("QUARTER_END_STOCK_BOND_REBAL", df_ops, s_mes, s_adv, p_plac, plac_med, seed=seed)


def _eval_non_equity_tsmom(
    sesiones: dict[str, pd.DataFrame],
    frics: dict[str, tuple[float, float]],
    bloque_eval: str = "DESC",
    b_plac: int = 400,
    seed: int = 20261214,
) -> dict[str, Any]:
    """Prueba 2: 252d-skip-21d TSMOM mensual sobre 9 futuros no-equity ponderado por 1/ATR20."""
    if bloque_eval not in ("DESC", "REP"):
        raise ValueError(f"Bloque no permitido: {bloque_eval}")
    ops: list[dict[str, Any]] = []
    todos_meses: set[int] = set()
    por_sym_mes: dict[str, dict[int, tuple[float, float, float, float]]] = {}

    for sym in NO_EQUITY_9:
        s = sesiones[sym]
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        emp = s["empalme"].to_numpy(bool)
        o, c16, atr = s["o"].to_numpy(float), s["c16"].to_numpy(float), s["atr"].to_numpy(float)
        fb, fa = frics[sym]

        # Índice causal limpio acumulado en R diarios (sin empalme ni saltos de bloque)
        cum_r = np.zeros(len(fe), dtype=np.float64)
        for i in range(1, len(fe)):
            step = 0.0
            if bid[i] == bid[i - 1] and not emp[i] and np.isfinite(c16[i]) and np.isfinite(c16[i - 1]) and np.isfinite(atr[i]) and atr[i] > 0:
                step = (c16[i] - c16[i - 1]) / atr[i]
            cum_r[i] = cum_r[i - 1] + step

        pm: dict[int, list[int]] = {}
        for i, f in enumerate(fe):
            if blq[i] == bloque_eval:
                pm.setdefault(int(f // 100), []).append(i)

        prev_side = 0.0
        prev_ym = None
        ym_map: dict[int, tuple[float, float, float, float]] = {}
        for ym in sorted(pm.keys()):
            ii = pm[ym]
            if len(ii) < 10:
                continue
            d, e = ii[0], ii[-1]
            if d < 253 or bid[e] != bid[d] or not (np.isfinite(atr[d]) and atr[d] > 0 and np.isfinite(o[d]) and np.isfinite(c16[e])):
                prev_side = 0.0
                continue
            sig = float(cum_r[d - 21] - cum_r[d - 252])
            if abs(sig) < 1e-12:
                continue
            side = 1.0 if sig > 0.0 else -1.0
            # Retorno mensual limpio excluyendo empalmes internos
            raw_pts = 0.0
            if not emp[d]:
                raw_pts += c16[d] - o[d]
            for k in ii[1:]:
                if bid[k] == bid[k - 1] and not emp[k] and np.isfinite(c16[k]) and np.isfinite(c16[k - 1]):
                    raw_pts += c16[k] - c16[k - 1]
            rb = side * raw_pts / atr[d]
            # Turnover de contratos: 0.5 RT entrada si venía en 0 o discontinuo, 1.0 RT si invierte signo
            cont_m = (prev_ym is not None) and ((ym // 100 - prev_ym // 100) * 12 + (ym % 100 - prev_ym % 100) == 1)
            to_mult = abs(side - (prev_side if cont_m else 0.0)) * 0.5
            rn = rb - to_mult * fb / atr[d]
            ra = rb - to_mult * fa / atr[d]
            fric_r_base = fb / atr[d]
            ops.append({"act": sym, "entrada": int(fe[d]), "mes": ym, "R_bruto": rb, "R": rn, "R_adv": ra})
            ym_map[ym] = (rb, fric_r_base, side, to_mult)
            todos_meses.add(ym)
            prev_side = side
            prev_ym = ym
        por_sym_mes[sym] = ym_map

    df_ops = pd.DataFrame(ops)
    meses_ord = sorted(todos_meses)
    s_mes = df_ops.groupby("mes")["R"].mean().reindex(meses_ord).fillna(0.0)
    s_adv = df_ops.groupby("mes")["R_adv"].mean().reindex(meses_ord).fillna(0.0)

    # Placebo: inversión aleatoria de signo por activo-mes manteniendo frecuencia de rebalanceo
    obs_arr = s_mes.to_numpy(dtype=np.float64)
    obs_sh = float(obs_arr.mean() / obs_arr.std(ddof=1) * np.sqrt(12.0)) if obs_arr.std(ddof=1) > 0 else 0.0
    rng = np.random.default_rng(seed + 29)
    sims = np.empty(b_plac, dtype=np.float64)
    # Precomputar matriz (mes x sym) de rb_abs (= side * rb) y fric_r_base
    m_pos = {m: i for i, m in enumerate(meses_ord)}
    for b in range(b_plac):
        m_sum = np.zeros(len(meses_ord), dtype=np.float64)
        m_cnt = np.zeros(len(meses_ord), dtype=np.float64)
        for sym in NO_EQUITY_9:
            ym_map = por_sym_mes[sym]
            prev_s = 0.0
            for ym, (rb, fr_b, s_orig, _) in ym_map.items():
                rnd_s = float(rng.choice([-1.0, 1.0]))
                ret_unsigned = rb * s_orig  # retorno bruto si hubiera estado +1
                to_m = abs(rnd_s - prev_s) * 0.5
                i_m = m_pos[ym]
                m_sum[i_m] += rnd_s * ret_unsigned - to_m * fr_b
                m_cnt[i_m] += 1.0
                prev_s = rnd_s
        m_vec = np.divide(m_sum, np.maximum(m_cnt, 1.0))
        sd = m_vec.std(ddof=1) if len(m_vec) > 1 else 0.0
        sims[b] = float(m_vec.mean() / sd * np.sqrt(12.0)) if sd > 0 else 0.0

    p_plac = float((np.sum(sims >= obs_sh) + 1) / (b_plac + 1))
    return _resumir_mensual("NON_EQUITY_TSMOM_9FUT", df_ops, s_mes, s_adv, p_plac, float(sims.mean()), seed=seed)


def _eval_turn_of_quarter(
    sesiones: dict[str, pd.DataFrame],
    frics: dict[str, tuple[float, float]],
    b_plac: int = 400,
    seed: int = 20261214,
) -> dict[str, Any]:
    """Prueba 3: ventana [último día Q, primeros 3 días Q+1] largo equiponderado en riesgo sobre 9 no-equity."""
    ops: list[dict[str, Any]] = []
    pool_4d: list[float] = []
    meses_activos: set[int] = set()
    fric_ratios: list[float] = []

    for sym in NO_EQUITY_9:
        s = sesiones[sym]
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        emp = s["empalme"].to_numpy(bool)
        o, c16, atr = s["o"].to_numpy(float), s["c16"].to_numpy(float), s["atr"].to_numpy(float)
        fb, fa = frics[sym]
        med_atr = float(np.nanmedian(atr[np.isfinite(atr) & (atr > 0)]))
        fric_ratios.append(fb / med_atr)

        pm: dict[int, list[int]] = {}
        for i, f in enumerate(fe):
            pm.setdefault(int(f // 100), []).append(i)
        yms = sorted(pm.keys())
        meses_activos.update(yms)

        for k in range(len(yms) - 1):
            ym = yms[k]
            ym_nxt = yms[k + 1]
            # Transición consecutiva exacta de fin de trimestre (Mar->Abr, Jun->Jul, Sep->Oct, Dic->Ene)
            esperado_nxt = (ym + 1) if (ym % 100) < 12 else ((ym // 100 + 1) * 100 + 1)
            ii = pm[ym]
            nxt = pm[ym_nxt]
            if (ym % 100) in MESES_FIN_Q and ym_nxt == esperado_nxt and len(ii) >= 10 and len(nxt) >= 4:
                d, e = ii[-1], nxt[2]
                if bid[e] == bid[d] and not emp[d : e + 1].any() and np.isfinite(atr[d]) and atr[d] > 0 and np.isfinite(o[d]) and np.isfinite(c16[e]):
                    rb = (c16[e] - o[d]) / atr[d]
                    rn = rb - fb / atr[d]
                    ra = rb - fa / atr[d]
                    ops.append({"act": sym, "entrada": int(fe[d]), "mes": ym_nxt, "R_bruto": rb, "R": rn, "R_adv": ra})
            # Pool placebo: ventanas de 4 días lejos de cambio de trimestre
            if (ym % 100) not in MESES_FIN_Q and len(ii) >= 12:
                for j in range(3, len(ii) - 4, 4):
                    dp, ep = ii[j], ii[j + 3]
                    if bid[ep] == bid[dp] and not emp[dp : ep + 1].any() and np.isfinite(atr[dp]) and atr[dp] > 0 and np.isfinite(o[dp]) and np.isfinite(c16[ep]):
                        pool_4d.append((c16[ep] - o[dp]) / atr[dp])

    df_ops = pd.DataFrame(ops)
    meses_ord = sorted(meses_activos)
    s_mes = df_ops.groupby("mes")["R"].mean().reindex(meses_ord).fillna(0.0) if len(df_ops) else pd.Series(0.0, index=meses_ord)
    s_adv = df_ops.groupby("mes")["R_adv"].mean().reindex(meses_ord).fillna(0.0) if len(df_ops) else pd.Series(0.0, index=meses_ord)

    med_fric_r = float(np.median(fric_ratios))
    rng = np.random.default_rng(seed + 47)
    p_plac, plac_med = 1.0, 0.0
    if len(pool_4d) >= len(df_ops) >= 10:
        arr_p = np.asarray(pool_4d, dtype=np.float64) - med_fric_r
        obs = float(df_ops["R"].mean())
        sims = np.array([rng.choice(arr_p, size=len(df_ops), replace=False).mean() for _ in range(b_plac)])
        plac_med = float(sims.mean())
        p_plac = float((np.sum(sims >= obs) + 1) / (b_plac + 1))

    return _resumir_mensual("TURN_OF_QUARTER_NON_EQUITY", df_ops, s_mes, s_adv, p_plac, plac_med, seed=seed)


def _series_nucleo_desc(sesiones_es_nq: dict[str, pd.DataFrame], frics: dict[str, tuple[float, float]]) -> dict[str, pd.Series]:
    """Construye series mensuales DESC de IBS(ES,NQ) y CRIPTO_COMBO sin leer HOLDOUT/TERMINAL."""
    ibs_series = []
    for sym in ("ES", "YM"):
        s = sesiones_es_nq[sym]
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        emp = s["empalme"].to_numpy(bool)
        h, l, c16, atr = s["h"].to_numpy(float), s["l"].to_numpy(float), s["c16"].to_numpy(float), s["atr"].to_numpy(float)
        rng_d = np.where((h - l) > 0, (c16 - l) / (h - l), np.nan)
        fb = frics[sym][0]
        rows = []
        for i in range(len(fe) - 1):
            if (
                bid[i + 1] == bid[i]
                and not emp[i : i + 2].any()
                and np.isfinite(rng_d[i])
                and rng_d[i] <= 0.20
                and np.isfinite(atr[i])
                and atr[i] > 0
                and np.isfinite(c16[i])
                and np.isfinite(c16[i + 1])
            ):
                rows.append((int(fe[i] // 100), (c16[i + 1] - c16[i] - fb) / atr[i]))
        df_i = pd.DataFrame(rows, columns=["mes", "R"])
        ms = sorted({int(f // 100) for f in fe})
        ibs_series.append(df_i.groupby("mes")["R"].sum().reindex(ms).fillna(0.0))

    s_ibs = pd.concat(ibs_series, axis=1).fillna(0.0).mean(axis=1).sort_index()
    out = {"IBS_ES_YM_DESC": s_ibs}

    if SER_CRIPTO.exists():
        cb = pd.read_csv(SER_CRIPTO)
        cb = cb[cb["bloque"] == "DESC"].copy()
        cb["mes"] = pd.to_datetime(cb["dt"]).dt.strftime("%Y%m").astype(int)
        out["CRIPTO_COMBO_DESC"] = cb.groupby("mes")["combo_50_50_lighter_postonly"].sum().sort_index()
    return out


def main() -> None:
    t0 = time.perf_counter()
    RG.exigir_contada(PREREG)

    ses_desc, frics = _cargar_datos(TODOS_SYMS, bloques=("DESC",))
    pruebas = [
        _eval_quarter_end_rebal(ses_desc, frics),
        _eval_non_equity_tsmom(ses_desc, frics),
        _eval_turn_of_quarter(ses_desc, frics),
    ]

    bh_pass, bh_q = bh_fdr([p["p_boot"] for p in pruebas], q=0.10)
    nucleo_desc = _series_nucleo_desc({"ES": ses_desc["ES"], "YM": ses_desc["YM"]}, frics)

    res_rep: list[dict[str, Any]] = []
    for i, p in enumerate(pruebas):
        p["bh_pass"] = bool(bh_pass[i])
        p["bh_q"] = round(float(bh_q[i]), 4)
        corrs = {}
        for nk, nser in nucleo_desc.items():
            com = p["serie"].index.intersection(nser.index)
            if len(com) >= 12 and p["serie"].reindex(com).std() > 0 and nser.reindex(com).std() > 0:
                corrs[nk] = round(float(p["serie"].reindex(com).corr(nser.reindex(com))), 4)
            else:
                corrs[nk] = None
        p["corr_nucleo"] = corrs

        if p["bh_pass"] and p["p_plac"] < 0.05:
            # Lectura única congelada en REP SÓLO si pasa DESC (BH + placebo)
            if p["nombre"] == "QUARTER_END_STOCK_BOND_REBAL":
                ses_rep, _ = _cargar_datos(TODOS_SYMS, bloques=("REP",))
                rep = _eval_quarter_end_rebal(ses_rep, frics)
            elif p["nombre"] == "NON_EQUITY_TSMOM_9FUT":
                ses_dr, _ = _cargar_datos(NO_EQUITY_9, bloques=("DESC", "REP"))
                rep = _eval_non_equity_tsmom(ses_dr, frics, bloque_eval="REP")
            else:
                ses_rep, _ = _cargar_datos(TODOS_SYMS, bloques=("REP",))
                rep = _eval_turn_of_quarter(ses_rep, frics)
            p["veredicto"] = "NOMINADA_Y_REPLICADA" if (rep["sharpe"] > 0 and rep["p_plac"] < 0.10) else "NOMINADA_DESC_FALLO_REP"
            rep_clean = {k: v for k, v in rep.items() if k != "serie"}
            res_rep.append(rep_clean)
        else:
            p["veredicto"] = "DESCARTADA_EN_DESC"

    res_desc_json = [{k: v for k, v in p.items() if k != "serie"} for p in pruebas]
    resumen = {
        "campana": "flujos_primas_20261214",
        "familia": "FLUJOS_PRIMAS_20261214",
        "duracion_s": round(time.perf_counter() - t0, 2),
        "desc": res_desc_json,
        "rep_condicional": res_rep,
        "holdout_leido": False,
    }
    (CAMPANA_DIR / "RESUMEN.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")

    filas = "\n".join(
        f"| `{p['nombre']}` | {p['n_ops']} ({p['meses']}m) | {p['r_neto_op']:+.4f} | {p['r_adv_op']:+.4f} | "
        f"{p['sharpe']:+.3f} [{p['ic90'][0]:+.2f}, {p['ic90'][1]:+.2f}] | {p['sharpe_adv']:+.3f} | "
        f"{p['p_boot']:.4f} | {p['bh_q']:.4f} | {p['p_plac']:.4f} | "
        f"{p['corr_nucleo'].get('IBS_ES_YM_DESC')} / {p['corr_nucleo'].get('CRIPTO_COMBO_DESC')} | **{p['veredicto']}** |"
        for p in res_desc_json
    )

    if res_rep:
        filas_rep = "\n".join(
            f"| `{r['nombre']}` | {r['n_ops']} ({r['meses']}m) | {r['r_neto_op']:+.4f} | {r['r_adv_op']:+.4f} | "
            f"{r['sharpe']:+.3f} | {r['p_boot']:.4f} | {r['p_plac']:.4f} |"
            for r in res_rep
        )
        rep_sec = (
            "\n## Lectura única congelada en `REP`\n\n"
            "| Estrategia | Ops (Meses) | R neto/op | R adv/op | Sharpe | p_boot | p_plac |\n"
            "|---|---:|---:|---:|---:|---:|---:|\n"
            f"{filas_rep}\n"
        )
    else:
        rep_sec = "\n## Lectura en `REP`\n\nNo se abrió `REP` porque 0/3 estrategias superaron simultáneamente `BH q <= 0,10` y `p_plac < 0,05` en `DESC`.\n"

    mejor = max(res_desc_json, key=lambda x: x["sharpe"])
    ep_lines = "\n".join(f"- `{p['nombre']}` — {p['episodios']}" for p in res_desc_json)
    md = (
        "# Resultado: `flujos_primas_20261214` (`FLUJOS_PRIMAS_20261214`)\n\n"
        "- **Datos y costos:** M1 NT8 causal (`< 2026-10-01`, K68 `roll_nt8` estricto) con fricción canónica `edgelab.costos` (`base` y `adverso`). `HOLDOUT` y `TERMINAL` no tocados.\n"
        f"- **Frecuencia:** {mejor['frecuencia']} (en `DESC` sobre la hipótesis líder `{mejor['nombre']}`).\n"
        "- **Lectura en dos preguntas:**\n"
        f"  1. ¿Gana neto en `DESC` tras costos `base`/`adverso` y BH (`q = 0,10`) sobre 3 pruebas? Mejor: `{mejor['nombre']}` con Sharpe `{mejor['sharpe']:+.3f}`, `R neto = {mejor['r_neto_op']:+.4f}`, `p_boot = {mejor['p_boot']:.4f}`, `q_BH = {mejor['bh_q']:.4f}`.\n"
        f"  2. ¿Supera su placebo de momento/signo permutado (`B = 400`) y diversifica al Núcleo? `p_plac = {mejor['p_plac']:.4f}`, corr vs `IBS_ES_YM` = `{mejor['corr_nucleo'].get('IBS_ES_YM_DESC')}`, corr vs `CRIPTO_COMBO` = `{mejor['corr_nucleo'].get('CRIPTO_COMBO_DESC')}`.\n"
        "- **Episodios:** ver desglose por estrategia abajo (`HOLDOUT` y `TERMINAL` sellados).\n\n"
        "## Resultados en `DESC` (A5)\n\n"
        "| Estrategia | Ops (Meses) | R neto/op | R adv/op | Sharpe [IC90] | Sharpe adv | p_boot | q_BH | p_plac | Corr IBS / CRIPTO | Veredicto |\n"
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|\n"
        f"{filas}\n"
        f"{rep_sec}\n"
        "## Episodios (`DESC`, costo `base`)\n\n"
        f"{ep_lines}\n"
    )
    (CAMPANA_DIR / "RESULTADO.md").write_text(md, encoding="utf-8")
    print(json.dumps({"ok": True, "mejor": mejor["nombre"], "sharpe": mejor["sharpe"], "n_rep": len(res_rep)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
