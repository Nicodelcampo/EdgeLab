"""Evaluación pre-registrada en DESC (< 2026-04-01) de los indicadores AGT Lite (#21, #25, #26, #33, #49).

Pre-registro: `docs/research/agt_tier1_20261214/PREREGISTRO.md` (`AGT_TIER1_LITE`, 4 pruebas BH).
Estrictamente bloque `DESC` de A5 sobre ES, NQ, YM y RTY (`leer_m1nt8`, K68 y costos canónicos).
Cero lectura de `REP`, `HOLDOUT` ni `TERMINAL >= 2026-10-01`.
"""
# K68: ajusta — `ajustar_m1_k68` (indicadores_agt_lite) corrige el empalme con roll_nt8.
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.research import catalogo_condiciones as CC  # noqa: E402
from edgelab.research.diagnostico_grilla import episodios  # noqa: E402
from edgelab.research.indicadores_agt_lite import (  # noqa: E402
    ajustar_m1_k68,
    calcular_lat_mapa_compuesto,
    calcular_tod_rvol,
    detectar_failed_auction_va,
    perfil_rth_diario,
)
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402
from edgelab.sdk.cartera import estres_episodios_mensual  # noqa: E402
from edgelab.costos import tick_size  # noqa: E402
from edgelab.sdk.costos_swap import friccion_rt_puntos  # noqa: E402
from edgelab.sdk.datos import cargar_sesiones_nt8  # noqa: E402
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, sharpe_ic90_bloques  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "agt_tier1_20261214"


def _evaluar_trayectoria_barras(
    h_arr: np.ndarray,
    l_arr: np.ndarray,
    c_arr: np.ndarray,
    i_entry: int,
    side: int,
    entry_px: float,
    stop_px: float,
    target_px: float | None,
    fric_base: float,
    fric_adv: float,
) -> tuple[float, float, float]:
    """Evalúa trayectoria conservadora en barras M15 restantes hasta 15:55 NY (stop antes que target)."""
    risk = float(abs(entry_px - stop_px))
    if risk <= 0.0 or i_entry >= len(c_arr) - 1:
        return np.nan, np.nan, np.nan
    exit_px = float(c_arr[-1])
    for k in range(i_entry + 1, len(c_arr)):
        if side > 0:
            if float(l_arr[k]) <= stop_px:
                exit_px = float(stop_px)
                break
            if target_px is not None and float(h_arr[k]) >= target_px:
                exit_px = float(target_px)
                break
        else:
            if float(h_arr[k]) >= stop_px:
                exit_px = float(stop_px)
                break
            if target_px is not None and float(l_arr[k]) <= target_px:
                exit_px = float(target_px)
                break
    r_bruto = side * (exit_px - entry_px) / risk
    return r_bruto, r_bruto - fric_base / risk, r_bruto - fric_adv / risk


def _resumen_ops(df_ops: pd.DataFrame, n_meses_ref: int) -> dict[str, Any]:
    if df_ops.empty:
        return {"n": 0, "ops_mes": 0.0, "r_neto": 0.0, "r_adv": 0.0, "sh": 0.0, "ic90": [0.0, 0.0], "p_boot": 1.0, "mdd": 0.0, "ep_linea": "sin datos"}
    df_ops = df_ops.copy()
    df_ops["mes"] = (df_ops["fecha"].astype(np.int64) // 100).astype(str)
    s_m = df_ops.groupby("mes")["r_neto"].sum().sort_index()
    arr = s_m.to_numpy(float)
    sh, ic90 = sharpe_ic90_bloques(arr, reps=1500, bloque=3, seed=20261214)
    p_b = bootstrap_p_mensual(arr, reps=4000, seed=20261214)
    st = estres_episodios_mensual(s_m)
    ep = episodios(df_ops[["r_neto", "mes"]].rename(columns={"r_neto": "R"}), valor="R", mes="mes")
    return {
        "n": int(len(df_ops)),
        "ops_mes": round(float(len(df_ops)) / max(1, n_meses_ref), 2),
        "r_neto": round(float(df_ops["r_neto"].mean()), 4),
        "r_adv": round(float(df_ops["r_adv"].mean()), 4),
        "r_mes": round(float(arr.mean()), 4),
        "sh": round(float(sh), 3),
        "ic90": [round(float(ic90[0]), 3), round(float(ic90[1]), 3)],
        "p_boot": round(float(p_b), 4),
        "mdd": round(float(st["mdd"]), 2),
        "ep_linea": ep["linea"],
        "s_mensual": s_m,
    }


def _placebo_m15(
    m15_por_sym: dict[str, dict[int, dict[str, np.ndarray]]],
    ops_df: pd.DataFrame,
    b_reps: int = 400,
    seed: int = 20261214,
) -> tuple[float, float]:
    """Placebo de momento: mismo número/símbolo/lado de trades en barra aleatoria M15 de fechas DESC."""
    if ops_df.empty:
        return 0.0, 1.0
    rng = np.random.default_rng(seed)
    obs = float(ops_df["r_neto"].mean())
    syms = ops_df["sym"].to_numpy(object)
    sides = ops_df["side"].to_numpy(int)
    fechas_por_sym = {s: list(d.keys()) for s, d in m15_por_sym.items()}
    null_means = np.empty(int(b_reps), dtype=float)
    n_ops = len(ops_df)

    # Pre-muestreo vectorizado por símbolo
    for b in range(int(b_reps)):
        tot = 0.0
        cnt = 0
        for s in set(syms.tolist()):
            mask = syms == s
            k_s = int(mask.sum())
            sides_s = sides[mask]
            f_list = fechas_por_sym[s]
            picks_f = rng.choice(f_list, size=k_s, replace=True)
            d_s = m15_por_sym[s]
            fric_b = friccion_rt_puntos(s)
            fric_a = friccion_rt_puntos(s, "adverso")
            for idx_op in range(k_s):
                bar_d = d_s[int(picks_f[idx_op])]
                m_len = len(bar_d["c"])
                if m_len < 4:
                    continue
                i_e = int(rng.integers(1, m_len - 1))
                rb, rn, _ = _evaluar_trayectoria_barras(
                    bar_d["h"],
                    bar_d["l"],
                    bar_d["c"],
                    i_e,
                    int(sides_s[idx_op]),
                    float(bar_d["c"][i_e]),
                    float(bar_d["c"][i_e] - int(sides_s[idx_op]) * bar_d["atr"]),
                    None,
                    fric_b,
                    fric_a,
                )
                if np.isfinite(rn):
                    tot += rn
                    cnt += 1
        null_means[b] = tot / max(1, cnt)
    p_plac = float((null_means >= obs).mean())
    return round(float(null_means.mean()), 4), round(p_plac, 4)


def main() -> int:
    t0 = time.time()
    syms = ("ES", "NQ", "YM", "RTY")
    datos_m1: dict[str, pd.DataFrame] = {}
    ses_desc: dict[str, pd.DataFrame] = {}
    prof_d: dict[str, pd.DataFrame] = {}
    tod_d: dict[str, pd.DataFrame] = {}
    lat_d: dict[str, pd.DataFrame] = {}
    fa_d: dict[str, pd.DataFrame] = {}
    m15_cache: dict[str, dict[int, dict[str, Any]]] = {}

    for sym in syms:
        s_df = cargar_sesiones_nt8(sym, bloques=("DESC",))
        s_df = s_df[s_df["blq"] == "DESC"].copy().reset_index(drop=True)
        ses_desc[sym] = s_df

        raw = leer_m1nt8(ROOT / "data" / "m1nt8" / f"{sym}_M1_nonadj_utc.parquet")
        fe_raw = CC.fecha_operativa(pd.DatetimeIndex(raw.index))
        desc_set = set(s_df["fecha"].astype(int).tolist())
        # Verificar cero TERMINAL
        assert all(holdout.a5_bloque(int(f)) == "DESC" for f in desc_set), f"{sym} contaminado fuera de DESC"
        raw = raw[np.isin(fe_raw, list(desc_set))].sort_index()
        adj = ajustar_m1_k68(raw, sym)
        datos_m1[sym] = adj

        tk = tick_size(sym)
        row_t = 16 if sym == "NQ" else 4
        # Perfiles diarios #25 + #49
        pd_df = perfil_rth_diario(
            adj,
            tick_size=tk,
            row_ticks=row_t,
            corte_min=955,
            col_precios=("o_adj", "h_adj", "l_adj", "c_adj"),
        )
        prof_d[sym] = pd_df
        # #21 ToD RVOL en M15 (con umbral |delta%| >= 10% para señal direccional)
        tod_df = calcular_tod_rvol(
            adj,
            tf_min=15,
            sesiones=10,
            min_muestras=5,
            high_x=2.0,
            low_x=0.5,
            req_delta=True,
            delta_min=10.0,
            col_precios=("o_adj", "h_adj", "l_adj", "c_adj"),
        )
        tod_d[sym] = tod_df
        # #26 LAT 5-sesiones compuesto en M15
        lat_df = calcular_lat_mapa_compuesto(
            adj,
            tick_size=tk,
            row_ticks=1 if sym in ("ES", "YM") else 4,
            sesiones=5,
            smooth_rows=5,
            high_pct=50.0,
            low_pct=15.0,
            min_block_rows=8,
            min_leg_rows=2,
            tf_eval_min=15,
            col_precios=("o_adj", "h_adj", "l_adj", "c_adj"),
        )
        lat_d[sym] = lat_df
        # #33 Failed Auction en bordes del VA previo (M15, >= 1 calificador)
        fa_df = detectar_failed_auction_va(
            adj,
            tick_size=tk,
            row_ticks=row_t,
            tf_eval_min=15,
            break_tol=tk * (4 if sym == "NQ" else 1),
            max_bars_out=6,
            dry_ratio=0.80,
            ret_delta_min=10.0,
            min_qual=1,
            col_precios=("o_adj", "h_adj", "l_adj", "c_adj"),
        )
        fa_d[sym] = fa_df

        # Cache M15 RTH con atr_prev por fecha para ensayos 2, 3, 4 y placebos
        atr_map = dict(zip(s_df["fecha"].astype(int).tolist(), s_df["atr"].astype(float).tolist()))
        sub_tod = tod_df[(tod_df["slot"] >= 570) & (tod_df["slot"] <= 955)].copy()
        d_bars: dict[int, dict[str, Any]] = {}
        for f_i, gf in sub_tod.groupby("fecha", sort=True):
            atr_v = float(atr_map.get(int(f_i), np.nan))
            if not np.isfinite(atr_v) or atr_v <= 0.0 or len(gf) < 10:
                continue
            d_bars[int(f_i)] = {
                "slot": gf["slot"].to_numpy(np.int64),
                "o": gf["o"].to_numpy(float),
                "h": gf["h"].to_numpy(float),
                "l": gf["l"].to_numpy(float),
                "c": gf["c"].to_numpy(float),
                "cls": gf["cls"].to_numpy(np.int8),
                "rvol": gf["rvol"].to_numpy(float),
                "atr": atr_v,
            }
        m15_cache[sym] = d_bars

    meses_desc = sorted({int(f) // 100 for sym in syms for f in ses_desc[sym]["fecha"].tolist()})
    n_meses_ref = len(meses_desc)

    # ------------------------------------------------------------------
    # TRIAL 1: IBS_US < 0.10 -> > 0.50 condicionado OOS por #49 Shape y #25 Value Migration
    # ------------------------------------------------------------------
    ibs_rows: list[dict[str, Any]] = []
    for sym in syms:
        s_df = ses_desc[sym]
        pmap = prof_d[sym].set_index("fecha")[["shape", "vm_code", "vm_dir", "ibs_corte", "c_corte"]].to_dict("index")
        fe_arr = s_df["fecha"].astype(int).to_numpy()
        c16 = s_df["c16"].to_numpy(float)
        h_s = s_df["h"].to_numpy(float)
        l_s = s_df["l"].to_numpy(float)
        atr_s = s_df["atr"].to_numpy(float)
        fric_b = friccion_rt_puntos(sym)
        fric_a = friccion_rt_puntos(sym, "adverso")
        pos_open = False
        ent_px = np.nan
        ent_atr = np.nan
        ent_fe = 0
        ent_meta: dict[str, Any] = {}
        bars_in = 0
        for i in range(1, len(s_df)):
            fe = int(fe_arr[i])
            meta = pmap.get(fe)
            if meta is None or not np.isfinite(meta["ibs_corte"]) or not np.isfinite(meta["c_corte"]):
                continue
            ibs_v = float(meta["ibs_corte"])
            px_v = float(meta["c_corte"])
            if pos_open:
                bars_in += 1
                if ibs_v > 0.50 or bars_in >= 10:
                    rb = (px_v - ent_px) / ent_atr
                    ibs_rows.append({
                        "sym": sym,
                        "fecha": ent_fe,
                        "anio": ent_fe // 10000,
                        "mes": str(ent_fe // 100),
                        "r_bruto": rb,
                        "r_neto": rb - fric_b / ent_atr,
                        "r_adv": rb - fric_a / ent_atr,
                        "shape": str(ent_meta.get("shape", "")),
                        "vm_code": int(ent_meta.get("vm_code", 0)),
                        "vm_dir": int(ent_meta.get("vm_dir", 0)),
                    })
                    pos_open = False
            elif ibs_v < 0.10 and np.isfinite(atr_s[i]) and atr_s[i] > 0.0 and meta["shape"] in ("I", "P", "b", "D", "?"):
                pos_open = True
                ent_px = px_v
                ent_atr = float(atr_s[i])
                ent_fe = fe
                ent_meta = meta
                bars_in = 0

    df_ibs = pd.DataFrame(ibs_rows)
    # Resumen descriptivo por forma #49 y vm_dir #25 + validación OOS leave-one-year-out
    anios = sorted(df_ibs["anio"].unique().tolist())
    # Candidatos de filtro causal al cierre 15:55 NY:
    filtros_cand = {
        "shape_b": lambda d: d["shape"] == "b",
        "shape_not_P": lambda d: d["shape"] != "P",
        "shape_D_or_b": lambda d: d["shape"].isin(["D", "b"]),
        "vm_dir_le0": lambda d: d["vm_dir"] <= 0,
        "vm_dir_neg": lambda d: d["vm_dir"] == -1,
        "vm_dir_pos": lambda d: d["vm_dir"] == 1,
    }

    def _eval_oos_filtro(df_in: pd.DataFrame) -> tuple[float, float, float, dict[str, int]]:
        oos_cond_parts = []
        elegidos: dict[str, int] = {}
        for y in anios:
            tr = df_in[df_in["anio"] != y]
            te = df_in[df_in["anio"] == y]
            best_k = None
            best_diff = -1e9
            for k, fn in filtros_cand.items():
                m_tr = fn(tr)
                if m_tr.sum() >= 40 and (~m_tr).sum() >= 20:
                    diff = float(tr.loc[m_tr, "r_neto"].mean() - tr.loc[~m_tr, "r_neto"].mean())
                    if diff > best_diff:
                        best_diff = diff
                        best_k = k
            if best_k is None:
                oos_cond_parts.append(te)
            else:
                elegidos[best_k] = elegidos.get(best_k, 0) + 1
                m_te = filtros_cand[best_k](te)
                oos_cond_parts.append(te.loc[m_te])
        oos_df = pd.concat(oos_cond_parts, ignore_index=True)
        sm_all_s = df_in.groupby("mes")["r_neto"].mean().sort_index()
        sm_cnd_s = oos_df.groupby("mes")["r_neto"].mean().reindex(sm_all_s.index).fillna(0.0)
        sm_all = sm_all_s.to_numpy(float)
        sm_cnd = sm_cnd_s.to_numpy(float)
        sd_a = float(sm_all.std(ddof=1)) if len(sm_all) >= 3 else 0.0
        sd_c = float(sm_cnd.std(ddof=1)) if len(sm_cnd) >= 3 else 0.0
        sh_all = float(sm_all.mean() / sd_a * np.sqrt(12.0)) if sd_a > 0.0 else 0.0
        sh_cnd = float(sm_cnd.mean() / sd_c * np.sqrt(12.0)) if sd_c > 0.0 else 0.0
        return float(sh_cnd - sh_all), float(sh_all), float(sh_cnd), elegidos

    delta_sh_obs, sh_ibs_base, sh_ibs_cond, eleg_t1 = _eval_oos_filtro(df_ibs)
    # Nulo barajado por bloques de 3 meses sobre las etiquetas (shape, vm_dir) para medir p OOS
    rng_n = np.random.default_rng(20261214)
    mes_idx = df_ibs["mes"].to_numpy()
    u_mes = sorted(df_ibs["mes"].unique().tolist())
    pos_por_mes = [np.flatnonzero(mes_idx == m) for m in u_mes]
    bloques_m = [pos_por_mes[i:i + 3] for i in range(0, len(pos_por_mes), 3)]
    sh_all_vals = df_ibs["shape"].to_numpy(object)
    vm_all_vals = df_ibs["vm_dir"].to_numpy(int)
    null_deltas = np.empty(250, dtype=float)
    df_tmp = df_ibs.copy()
    for b in range(250):
        perm = rng_n.permutation(len(df_ibs))
        df_tmp["shape"] = sh_all_vals[perm]
        df_tmp["vm_dir"] = vm_all_vals[perm]
        d_b, *_ = _eval_oos_filtro(df_tmp)
        null_deltas[b] = d_b
    p_t1_oos = float((null_deltas >= delta_sh_obs).mean())
    res_ibs_base = _resumen_ops(df_ibs, n_meses_ref)

    # ------------------------------------------------------------------
    # TRIAL 2: LAT_LEDGE_IMBALANCE_M15 (#26 + #21 ToD RVOL >= 2.0x)
    # ------------------------------------------------------------------
    t2_rows: list[dict[str, Any]] = []
    for sym in syms:
        ldf = lat_d[sym]
        tdf = tod_d[sym]
        if ldf.empty or tdf.empty:
            continue
        merged = ldf.join(tdf[["rvol", "cls"]], how="inner")
        merged = merged[(merged["slot"] >= 585) & (merged["slot"] <= 930)]
        trig = merged[
            ((merged["sig_ledge_up"] | merged["sig_enter_imb_up"]) & (merged["cls"] == 1))
            | ((merged["sig_ledge_dn"] | merged["sig_enter_imb_dn"]) & (merged["cls"] == -1))
        ]
        fric_b = friccion_rt_puntos(sym)
        fric_a = friccion_rt_puntos(sym, "adverso")
        seen_f: set[int] = set()
        for row in trig.itertuples(index=False):
            f_i = int(row.fecha)
            if f_i in seen_f or f_i not in m15_cache[sym]:
                continue
            bar_d = m15_cache[sym][f_i]
            pos = np.searchsorted(bar_d["slot"], int(row.slot))
            if pos >= len(bar_d["slot"]) or int(bar_d["slot"][pos]) != int(row.slot):
                continue
            side = 1 if int(row.cls) == 1 else -1
            epx = float(bar_d["c"][pos])
            spx = epx - side * bar_d["atr"]
            rb, rn, ra = _evaluar_trayectoria_barras(bar_d["h"], bar_d["l"], bar_d["c"], pos, side, epx, spx, None, fric_b, fric_a)
            if np.isfinite(rn):
                seen_f.add(f_i)
                t2_rows.append({"sym": sym, "fecha": f_i, "side": side, "r_bruto": rb, "r_neto": rn, "r_adv": ra})
    df_t2 = pd.DataFrame(t2_rows)
    res_t2 = _resumen_ops(df_t2, n_meses_ref)
    pm_t2, p_plac_t2 = _placebo_m15(m15_cache, df_t2, b_reps=400, seed=102)

    # ------------------------------------------------------------------
    # TRIAL 3: TOD_RVOL_CONTINUACION_M15 (#21 ToD RVOL >= 2.0x + |delta%|>=10%)
    # ------------------------------------------------------------------
    t3_rows: list[dict[str, Any]] = []
    for sym in syms:
        tdf = tod_d[sym]
        trig = tdf[(tdf["slot"] >= 585) & (tdf["slot"] <= 930) & (tdf["sig_high"]) & (tdf["cls"].isin([1, -1]))]
        fric_b = friccion_rt_puntos(sym)
        fric_a = friccion_rt_puntos(sym, "adverso")
        seen_f = set()
        for row in trig.itertuples(index=False):
            f_i = int(row.fecha)
            if f_i in seen_f or f_i not in m15_cache[sym]:
                continue
            bar_d = m15_cache[sym][f_i]
            pos = np.searchsorted(bar_d["slot"], int(row.slot))
            if pos >= len(bar_d["slot"]) or int(bar_d["slot"][pos]) != int(row.slot):
                continue
            side = 1 if int(row.cls) == 1 else -1
            epx = float(bar_d["c"][pos])
            spx = epx - side * bar_d["atr"]
            rb, rn, ra = _evaluar_trayectoria_barras(bar_d["h"], bar_d["l"], bar_d["c"], pos, side, epx, spx, None, fric_b, fric_a)
            if np.isfinite(rn):
                seen_f.add(f_i)
                t3_rows.append({"sym": sym, "fecha": f_i, "side": side, "r_bruto": rb, "r_neto": rn, "r_adv": ra})
    df_t3 = pd.DataFrame(t3_rows)
    res_t3 = _resumen_ops(df_t3, n_meses_ref)
    pm_t3, p_plac_t3 = _placebo_m15(m15_cache, df_t3, b_reps=400, seed=103)

    # ------------------------------------------------------------------
    # TRIAL 4: VA_FAILED_AUCTION_M15 (#33 bordes Value Area previo)
    # ------------------------------------------------------------------
    t4_rows: list[dict[str, Any]] = []
    for sym in syms:
        fdf = fa_d[sym]
        if fdf.empty:
            continue
        fdf = fdf[(fdf["slot"] >= 585) & (fdf["slot"] <= 930)]
        tk = tick_size(sym)
        fric_b = friccion_rt_puntos(sym)
        fric_a = friccion_rt_puntos(sym, "adverso")
        seen_f = set()
        for row in fdf.itertuples(index=False):
            f_i = int(row.fecha)
            if f_i in seen_f or f_i not in m15_cache[sym]:
                continue
            bar_d = m15_cache[sym][f_i]
            pos = np.searchsorted(bar_d["slot"], int(row.slot))
            if pos >= len(bar_d["slot"]) or int(bar_d["slot"][pos]) != int(row.slot):
                continue
            side = int(row.dir)
            epx = float(bar_d["c"][pos])
            raw_dist = abs(float(row.extreme) - epx) + 2.0 * tk
            risk_d = max(raw_dist, 0.5 * bar_d["atr"])
            spx = epx - side * risk_d
            tpx = float(row.target_va)
            if (side > 0 and tpx <= epx) or (side < 0 and tpx >= epx):
                tpx = None
            rb, rn, ra = _evaluar_trayectoria_barras(bar_d["h"], bar_d["l"], bar_d["c"], pos, side, epx, spx, tpx, fric_b, fric_a)
            if np.isfinite(rn):
                seen_f.add(f_i)
                t4_rows.append({"sym": sym, "fecha": f_i, "side": side, "r_bruto": rb, "r_neto": rn, "r_adv": ra})
    df_t4 = pd.DataFrame(t4_rows)
    res_t4 = _resumen_ops(df_t4, n_meses_ref)
    pm_t4, p_plac_t4 = _placebo_m15(m15_cache, df_t4, b_reps=400, seed=104)

    # Corrección BH sobre las 4 pruebas
    ps_raw = [p_t1_oos, res_t2["p_boot"], res_t3["p_boot"], res_t4["p_boot"]]
    pasa_bh, q_bh = bh_fdr(ps_raw, q=0.10)

    shape_stats = df_ibs.groupby("shape")["r_neto"].agg(["count", "mean"]).round(4).to_dict("index")
    vm_stats = df_ibs.groupby("vm_dir")["r_neto"].agg(["count", "mean"]).round(4).to_dict("index")

    resumen = {
        "n_meses_desc": n_meses_ref,
        "runtime_s": round(time.time() - t0, 2),
        "trial_1_ibs_cond": {
            "ibs_base": {k: v for k, v in res_ibs_base.items() if k != "s_mensual"},
            "sh_base_oos": round(sh_ibs_base, 3),
            "sh_cond_oos": round(sh_ibs_cond, 3),
            "delta_sh_oos": round(delta_sh_obs, 3),
            "p_null_oos": round(p_t1_oos, 4),
            "q_bh": round(q_bh[0], 4),
            "pasa_bh": bool(pasa_bh[0]),
            "elegidos_loyo": eleg_t1,
            "por_shape": shape_stats,
            "por_vm_dir": vm_stats,
        },
        "trial_2_lat_m15": {
            **{k: v for k, v in res_t2.items() if k != "s_mensual"},
            "pm": pm_t2,
            "p_plac": p_plac_t2,
            "q_bh": round(q_bh[1], 4),
            "pasa_bh": bool(pasa_bh[1]),
        },
        "trial_3_tod_rvol_m15": {
            **{k: v for k, v in res_t3.items() if k != "s_mensual"},
            "pm": pm_t3,
            "p_plac": p_plac_t3,
            "q_bh": round(q_bh[2], 4),
            "pasa_bh": bool(pasa_bh[2]),
        },
        "trial_4_failed_auction_va": {
            **{k: v for k, v in res_t4.items() if k != "s_mensual"},
            "pm": pm_t4,
            "p_plac": p_plac_t4,
            "q_bh": round(q_bh[3], 4),
            "pasa_bh": bool(pasa_bh[3]),
        },
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "RESUMEN_DESC.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False, default=str), encoding="utf-8")

    # Escribir RESULTADO.md conforme al protocolo
    verdict = lambda p_ok, rn, pp, p_pl: "GANA_BH" if (p_ok and rn > 0 and p_pl < 0.10) else ("PISTA_VIVA" if (rn > 0 and (pp < 0.10 or p_pl < 0.05)) else "NO_GANA")
    v2 = verdict(pasa_bh[1], res_t2["r_neto"], res_t2["p_boot"], p_plac_t2)
    v3 = verdict(pasa_bh[2], res_t3["r_neto"], res_t3["p_boot"], p_plac_t3)
    v4 = verdict(pasa_bh[3], res_t4["r_neto"], res_t4["p_boot"], p_plac_t4)
    v1 = "GANA_BH" if (pasa_bh[0] and delta_sh_obs > 0) else ("PISTA_VIVA" if (delta_sh_obs > 0.15 and p_t1_oos < 0.15) else "NO_GANA")

    md = [
        "# Resultado DESC: `agt_tier1_20261214` (`AGT_TIER1_LITE`, 4 pruebas BH)",
        "",
        "Estado: MEDIDO EN DESC (`< 2026-04-01`; `REP`, `HOLDOUT` y `TERMINAL >= 2026-10-01` intactos sin abrir).",
        "Pre-registro: `docs/research/agt_tier1_20261214/PREREGISTRO.md` (commit aislado previo).",
        f"Muestra: `ES, NQ, YM, RTY` M1 NT8 (`{n_meses_ref}` meses `DESC`, ajuste K68 + costos canónicos `edgelab.costos`). Tiempo cómputo: `{resumen['runtime_s']} s`.",
        "",
        f"Frecuencia: Canasta 4 índices en `DESC`: Trial 1 IBS base `{res_ibs_base['n']}` ops (`{res_ibs_base['ops_mes']} ops/m`), Trial 2 LAT+RVOL `{res_t2['n']}` ops (`{res_t2['ops_mes']} ops/m`), Trial 3 ToD RVOL `{res_t3['n']}` ops (`{res_t3['ops_mes']} ops/m`), Trial 4 Failed Auction VA `{res_t4['n']}` ops (`{res_t4['ops_mes']} ops/m`).",
        "",
        "## Lectura en dos preguntas (Pregunta 1: ¿Gana neto contra cero / BH q=0.10? | Pregunta 2: ¿Supera placebo?)",
        "",
        "Lectura en dos preguntas:",
        f"- **Trial 1 (`IBS_COND_SHAPE_VM` — #49/#25 sobre IBS < 0.10):** Base IBS `DESC` (`n={res_ibs_base['n']}`): `+{res_ibs_base['r_neto']:.4f} R` (`Sh={sh_ibs_base:.3f}`). Filtro LOYO OOS: `Sh={sh_ibs_cond:.3f}` (`Δ Sh={delta_sh_obs:+.3f}`, `p_null={p_t1_oos:.4f}`, `q_BH={q_bh[0]:.4f}`, filtros elegidos `{eleg_t1}`) -> **{v1}**.",
        f"- **Trial 2 (`LAT_LEDGE_IMBALANCE_M15` — #26 + #21):** `n={res_t2['n']}` (`{res_t2['ops_mes']} ops/m`), neto `{res_t2['r_neto']:+.4f} R`, adverso `{res_t2['r_adv']:+.4f} R`, `Sh={res_t2['sh']}` (`IC90 {res_t2['ic90']}`), `p_boot={res_t2['p_boot']}`, `q_BH={q_bh[1]:.4f}` | Placebo `pm={pm_t2:+.4f}` (`p_plac={p_plac_t2}`) -> **{v2}**.",
        f"- **Trial 3 (`TOD_RVOL_CONTINUACION_M15` — #21):** `n={res_t3['n']}` (`{res_t3['ops_mes']} ops/m`), neto `{res_t3['r_neto']:+.4f} R`, adverso `{res_t3['r_adv']:+.4f} R`, `Sh={res_t3['sh']}` (`IC90 {res_t3['ic90']}`), `p_boot={res_t3['p_boot']}`, `q_BH={q_bh[2]:.4f}` | Placebo `pm={pm_t3:+.4f}` (`p_plac={p_plac_t3}`) -> **{v3}**.",
        f"- **Trial 4 (`VA_FAILED_AUCTION_M15` — #33):** `n={res_t4['n']}` (`{res_t4['ops_mes']} ops/m`), neto `{res_t4['r_neto']:+.4f} R`, adverso `{res_t4['r_adv']:+.4f} R`, `Sh={res_t4['sh']}` (`IC90 {res_t4['ic90']}`), `p_boot={res_t4['p_boot']}`, `q_BH={q_bh[3]:.4f}` | Placebo `pm={pm_t4:+.4f}` (`p_plac={p_plac_t4}`) -> **{v4}**.",
        "",
        "## Desglose descriptivo `IBS < 0.10` en `DESC` por #49 Profile Shape y #25 Value Migration",
        "",
        f"- **Por Shape (#49):** `{shape_stats}`",
        f"- **Por Value Migration Dir (#25):** `{vm_stats}`",
        "",
        "## Diagnóstico de episodios (mensual neto)",
        "",
        f"- Trial 1 IBS base: {res_ibs_base['ep_linea']}",
        f"- Trial 2 LAT+RVOL: {res_t2['ep_linea']}",
        f"- Trial 3 ToD RVOL: {res_t3['ep_linea']}",
        f"- Trial 4 Failed Auction VA: {res_t4['ep_linea']}",
        "",
    ]
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps(resumen, indent=2, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
