#!/usr/bin/env python3
"""Campaña IBS_GLOBAL_SECTORES_20261214: expansión global de IBS U20 a 6 índices M1 + 11 ETFs + XS Sector IBS MN."""
from __future__ import annotations

import datetime as dt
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
from edgelab import costos, holdout  # noqa: E402
from edgelab.research import diagnostico_grilla as DG  # noqa: E402
from edgelab.sdk.datos import (  # noqa: E402
    cargar_sesiones_dukascopy_m1,
    cargar_sesiones_nt8,
    cargar_vix_dtb3_causal,
    vix_dtb3_previo_para_fechas,
)
from edgelab.sdk.stats import (  # noqa: E402
    bh_fdr,
    bloques_contiguos,
    bootstrap_p_mensual,
    mdd_acumulado,
    sharpe_ic90_bloques,
)

CAMPANA_DIR = REPO / "docs" / "research" / "ibs_global_sectores_20261214"
PREREG = CAMPANA_DIR / "PREREGISTRO.md"
PRIMAS_DIR = REPO / "data" / "fabrica_primas_prop"
SER_CRIPTO = REPO / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"

INTL_6_CFG = (
    ("DEUIDXEUR", "Europe/Berlin", 540, 1050, 1045, 320),
    ("FRAIDXEUR", "Europe/Paris", 540, 1050, 1045, 320),
    ("GBRIDXGBP", "Europe/London", 480, 990, 985, 320),
    ("JPNIDXJPY", "Asia/Tokyo", 540, 900, 895, 220),
    ("AUSIDXAUD", "Australia/Sydney", 600, 960, 955, 220),
    ("HKGIDXHKD", "Asia/Hong_Kong", 570, 960, 955, 220),
)
SECTORES_9 = ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY")
ETFS_11 = ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "EFA", "EEM")


def _dias_entre(f1: int, f2: int) -> int:
    d1 = dt.date(int(f1) // 10000, int(f1) // 100 % 100, int(f1) % 100)
    d2 = dt.date(int(f2) // 10000, int(f2) // 100 % 100, int(f2) % 100)
    return int((d2 - d1).days)


def _cargar_etf_bloque(sym: str, vdf: pd.DataFrame, bloques: tuple[str, ...]) -> pd.DataFrame:
    df = pd.read_parquet(PRIMAS_DIR / f"{sym}.parquet").sort_values("fecha").reset_index(drop=True)
    fe = df["fecha"].to_numpy(np.int64)
    bad = [int(f) for f in fe if holdout.es_holdout_trade_date(int(f))]
    if bad:
        raise ValueError(f"{sym}: contiene fechas TERMINAL {bad[:3]}")
    bmap = {int(f): holdout.a5_bloque(int(f)) for f in np.unique(fe)}
    df["blq"] = [bmap[int(f)] for f in fe]
    df = df[df["blq"].isin(list(bloques))].sort_values("fecha").reset_index(drop=True)
    h, l, c = df["h"].to_numpy(float), df["l"].to_numpy(float), df["c"].to_numpy(float)
    cp = np.r_[np.nan, c[:-1]]
    tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    df["atr"] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    _, _, _, rf = vix_dtb3_previo_para_fechas(df["fecha"].to_numpy(np.int64), vdf)
    df["rf"] = rf
    return df


def _resumir_prueba(
    nombre: str,
    df_ops: pd.DataFrame,
    s_mes: pd.Series,
    s_adv: pd.Series,
    p_plac: float,
    plac_med: float,
    por_activo: dict[str, dict[str, Any]],
    seed: int = 20261214,
    retornar_ops: bool = False,
) -> dict[str, Any]:
    s_mes = s_mes.sort_index()
    s_adv = s_adv.reindex(s_mes.index).fillna(0.0)
    arr = s_mes.to_numpy(dtype=np.float64)
    arr_adv = s_adv.to_numpy(dtype=np.float64)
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
        "activos_pos": int(sum(1 for v in por_activo.values() if v["r_neto"] > 0)),
        "n_activos": int(len(por_activo)),
        "frecuencia": frec["linea"],
        "episodios": ep["linea"],
        "por_activo": por_activo,
        "serie": s_mes,
        **({"df_ops": df_ops} if retornar_ops else {}),
    }


def _eval_ibs_u20_intl6(bloque: str, b_plac: int = 400, seed: int = 20261214) -> dict[str, Any]:
    """Prueba 1: IBS <= 0.20 -> salida IBS > 0.50 (tope 5 sesiones) en 6 índices Dukascopy M1 con spread real."""
    ops: list[dict[str, Any]] = []
    pool_no_ibs: list[float] = []
    series_act: dict[str, pd.Series] = {}
    series_adv: dict[str, pd.Series] = {}
    por_act: dict[str, dict[str, Any]] = {}
    ibs_tope = 5

    for inst, tz, ap_m, ci_m, min_ibs, min_velas in INTL_6_CFG:
        s = cargar_sesiones_dukascopy_m1(inst, tz, ap_m, ci_m, min_ibs, min_velas=min_velas, bloques=(bloque,))
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        h, l, c = s["h"].to_numpy(float), s["l"].to_numpy(float), s["c"].to_numpy(float)
        sp, atr = s["spread"].to_numpy(float), s["atr"].to_numpy(float)
        ibs = np.where((h - l) > 0, (c - l) / (h - l), np.nan)
        ms = sorted({int(fe[i] // 100) for i in range(len(fe)) if np.isfinite(atr[i]) and atr[i] > 0})

        act_ops = []
        d = 0
        while d < len(fe) - 1:
            if np.isfinite(ibs[d]) and ibs[d] <= 0.20 and np.isfinite(atr[d]) and atr[d] > 0 and sp[d] >= 0:
                e = next(
                    (j for j in range(d + 1, min(d + ibs_tope, len(fe) - 1) + 1) if np.isfinite(ibs[j]) and ibs[j] > 0.50),
                    min(d + ibs_tope, len(fe) - 1),
                )
                if e > d and bid[e] == bid[d] and np.isfinite(c[d]) and np.isfinite(c[e]):
                    rb = (c[e] - c[d]) / atr[d]
                    rn = rb - sp[d] / atr[d]
                    ra = rb - 2.0 * sp[d] / atr[d]
                    rec = {"act": inst, "entrada": int(fe[d]), "mes": int(fe[d] // 100), "R_bruto": rb, "R": rn, "R_adv": ra}
                    ops.append(rec)
                    act_ops.append(rec)
                    d = e + 1
                    continue
            if np.isfinite(ibs[d]) and ibs[d] > 0.20 and d + 2 < len(fe) and bid[d + 2] == bid[d] and np.isfinite(atr[d]) and atr[d] > 0:
                pool_no_ibs.append((c[d + 2] - c[d] - sp[d]) / atr[d])
            d += 1

        df_a = pd.DataFrame(act_ops)
        s_a = df_a.groupby("mes")["R"].sum().reindex(ms).fillna(0.0) if len(df_a) else pd.Series(0.0, index=ms)
        s_aa = df_a.groupby("mes")["R_adv"].sum().reindex(ms).fillna(0.0) if len(df_a) else pd.Series(0.0, index=ms)
        series_act[inst] = s_a
        series_adv[inst] = s_aa
        sh_a, _ = sharpe_ic90_bloques(s_a.to_numpy(float), seed=seed)
        por_act[inst] = {
            "n": int(len(df_a)),
            "r_neto": round(float(df_a["R"].mean()) if len(df_a) else 0.0, 4),
            "r_adv": round(float(df_a["R_adv"].mean()) if len(df_a) else 0.0, 4),
            "sh": round(float(sh_a), 2),
        }

    df_ops = pd.DataFrame(ops)
    s_can = pd.concat(series_act.values(), axis=1).fillna(0.0).mean(axis=1).sort_index()
    s_can_adv = pd.concat(series_adv.values(), axis=1).fillna(0.0).mean(axis=1).sort_index()

    rng = np.random.default_rng(seed + 101)
    p_plac, plac_med = 1.0, 0.0
    if len(pool_no_ibs) >= len(df_ops) >= 20:
        arr_p = np.asarray(pool_no_ibs, dtype=np.float64)
        obs = float(df_ops["R"].mean())
        sims = np.array([rng.choice(arr_p, size=len(df_ops), replace=True).mean() for _ in range(b_plac)])
        plac_med = float(sims.mean())
        p_plac = float((np.sum(sims >= obs) + 1) / (b_plac + 1))

    return _resumir_prueba("IBS_U20_INTL6_M1", df_ops, s_can, s_can_adv, p_plac, plac_med, por_act, seed=seed)


def _eval_ibs_u20_sectores_11etf(vdf: pd.DataFrame, bloque: str, b_plac: int = 400, seed: int = 20261214, retornar_ops: bool = False) -> dict[str, Any]:
    """Prueba 2: IBS <= 0.20 -> salida IBS > 0.50 (tope 5 sesiones) en 11 ETFs sectoriales/globales con K66."""
    ops: list[dict[str, Any]] = []
    pool_no_ibs: list[float] = []
    series_act: dict[str, pd.Series] = {}
    series_adv: dict[str, pd.Series] = {}
    por_act: dict[str, dict[str, Any]] = {}
    ibs_tope = 5

    for sym in ETFS_11:
        s = _cargar_etf_bloque(sym, vdf, (bloque,))
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        h, l, c = s["h"].to_numpy(float), s["l"].to_numpy(float), s["c"].to_numpy(float)
        atr, rf = s["atr"].to_numpy(float), s["rf"].to_numpy(float)
        ibs = np.where((h - l) > 0, (c - l) / (h - l), np.nan)
        ms = sorted({int(fe[i] // 100) for i in range(len(fe)) if np.isfinite(atr[i]) and atr[i] > 0})

        act_ops = []
        d = 0
        while d < len(fe) - 1:
            if np.isfinite(ibs[d]) and ibs[d] <= 0.20 and np.isfinite(atr[d]) and atr[d] > 0:
                e = next(
                    (j for j in range(d + 1, min(d + ibs_tope, len(fe) - 1) + 1) if np.isfinite(ibs[j]) and ibs[j] > 0.50),
                    min(d + ibs_tope, len(fe) - 1),
                )
                if e > d and bid[e] == bid[d] and np.isfinite(c[d]) and np.isfinite(c[e]):
                    k_cal = max(_dias_entre(int(fe[d]), int(fe[e])), 1)
                    rf_r = (rf[d] * k_cal / 365.0) * c[d] / atr[d]
                    rb = (c[e] - c[d]) / atr[d]
                    rn = rb - rf_r - (0.0002 * c[d]) / atr[d]
                    ra = rb - rf_r - (0.0005 * c[d]) / atr[d]
                    rec = {"act": sym, "entrada": int(fe[d]), "mes": int(fe[d] // 100), "R_bruto": rb, "R": rn, "R_adv": ra}
                    ops.append(rec)
                    act_ops.append(rec)
                    d = e + 1
                    continue
            if np.isfinite(ibs[d]) and ibs[d] > 0.20 and d + 2 < len(fe) and bid[d + 2] == bid[d] and np.isfinite(atr[d]) and atr[d] > 0:
                k_cal = max(_dias_entre(int(fe[d]), int(fe[d + 2])), 1)
                rf_r = (rf[d] * k_cal / 365.0) * c[d] / atr[d]
                pool_no_ibs.append((c[d + 2] - c[d]) / atr[d] - rf_r - (0.0002 * c[d]) / atr[d])
            d += 1

        df_a = pd.DataFrame(act_ops)
        s_a = df_a.groupby("mes")["R"].sum().reindex(ms).fillna(0.0) if len(df_a) else pd.Series(0.0, index=ms)
        s_aa = df_a.groupby("mes")["R_adv"].sum().reindex(ms).fillna(0.0) if len(df_a) else pd.Series(0.0, index=ms)
        series_act[sym] = s_a
        series_adv[sym] = s_aa
        sh_a, _ = sharpe_ic90_bloques(s_a.to_numpy(float), seed=seed)
        por_act[sym] = {
            "n": int(len(df_a)),
            "r_neto": round(float(df_a["R"].mean()) if len(df_a) else 0.0, 4),
            "r_adv": round(float(df_a["R_adv"].mean()) if len(df_a) else 0.0, 4),
            "sh": round(float(sh_a), 2),
        }

    df_ops = pd.DataFrame(ops)
    s_can = pd.concat(series_act.values(), axis=1).fillna(0.0).mean(axis=1).sort_index()
    s_can_adv = pd.concat(series_adv.values(), axis=1).fillna(0.0).mean(axis=1).sort_index()

    rng = np.random.default_rng(seed + 202)
    p_plac, plac_med = 1.0, 0.0
    if len(pool_no_ibs) >= len(df_ops) >= 20:
        arr_p = np.asarray(pool_no_ibs, dtype=np.float64)
        obs = float(df_ops["R"].mean())
        sims = np.array([rng.choice(arr_p, size=len(df_ops), replace=True).mean() for _ in range(b_plac)])
        plac_med = float(sims.mean())
        p_plac = float((np.sum(sims >= obs) + 1) / (b_plac + 1))

    return _resumir_prueba("IBS_U20_SECTORES_11ETF", df_ops, s_can, s_can_adv, p_plac, plac_med, por_act, seed=seed, retornar_ops=retornar_ops)


def _eval_xs_sector_ibs_mn(vdf: pd.DataFrame, bloque: str, b_plac: int = 400, seed: int = 20261214) -> dict[str, Any]:
    """Prueba 3: Dollar-Neutral Largo top-2 menor IBS (<=0.30) vs Corto top-2 mayor IBS (>=0.70) en 9 sectores."""
    ibs_cols, ret_r_cols, cost_b_cols, cost_a_cols = {}, {}, {}, {}
    for sym in SECTORES_9:
        s = _cargar_etf_bloque(sym, vdf, (bloque,))
        fe = s["fecha"].to_numpy(np.int64)
        h, l, c, atr = s["h"].to_numpy(float), s["l"].to_numpy(float), s["c"].to_numpy(float), s["atr"].to_numpy(float)
        ibs = np.where((h - l) > 0, (c - l) / (h - l), np.nan)
        nxt_c = np.r_[c[1:], np.nan]
        nxt_fe = np.r_[fe[1:], fe[-1] + 999]
        cont = np.array([_dias_entre(int(f1), int(f2)) <= 5 if f2 < fe[-1] + 99 else False for f1, f2 in zip(fe, nxt_fe)])
        ret_r = np.where(cont & np.isfinite(atr) & (atr > 0), (nxt_c - c) / atr, np.nan)
        cb = np.where(np.isfinite(atr) & (atr > 0), 0.0002 * c / atr, np.nan)
        ca = np.where(np.isfinite(atr) & (atr > 0), 0.0005 * c / atr, np.nan)
        idx = pd.Index(fe, name="fecha")
        ibs_cols[sym] = pd.Series(ibs, index=idx)
        ret_r_cols[sym] = pd.Series(ret_r, index=idx)
        cost_b_cols[sym] = pd.Series(cb, index=idx)
        cost_a_cols[sym] = pd.Series(ca, index=idx)

    m_ibs = pd.DataFrame(ibs_cols).sort_index()
    m_ret = pd.DataFrame(ret_r_cols).reindex(m_ibs.index)
    m_cb = pd.DataFrame(cost_b_cols).reindex(m_ibs.index)
    m_ca = pd.DataFrame(cost_a_cols).reindex(m_ibs.index)

    fe_arr = m_ibs.index.to_numpy(np.int64)
    ibs_mat = m_ibs.to_numpy(float)
    ret_mat = m_ret.to_numpy(float)
    cb_mat = m_cb.to_numpy(float)
    ca_mat = m_ca.to_numpy(float)

    ops: list[dict[str, Any]] = []
    activos_dias = []
    meses_tot = sorted({int(f // 100) for f in fe_arr})
    por_act: dict[str, dict[str, Any]] = {s: {"n": 0, "sum_r": 0.0, "sum_a": 0.0} for s in SECTORES_9}

    for i in range(len(fe_arr)):
        row_ibs = ibs_mat[i]
        row_ret = ret_mat[i]
        valid = np.flatnonzero(np.isfinite(row_ibs) & np.isfinite(row_ret) & np.isfinite(cb_mat[i]))
        if len(valid) < 6:
            continue
        low = valid[row_ibs[valid] <= 0.30]
        high = valid[row_ibs[valid] >= 0.70]
        if len(low) < 2 or len(high) < 2:
            continue
        l_ord = low[np.argsort(row_ibs[low])[:2]]
        h_ord = high[np.argsort(row_ibs[high])[-2:]]

        rb = 0.5 * (row_ret[l_ord].mean() - row_ret[h_ord].mean())
        rn = rb - 0.5 * (cb_mat[i, l_ord].mean() + cb_mat[i, h_ord].mean())
        ra = rb - 0.5 * (ca_mat[i, l_ord].mean() + ca_mat[i, h_ord].mean())
        ops.append({"entrada": int(fe_arr[i]), "mes": int(fe_arr[i] // 100), "R_bruto": rb, "R": rn, "R_adv": ra})
        activos_dias.append((valid, row_ret, cb_mat[i]))
        for j in l_ord:
            s_nm = SECTORES_9[int(j)]
            por_act[s_nm]["n"] += 1
            por_act[s_nm]["sum_r"] += float(row_ret[j] - cb_mat[i, j])
            por_act[s_nm]["sum_a"] += float(row_ret[j] - ca_mat[i, j])
        for j in h_ord:
            s_nm = SECTORES_9[int(j)]
            por_act[s_nm]["n"] += 1
            por_act[s_nm]["sum_r"] += float(-row_ret[j] - cb_mat[i, j])
            por_act[s_nm]["sum_a"] += float(-row_ret[j] - ca_mat[i, j])

    por_act_res = {
        s: {
            "n": v["n"],
            "r_neto": round(v["sum_r"] / max(v["n"], 1), 4),
            "r_adv": round(v["sum_a"] / max(v["n"], 1), 4),
        }
        for s, v in por_act.items()
    }
    df_ops = pd.DataFrame(ops)
    s_mes = df_ops.groupby("mes")["R"].sum().reindex(meses_tot).fillna(0.0) if len(df_ops) else pd.Series(0.0, index=meses_tot)
    s_adv = df_ops.groupby("mes")["R_adv"].sum().reindex(meses_tot).fillna(0.0) if len(df_ops) else pd.Series(0.0, index=meses_tot)

    # Placebo cross-sectional: permutar 2 largos vs 2 cortos al azar entre los sectores válidos de los mismos días
    rng = np.random.default_rng(seed + 303)
    p_plac, plac_med = 1.0, 0.0
    if len(activos_dias) >= 10:
        obs = float(df_ops["R"].mean())
        sims = np.empty(b_plac, dtype=np.float64)
        for b in range(b_plac):
            tot = 0.0
            for valid, row_ret, row_cb in activos_dias:
                ch = rng.choice(valid, size=4, replace=False)
                l_p, h_p = ch[:2], ch[2:]
                tot += 0.5 * (row_ret[l_p].mean() - row_ret[h_p].mean()) - 0.5 * (row_cb[l_p].mean() + row_cb[h_p].mean())
            sims[b] = tot / len(activos_dias)
        plac_med = float(sims.mean())
        p_plac = float((np.sum(sims >= obs) + 1) / (b_plac + 1))

    return _resumir_prueba("XS_SECTOR_IBS_MN_9ETF", df_ops, s_mes, s_adv, p_plac, plac_med, por_act_res, seed=seed)


def _series_nucleo_desc() -> dict[str, pd.Series]:
    ibs_series = []
    with costos.estimados_permitidos(PREREG):
        frics = {s: float(costos.friccion_rt_puntos(s, "base")) for s in ("ES", "YM")}
    for sym in ("ES", "YM"):
        s = cargar_sesiones_nt8(sym, bloques=("DESC",))
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        emp = s["empalme"].to_numpy(bool)
        h, l, c16, atr = s["h"].to_numpy(float), s["l"].to_numpy(float), s["c16"].to_numpy(float), s["atr"].to_numpy(float)
        rng_d = np.where((h - l) > 0, (c16 - l) / (h - l), np.nan)
        fb = frics[sym]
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

    out = {"IBS_ES_YM_DESC": pd.concat(ibs_series, axis=1).fillna(0.0).mean(axis=1).sort_index()}
    if SER_CRIPTO.exists():
        cb = pd.read_csv(SER_CRIPTO)
        cb = cb[cb["bloque"] == "DESC"].copy()
        cb["mes"] = pd.to_datetime(cb["dt"]).dt.strftime("%Y%m").astype(int)
        out["CRIPTO_COMBO_DESC"] = cb.groupby("mes")["combo_50_50_lighter_postonly"].sum().sort_index()
    return out


def main() -> None:
    t0 = time.perf_counter()
    RG.exigir_contada(PREREG)

    vdf = cargar_vix_dtb3_causal()
    pruebas = [
        _eval_ibs_u20_intl6("DESC"),
        _eval_ibs_u20_sectores_11etf(vdf, "DESC"),
        _eval_xs_sector_ibs_mn(vdf, "DESC"),
    ]

    bh_pass, bh_q = bh_fdr([p["p_boot"] for p in pruebas], q=0.10)
    nucleo = _series_nucleo_desc()

    res_rep: list[dict[str, Any]] = []
    for i, p in enumerate(pruebas):
        p["bh_pass"] = bool(bh_pass[i])
        p["bh_q"] = round(float(bh_q[i]), 4)
        corrs = {}
        for nk, nser in nucleo.items():
            com = p["serie"].index.intersection(nser.index)
            if len(com) >= 12 and p["serie"].reindex(com).std() > 0 and nser.reindex(com).std() > 0:
                corrs[nk] = round(float(p["serie"].reindex(com).corr(nser.reindex(com))), 4)
            else:
                corrs[nk] = None
        p["corr_nucleo"] = corrs

        if p["bh_pass"] and p["p_plac"] < 0.05:
            if p["nombre"] == "IBS_U20_INTL6_M1":
                rep = _eval_ibs_u20_intl6("REP")
            elif p["nombre"] == "IBS_U20_SECTORES_11ETF":
                rep = _eval_ibs_u20_sectores_11etf(vdf, "REP")
            else:
                rep = _eval_xs_sector_ibs_mn(vdf, "REP")
            p["veredicto"] = "NOMINADA_Y_REPLICADA" if (rep["sharpe"] > 0 and rep["r_adv_op"] > 0 and rep["p_plac"] < 0.10) else "NOMINADA_DESC_FALLO_REP"
            res_rep.append({k: v for k, v in rep.items() if k != "serie"})
        else:
            p["veredicto"] = "DESCARTADA_EN_DESC"

    res_desc_json = [{k: v for k, v in p.items() if k != "serie"} for p in pruebas]
    resumen = {
        "campana": "ibs_global_sectores_20261214",
        "familia": "IBS_GLOBAL_SECTORES_20261214",
        "duracion_s": round(time.perf_counter() - t0, 2),
        "desc": res_desc_json,
        "rep_condicional": res_rep,
        "holdout_leido": False,
    }
    (CAMPANA_DIR / "RESUMEN.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")

    filas_desc = "\n".join(
        f"| `{p['nombre']}` | {p['n_ops']} ({p['ops_mes']}/m, {p['meses']}m) | {p['activos_pos']}/{p['n_activos']} | "
        f"{p['r_neto_op']:+.4f} / {p['r_adv_op']:+.4f} | {p['sharpe']:+.3f} [{p['ic90'][0]:+.2f}, {p['ic90'][1]:+.2f}] | "
        f"{p['sharpe_adv']:+.3f} | {p['p_boot']:.4f} | {p['bh_q']:.4f} | {p['p_plac']:.4f} | "
        f"{p['corr_nucleo'].get('IBS_ES_YM_DESC')} / {p['corr_nucleo'].get('CRIPTO_COMBO_DESC')} | **{p['veredicto']}** |"
        for p in res_desc_json
    )
    if res_rep:
        filas_rep = "\n".join(
            f"| `{r['nombre']}` | {r['n_ops']} ({r['ops_mes']}/m, {r['meses']}m) | {r['activos_pos']}/{r['n_activos']} | "
            f"{r['r_neto_op']:+.4f} / {r['r_adv_op']:+.4f} | {r['sharpe']:+.3f} [{r['ic90'][0]:+.2f}, {r['ic90'][1]:+.2f}] | "
            f"{r['sharpe_adv']:+.3f} | {r['p_boot']:.4f} | {r['p_plac']:.4f} |"
            for r in res_rep
        )
        rep_sec = (
            "\n## Lectura única congelada en `REP` (A5)\n\n"
            "| Estrategia | Ops (ops/m, Meses) | Activos+ | R neto / adv | Sharpe [IC90] | Sharpe adv | p_boot | p_plac |\n"
            "|---|---:|---:|---:|---:|---:|---:|---:|\n"
            f"{filas_rep}\n"
        )
    else:
        rep_sec = "\n## Lectura en `REP`\n\nNo se abrió `REP` porque 0/3 estrategias superaron simultáneamente `BH q <= 0,10` y `p_plac < 0,05` en `DESC`.\n"

    mejor = max(res_desc_json, key=lambda x: x["sharpe"])
    ep_lines = "\n".join(f"- `{p['nombre']}` — {p['episodios']}" for p in res_desc_json)
    md = (
        "# Resultado: `ibs_global_sectores_20261214` (`IBS_GLOBAL_SECTORES_20261214`)\n\n"
        "- **Alcance:** Regla congelada `IBS <= 0,20 -> salida IBS > 0,50` en `6` índices M1 Dukascopy (spread real `1x/2x`), `11` ETFs sectoriales/globales (K66 `DTB3` + `2/5 bps`) y spread neutral sectorial. `HOLDOUT` y `TERMINAL` sellados.\n"
        f"- **Frecuencia:** {mejor['frecuencia']} (líder `{mejor['nombre']}` en `DESC`).\n"
        "- **Lectura en dos preguntas:**\n"
        f"  1. ¿Gana neto en `DESC` tras BH (`q = 0,10`) sobre 3 pruebas? Mejor: `{mejor['nombre']}` con Sharpe `{mejor['sharpe']:+.3f}`, `R neto = {mejor['r_neto_op']:+.4f}`, `R adv = {mejor['r_adv_op']:+.4f}`, `q_BH = {mejor['bh_q']:.4f}`.\n"
        f"  2. ¿Supera placebo (`B = 400`) y diversifica al Núcleo? `p_plac = {mejor['p_plac']:.4f}`, corr vs `IBS_ES_YM` = `{mejor['corr_nucleo'].get('IBS_ES_YM_DESC')}`, corr vs `CRIPTO_COMBO` = `{mejor['corr_nucleo'].get('CRIPTO_COMBO_DESC')}`.\n"
        "- **Episodios:** ver desglose inferior.\n\n"
        "## Resultados en `DESC` (A5)\n\n"
        "| Estrategia | Ops (ops/m, Meses) | Activos+ | R neto / adv | Sharpe [IC90] | Sharpe adv | p_boot | q_BH | p_plac | Corr IBS / CRIPTO | Veredicto |\n"
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|\n"
        f"{filas_desc}\n"
        f"{rep_sec}\n"
        "## Episodios (`DESC`)\n\n"
        f"{ep_lines}\n"
    )
    (CAMPANA_DIR / "RESULTADO.md").write_text(md, encoding="utf-8")
    print(json.dumps({"ok": True, "mejor": mejor["nombre"], "sharpe": mejor["sharpe"], "n_rep": len(res_rep)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
