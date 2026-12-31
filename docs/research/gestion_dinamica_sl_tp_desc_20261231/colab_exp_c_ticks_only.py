#!/usr/bin/env python3
"""Colab Fix-Check + Exp C:
1. Exact Exp C tick-by-tick parity audit (M1 analytical vs CME ticks, exact schema price_ticks * tick_size).
2. 100% ZERO-LEAK Fixed-Scheduled-Horizon re-check for ALL Time rules (T_* & TRED40/TGRN40) on Cohort 1
   native-stop strategies (replaces realized sale_ny with true scheduled exit clock time 15:55/16:30/08:20/etc.).

STRICTLY A5 DESC ONLY (< 2026-09-30T22:00:00Z). RAM-safe row-group streaming.
"""
from __future__ import annotations

import gc
import json
import math
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

import core_sltp as CS
from core_sltp import sim_trade_overlay_native, sim_trade_rule, sim_trade_ticks

TICK_SIZE = {"NQ": 0.25, "MNQ": 0.25, "ES": 0.25, "MES": 0.25, "YM": 1.0, "MYM": 1.0, "GC": 0.1, "MGC": 0.1}
MAP_ROOT = {"MNQ": "NQ", "NQ": "NQ", "MES": "ES", "ES": "ES", "MGC": "GC", "GC": "GC", "MYM": "YM", "YM": "YM"}

# Exact scheduled clock exit (HH:MM NY) for all strategies with native stops / early exits
SCHED_EXIT_HM = {
    "ORB_NQ": "15:55:00",
    "RUPTURA_PREVIA": "15:55:00",
    "BCE_SIGUE": "15:55:00",
    "IBS_SESION": "15:55:00",
    "TESOROS_FIN_MES": "15:55:00",
    "ORO_MADRUGADA": "16:30:00",
    "SIGUE_FED": "08:20:00",
    "PRE_FOMC": "13:55:00",
    "TESTIMONIO": "16:35:00",
    "SKEW25": "16:35:00",
    "PCR30": "16:35:00",
    "TERCER_VIERNES": "11:00:00",
    "C2VZ": "09:25:00",
}


def sched_exit_ns(strat: str, ymd: int, sal_ns_fallback: int) -> int:
    hm = SCHED_EXIT_HM.get(strat)
    if hm is None:
        return sal_ns_fallback
    y, m, d = ymd // 10000, (ymd // 100) % 100, ymd % 100
    ts = pd.Timestamp(f"{y:04d}-{m:02d}-{d:02d} {hm}")
    return int(ts.as_unit("ns").value)


def main() -> None:
    t0 = time.time()
    print("=== EXP C (EXACT SCHEMA) + FIXED-HORIZON ZERO-LEAK TIME RULE CHECK (DESC) ===", flush=True)

    strat_dir = Path("/content/estrategias")
    strat_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile("/content/estrategias.zip") as zf:
        zf.extractall(strat_dir)

    # Load ALL DESC trades in MOMENTUM_RUPTURA + native-stop C2VZ/IBS_SESION/SKEW25/PCR30 for fixed-horizon check
    check_strats = sorted(SCHED_EXIT_HM.keys())
    all_rows_2526 = []
    fix_rows = []
    for gz in sorted(strat_dir.glob("*.csv.gz")):
        nm = gz.name.replace(".csv.gz", "")
        if nm in CS.EXCL_STRATS:
            continue
        df = pd.read_csv(gz)
        df["ymd"] = df["sesion"].astype(int)
        df = df[(df["ymd"] >= 20060101) & (df["ymd"] < CS.HOLDOUT_PRIMERA_SESION_INT)]
        df = df[df["ymd"].map(CS.a5_bloque) == "DESC"].copy()
        if df.empty:
            continue
        ent_ns = pd.DatetimeIndex(pd.to_datetime(df["entra_ny"])).as_unit("ns").asi8
        sal_ns = pd.DatetimeIndex(pd.to_datetime(df["sale_ny"])).as_unit("ns").asi8
        for idx, r in enumerate(df.itertuples(index=False)):
            rp = float(r.R_puntos)
            if rp <= 0:
                continue
            mkt = str(r.mercado)
            ym = int(r.ymd)
            en = int(ent_ns[idx])
            sn = int(sal_ns[idx])
            if nm in check_strats:
                fix_rows.append({
                    "strat": nm,
                    "arch": "MOMENTUM_RUPTURA" if nm in CS.MOMENTUM_SET else "REVERSION_MIEDO",
                    "mkt": mkt, "ymd": ym,
                    "side": 1 if r.lado == "COMPRA" else -1,
                    "p0": float(r.precio_entrada), "r_pts": rp, "costo": float(r.costo),
                    "ent_ns": en, "sal_sched_ns": max(en + 60_000_000_000, sched_exit_ns(nm, ym, sn)),
                })
            if ym >= 20250101 and mkt in ("NQ", "ES", "YM", "GC"):
                all_rows_2526.append({
                    "strat": nm, "mkt": mkt, "ymd": ym,
                    "side": 1 if r.lado == "COMPRA" else -1,
                    "p0": float(r.precio_entrada), "r_pts": rp,
                    "ent_ns": en, "sal_ns": sn,
                })

    tdf_2526 = pd.DataFrame(all_rows_2526)
    tdf_fix = pd.DataFrame(fix_rows)
    print(f"[DATA] ExpC cands={len(tdf_2526)} ({tdf_2526['mkt'].value_counts().to_dict()}) | Fixed-Horizon Time-Rule check={len(tdf_fix)}", flush=True)

    subset_rules = [
        (0, "BASE"),
        (3, "P_SL2TP_BE_50"),
        (8, "P_TP2SL_BE_50"),
        (11, "P_DUAL_SHRINK05_TIGHT05"),
        (19, "V_ADV_TP_SHRINK_NORM"),
        (23, "V_DUAL_NORM"),
    ]
    time_rids = [0, 13, 14, 15, 16, 17, 18]  # BASE + 6 Time rules
    time_ov_m = [0, 4, 9]  # BASE, TRED40, TGRN40

    m1_dir = Path("/content/m1_expc")
    by_mkt: dict[str, list[dict]] = {}
    fix_tp2_res = []
    fix_ov_res = []
    fix_meta = []

    mkts_all = sorted(set(tdf_2526["mkt"].unique()) | set(tdf_fix["mkt"].unique()))
    for mkt in mkts_all:
        slug, fname = CS.M1_SOURCE[mkt]
        fp = CS.dl_file(slug, fname, m1_dir / mkt)
        ny_ns, o, h, l, c, v = CS.leer_m1nt8(fp)

        # 1. Fixed-horizon zero-leak time rule check
        subf = tdf_fix[tdf_fix["mkt"] == mkt].reset_index(drop=True)
        if not subf.empty:
            ei = np.searchsorted(ny_ns, subf["ent_ns"].to_numpy(np.int64), side="left")
            si = np.searchsorted(ny_ns, subf["sal_sched_ns"].to_numpy(np.int64), side="left")
            for k, row in enumerate(subf.itertuples(index=False)):
                ie, isf = int(ei[k]), int(si[k])
                if ie >= len(ny_ns) or isf >= len(ny_ns) or isf <= ie:
                    continue
                if abs(int(ny_ns[ie]) - row.ent_ns) > 10 * 60 * 1_000_000_000:
                    continue
                if abs(0.5 * (o[ie] + c[ie]) - row.p0) / row.r_pts > 0.75:
                    continue
                rr_t = [sim_trade_rule(o, h, l, c, v, ie, isf, row.side, row.p0, row.r_pts, 2.0, 100.0, rid)[0] for rid in time_rids]
                rr_o = [sim_trade_overlay_native(o, h, l, c, v, ie, isf, row.side, row.p0, row.r_pts, 100.0, md) for md in time_ov_m]
                fix_tp2_res.append(rr_t)
                fix_ov_res.append(rr_o)
                fix_meta.append({"strat": row.strat, "arch": row.arch, "mkt": mkt, "ymd": row.ymd, "costo": row.costo})

        # 2. Exp C M1 prep for 2025-2026
        sub = tdf_2526[tdf_2526["mkt"] == mkt].sort_values(["strat", "ent_ns"]).reset_index(drop=True)
        if not sub.empty:
            e_idx = np.searchsorted(ny_ns, sub["ent_ns"].to_numpy(np.int64), side="left")
            s_idx = np.searchsorted(ny_ns, sub["sal_ns"].to_numpy(np.int64), side="left")
            hist_w: dict[str, list[float]] = {}
            recs = []
            for k, row in enumerate(sub.itertuples(index=False)):
                ie, isf = int(e_idx[k]), int(s_idx[k])
                if ie >= len(ny_ns) or isf >= len(ny_ns) or isf <= ie:
                    continue
                if abs(int(ny_ns[ie]) - row.ent_ns) > 10 * 60 * 1_000_000_000:
                    continue
                if abs(0.5 * (o[ie] + c[ie]) - row.p0) / row.r_pts > 0.75:
                    continue
                hw = hist_w.setdefault(row.strat, [])
                if len(hw) >= 5:
                    v_ref = float(np.median(hw[-20:]))
                else:
                    j0 = max(0, ie - 2000)
                    med_bv = float(np.median(v[j0:ie])) if ie > j0 else 10.0
                    v_ref = max(1.0, med_bv * math.sqrt(max(1.0, float(isf - ie + 1))) * 2.0)
                rm = {}
                w_a = w_f = v_a = v_f = 0.0
                for rid, rname in subset_rules:
                    rr, _, _, wa, wf, va, vf = sim_trade_rule(
                        o, h, l, c, v, ie, isf, row.side, row.p0, row.r_pts, 2.0, v_ref, rid
                    )
                    rm[rname] = float(rr)
                    if rid == 0:
                        w_a, w_f, v_a, v_f = float(wa), float(wf), float(va), float(vf)
                hw.append(max(1.0, 0.5 * (w_a + w_f)))
                recs.append({
                    "strat": row.strat, "mkt": mkt, "ymd": row.ymd, "side": row.side,
                    "p0": row.p0, "r_pts": row.r_pts, "ent_ns": row.ent_ns, "sal_ns": row.sal_ns,
                    "v_ref": v_ref, "w_adv_m1": w_a, "w_fav_m1": w_f, "v_adv_m1": v_a, "v_fav_m1": v_f,
                    "r_m1": rm,
                })
            by_mkt[mkt] = recs
            print(f"  [M1] {mkt}: expc={len(recs)} | fix_ok", flush=True)
        del ny_ns, o, h, l, c, v
        fp.unlink(missing_ok=True)
        gc.collect()

    # Summarize zero-leak Fixed-Horizon Time Rules
    fm_df = pd.DataFrame(fix_meta)
    ftp2 = np.array(fix_tp2_res, np.float64)
    fov = np.array(fix_ov_res, np.float64)
    fix_summary = {}
    for gname, mask in (
        ("ALL_13_SCHED", np.ones(len(fm_df), bool)),
        ("MOMENTUM_RUPTURA", (fm_df["arch"] == "MOMENTUM_RUPTURA").to_numpy()),
        ("PROP_B2_LIMPIA", fm_df["strat"].isin(CS.PROP_B2_SET).to_numpy()),
    ):
        days_g = fm_df.loc[mask, "ymd"].to_numpy(np.int64)
        co_g = fm_df.loc[mask, "costo"].to_numpy(np.float64)
        tp2_out = {}
        for idx_r, rid in enumerate(time_rids):
            if rid == 0:
                continue
            d_r = ftp2[mask, idx_r] - ftp2[mask, 0]
            st = CS.paired_stats_by_day(d_r, days_g)
            sh = CS.delta_sharpe_boot(ftp2[mask, 0] - co_g, ftp2[mask, idx_r] - co_g, days_g, n_boot=1000, seed=90 + rid)
            tp2_out[CS.RULE_NAMES[rid]] = {"dr_mean": st["mean"], "t_cl": st["t_cl"], "dsh": sh["dsh"], "dsh_ci95": [sh["ci95_lo"], sh["ci95_hi"]]}
        ov_out = {}
        for idx_m, md in enumerate(time_ov_m):
            if md == 0:
                continue
            d_o = fov[mask, idx_m] - fov[mask, 0]
            st = CS.paired_stats_by_day(d_o, days_g)
            sh = CS.delta_sharpe_boot(fov[mask, 0] - co_g, fov[mask, idx_m] - co_g, days_g, n_boot=1000, seed=190 + md)
            ov_out[CS.OVERLAY_NAMES[md]] = {"dr_mean": st["mean"], "t_cl": st["t_cl"], "dsh": sh["dsh"], "dsh_ci95": [sh["ci95_lo"], sh["ci95_hi"]]}
        fix_summary[gname] = {"n": int(mask.sum()), "tp2_time_rules": tp2_out, "ov_time_rules": ov_out}
    print("[FIXED-HORIZON ZERO-LEAK TIME CHECK]:", json.dumps(fix_summary, indent=2), flush=True)

    # Stream canonical ticks using EXACT schema (price_ticks * tick_size)
    t_slug = "nicolasbuttaro/edgelab-ticks-nt8-canonical"
    t_files = CS.list_all_kaggle_files(t_slug)
    parquets = [f for f in t_files if f.lower().endswith(".parquet")]
    cand_files = []
    for f in parquets:
        bn = Path(f).name.upper()
        if "_12-26_" in bn:
            continue
        for pref, mkt in MAP_ROOT.items():
            if bn.startswith(pref + "_") or bn.startswith(pref + " "):
                cand_files.append((mkt, pref, f))
                break
    print(f"  [TICKS] {len(cand_files)} pre-holdout contract files", flush=True)

    tick_dir = Path("/content/ticks_expc")
    tick_pairs = []
    tick_type_seen = {}
    for mkt_t, pref, tf in cand_files:
        cands = by_mkt.get(mkt_t, [])
        if not cands:
            continue
        tsz = TICK_SIZE[pref]
        print(f"  DL {tf} ({mkt_t}, tick_size={tsz}, {len(cands)} cands)...", flush=True)
        lp = CS.dl_file(t_slug, tf, tick_dir / mkt_t)
        pf = pq.ParquetFile(lp)
        use_cols = [c for c in ("ts_utc_ns", "price_ticks", "volume", "tick_type") if c in pf.schema_arrow.names]
        win_pad = 60 * 1_000_000_000
        e_arr = np.array([x["ent_ns"] for x in cands], np.int64)
        s_arr = np.array([x["sal_ns"] for x in cands], np.int64)
        buf_t: dict[int, list[np.ndarray]] = {}
        buf_p: dict[int, list[np.ndarray]] = {}
        buf_v: dict[int, list[np.ndarray]] = {}

        for rg in range(pf.num_row_groups):
            tbl = pf.read_row_group(rg, columns=use_cols)
            ts_raw = tbl.column("ts_utc_ns").to_numpy(zero_copy_only=False).astype(np.int64)
            ok = ts_raw < CS.HOLDOUT_APERTURA_UTC_NS
            if "tick_type" in use_cols and mkt_t not in tick_type_seen:
                tt = tbl.column("tick_type").to_pandas().astype(str).to_numpy()
                uniq_tt, cnt_tt = np.unique(tt[:min(len(tt), 50000)], return_counts=True)
                tick_type_seen[mkt_t] = {str(a): int(b) for a, b in zip(uniq_tt, cnt_tt)}
            vl_rg_all = tbl.column("volume").to_numpy(zero_copy_only=False).astype(np.float64)
            ok = ok & np.isfinite(vl_rg_all) & (vl_rg_all > 0)
            if not ok.any():
                del tbl, ts_raw, vl_rg_all
                continue
            ts_ok = ts_raw[ok]
            ny_rg = pd.DatetimeIndex(pd.to_datetime(ts_ok, unit="ns", utc=True)).tz_convert("America/New_York").tz_localize(None).as_unit("ns").asi8
            rg_min, rg_max = int(ny_rg.min()), int(ny_rg.max())
            hits = np.nonzero((s_arr + win_pad >= rg_min) & (e_arr - win_pad <= rg_max))[0]
            if len(hits) == 0:
                del tbl, ts_raw, vl_rg_all, ts_ok, ny_rg
                continue
            px_rg = tbl.column("price_ticks").to_numpy(zero_copy_only=False).astype(np.float64)[ok] * tsz
            vl_rg = vl_rg_all[ok]
            for hi in hits:
                mw = (ny_rg >= e_arr[hi] - win_pad) & (ny_rg <= s_arr[hi] + win_pad)
                if mw.any():
                    buf_t.setdefault(int(hi), []).append(ny_rg[mw])
                    buf_p.setdefault(int(hi), []).append(px_rg[mw])
                    buf_v.setdefault(int(hi), []).append(vl_rg[mw])
            del tbl, ts_raw, vl_rg_all, ts_ok, ny_rg, px_rg, vl_rg

        mc = 0
        for hi, tparts in buf_t.items():
            info = cands[hi]
            ny_t = np.concatenate(tparts)
            px_a = np.concatenate(buf_p[hi])
            vl_a = np.concatenate(buf_v[hi])
            ord_i = np.argsort(ny_t, kind="mergesort")
            ny_t = ny_t[ord_i]
            px_a = np.ascontiguousarray(px_a[ord_i])
            vl_a = np.ascontiguousarray(vl_a[ord_i])
            i0 = int(np.searchsorted(ny_t, info["ent_ns"], side="left"))
            i1 = int(np.searchsorted(ny_t, info["sal_ns"], side="right")) - 1
            if i0 >= len(ny_t) or i1 <= i0 + 5:
                continue
            if abs(px_a[i0] - info["p0"]) / info["r_pts"] > 0.50:
                continue
            if abs(ny_t[i0] - info["ent_ns"]) > 60 * 1_000_000_000:
                continue
            rec = {
                "strat": info["strat"], "mkt": mkt_t, "ymd": info["ymd"],
                "pref": pref, "n_ticks": int(i1 - i0 + 1),
                "w_adv_m1": info["w_adv_m1"], "w_fav_m1": info["w_fav_m1"],
                "v_adv_m1": info["v_adv_m1"], "v_fav_m1": info["v_fav_m1"],
            }
            for rid, rname in subset_rules:
                rt, wa_t, wf_t, va_t, vf_t = sim_trade_ticks(
                    px_a, vl_a, i0, i1, info["side"], info["p0"], info["r_pts"], 2.0, info["v_ref"], rid
                )
                rec[f"dr_tk_{rname}"] = float(rt)
                rec[f"dr_m1_{rname}"] = info["r_m1"][rname]
                if rid == 0:
                    rec["w_adv_tk"] = float(wa_t)
                    rec["w_fav_tk"] = float(wf_t)
                    rec["v_adv_tk"] = float(va_t)
                    rec["v_fav_tk"] = float(vf_t)
            tick_pairs.append(rec)
            mc += 1
        print(f"    -> matched {mc} trades tick-by-tick", flush=True)
        del pf, buf_t, buf_p, buf_v
        lp.unlink(missing_ok=True)
        gc.collect()

    out_fp = Path("/content/exp_c_tick_parity.json")
    if len(tick_pairs) >= 10:
        tp = pd.DataFrame(tick_pairs)
        tp["hv_ratio"] = np.abs(np.log((tp["v_adv_tk"] + tp["v_fav_tk"] + 1.0) / (tp["v_adv_m1"] + tp["v_fav_m1"] + 1.0)))
        tp = tp.sort_values("hv_ratio").drop_duplicates(subset=["strat", "mkt", "ymd"]).reset_index(drop=True)
        tp["sh_adv_m1"] = tp["w_adv_m1"] / (tp["w_adv_m1"] + tp["w_fav_m1"] + 1e-12)
        tp["sh_adv_tk"] = tp["w_adv_tk"] / (tp["w_adv_tk"] + tp["w_fav_tk"] + 1e-12)
        tp["sh_fav_m1"] = tp["w_fav_m1"] / (tp["w_adv_m1"] + tp["w_fav_m1"] + 1e-12)
        tp["sh_fav_tk"] = tp["w_fav_tk"] / (tp["w_adv_tk"] + tp["w_fav_tk"] + 1e-12)

        hv_corr = {}
        for col_b in ("w_adv", "w_fav", "v_adv", "v_fav", "sh_adv", "sh_fav"):
            a = tp[f"{col_b}_m1"].to_numpy(float)
            b = tp[f"{col_b}_tk"].to_numpy(float)
            ok_ab = (a > 0) | (b > 0)
            if ok_ab.sum() >= 5:
                sp = float(pd.Series(a[ok_ab]).corr(pd.Series(b[ok_ab]), method="spearman"))
                pe = float(np.corrcoef(a[ok_ab], b[ok_ab])[0, 1]) if (a[ok_ab].std() > 0 and b[ok_ab].std() > 0) else 0.0
                if col_b.startswith("sh_"):
                    mae_v = float(np.median(np.abs(a[ok_ab] - b[ok_ab])))
                    hv_corr[col_b] = {"spearman": round(sp, 4), "pearson": round(pe, 4), "med_abs_err": round(mae_v, 4)}
                else:
                    sc = float(np.median(a[ok_ab] / np.maximum(b[ok_ab], 1.0)))
                    b_sc = b[ok_ab] * sc
                    rel_mae = float(np.median(np.abs(a[ok_ab] - b_sc) / np.maximum(a[ok_ab], 1.0)))
                    hv_corr[col_b] = {"spearman": round(sp, 4), "pearson": round(pe, 4), "scale_m1_over_tk": round(sc, 3), "med_rel_err_scaled": round(rel_mae, 4)}

        rule_par = {}
        bt = tp["dr_tk_BASE"].to_numpy(float)
        bm = tp["dr_m1_BASE"].to_numpy(float)
        for _, rname in subset_rules:
            tv = tp[f"dr_tk_{rname}"].to_numpy(float)
            mv = tp[f"dr_m1_{rname}"].to_numpy(float)
            dt = tv - bt
            dm = mv - bm
            rule_par[rname] = {
                "mean_r_tk": round(float(tv.mean()), 4),
                "mean_r_m1": round(float(mv.mean()), 4),
                "mean_diff_tk": round(float(dt.mean()), 4),
                "mean_diff_m1": round(float(dm.mean()), 4),
                "mean_abs_gap_dr": round(float(np.abs(dt - dm).mean()), 4),
                "corr_tk_m1": round(float(np.corrcoef(tv, mv)[0, 1]) if (tv.std() > 0 and mv.std() > 0) else 0.0, 4),
            }
        tick_res = {
            "status": "OK",
            "n_trades_matched": int(len(tp)),
            "markets": tp["mkt"].value_counts().to_dict(),
            "tick_type_seen": tick_type_seen,
            "note_scale": "Micro ticks (MES/MNQ/MGC/MYM) matched to mini M1 (ES/NQ/GC/YM) by exact price_ticks * tick_size; Spearman & sh_adv/sh_fav are scale-invariant.",
            "hv_m1_vs_tick_corr": hv_corr,
            "rule_parity_tick_vs_m1": rule_par,
        }
    else:
        tick_res = {"status": "LOW_OVERLAP", "n_trades_matched": int(len(tick_pairs)), "tick_type_seen": tick_type_seen}

    res = {
        "generado_utc": pd.Timestamp.now("UTC").isoformat(),
        "elapsed_s": round(time.time() - t0, 1),
        "fixed_horizon_zero_leak_time_check": fix_summary,
        "exp_c_tick_parity": tick_res,
    }
    out_fp.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[SAVED] {out_fp} tick_status={tick_res['status']} n={tick_res['n_trades_matched']} in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
