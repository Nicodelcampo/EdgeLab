#!/usr/bin/env python3
"""Colab Study — Cohorte 2 (Universo Ampliado: 27/27 oficiales + FundedSync 15 modulos x 4 indices
+ ATH 9 plantillas + ORB_5M x 4 indices). Incluye explicitamente estrategias POSITIVAS EN BRUTO Y NO EN NETO.

STRICTLY A5 DESC ONLY (< 2026-09-30T22:00:00Z).
Reutiliza exactamente el simulador causal Numba verificado por Martingala (core_sltp.py).
"""
from __future__ import annotations

import gc
import json
import math
import time
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

import core_sltp as CS
from core_sltp import sim_trade_all_rules, sim_trade_overlay_native

try:
    from numba import njit
except ImportError:
    def njit(*args, **kwargs):
        def deco(fn):
            return fn
        return deco(args[0]) if (args and callable(args[0])) else deco

# Canonical round-trip costs from edgelab.costos.friccion_rt_puntos(sym, 'base')
FRIC_RT_PTS = {
    "NQ": 1.5455,
    "ES": 0.8877,
    "YM": 5.052,
    "RTY": 0.4436,
    "GC": 0.605,
    "HG": 0.002169,
    "SI": 0.02277,
    "6J": 1.9636e-6,
}

M1_SOURCE_C2 = {
    **CS.M1_SOURCE,
    "6J": ("nicolasbuttaro/edgelab-nt8-m1-6j-nkd", "6J_M1_nonadj_utc.parquet"),
}

ATH_LIST = [
    ("FRMS-NQ", "NQ"),
    ("FURETEST-ES", "ES"),
    ("GOLONG-NQ", "NQ"),
    ("TJR-NQ", "NQ"),
    ("ATREXP-GC", "GC"),
    ("DONCH-GC", "GC"),
    ("RSIEMA-NQ", "NQ"),
    ("TT-NQ", "NQ"),
    ("TT-YM", "YM"),
]


@njit(cache=False)
def _batch_sim_rules(o, h, l, c, v, ie_arr, if_arr, side_arr, p0_arr, rpts_arr, vref_arr, tp_m):
    m = len(ie_arr)
    out = np.zeros((m, 25), np.float64)
    row = np.empty(25, np.float64)
    for k in range(m):
        sim_trade_all_rules(
            o, h, l, c, v, ie_arr[k], if_arr[k], side_arr[k], p0_arr[k], rpts_arr[k], tp_m, vref_arr[k], row
        )
        for j in range(25):
            out[k, j] = row[j]
    return out


@njit(cache=False)
def _batch_sim_overlay(o, h, l, c, v, ie_arr, if_arr, side_arr, p0_arr, rpts_arr, vref_arr, n_ov):
    m = len(ie_arr)
    out = np.zeros((m, n_ov), np.float64)
    for k in range(m):
        for md in range(n_ov):
            out[k, md] = sim_trade_overlay_native(
                o, h, l, c, v, ie_arr[k], if_arr[k], side_arr[k], p0_arr[k], rpts_arr[k], vref_arr[k], md
            )
    return out


@njit(cache=False)
def _batch_bar_vol_sum(v, ie_arr, if_arr):
    m = len(ie_arr)
    out = np.zeros(m, np.float64)
    n = len(v)
    for k in range(m):
        a = ie_arr[k]
        b = if_arr[k]
        if b >= n:
            b = n - 1
        s = 0.0
        for i in range(a, b + 1):
            s += v[i]
        out[k] = s
    return out


def compute_daily_atr20_causal(ny_ns: np.ndarray, h: np.ndarray, l: np.ndarray) -> dict[int, float]:
    """Strictly causal ATR20 (shift(1)!) keyed by NY calendar YYYYMMDD."""
    dt_ny = pd.DatetimeIndex(ny_ns)
    # RTH-ish full day range grouped by calendar date (NY)
    ymd = (dt_ny.year * 10000 + dt_ny.month * 100 + dt_ny.day).to_numpy(np.int64)
    df_d = pd.DataFrame({"ymd": ymd, "h": h, "l": l}).groupby("ymd", sort=True).agg(hi=("h", "max"), lo=("l", "min"))
    rng = (df_d["hi"] - df_d["lo"]).replace(0.0, np.nan)
    atr20 = rng.rolling(20, min_periods=10).mean().shift(1)
    return {int(k): float(val) for k, val in atr20.dropna().items() if np.isfinite(val) and val > 0}


def build_orb5m_trades(mkt: str, ny_ns: np.ndarray, o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray) -> list[dict]:
    """Causal ORB 5-min (Zarattini-Aziz, F-ORB5-BRUTO-ESTABLE) on DESC days only."""
    dt_ny = pd.DatetimeIndex(ny_ns)
    ymd_arr = (dt_ny.year * 10000 + dt_ny.month * 100 + dt_ny.day).to_numpy(np.int64)
    hm_arr = (dt_ny.hour * 60 + dt_ny.minute).to_numpy(np.int32)
    # Keep RTH bars 09:30..15:55
    mask_rth = (hm_arr >= 570) & (hm_arr <= 955)
    idxs = np.nonzero(mask_rth)[0]
    if len(idxs) == 0:
        return []
    ymd_r = ymd_arr[idxs]
    hm_r = hm_arr[idxs]
    # Group indices by ymd
    chg = np.nonzero(np.diff(ymd_r) != 0)[0] + 1
    starts = np.concatenate(([0], chg))
    ends = np.concatenate((chg, [len(ymd_r)]))
    out = []
    fric = FRIC_RT_PTS[mkt]
    for s0, e0 in zip(starts, ends):
        ymd = int(ymd_r[s0])
        if ymd < 20060101 or ymd >= CS.HOLDOUT_PRIMERA_SESION_INT or CS.a5_bloque(ymd) != "DESC":
            continue
        sub_i = idxs[s0:e0]
        sub_hm = hm_r[s0:e0]
        m_or = (sub_hm >= 570) & (sub_hm <= 574)
        if m_or.sum() < 4:
            continue
        or_hi = float(np.max(h[sub_i[m_or]]))
        or_lo = float(np.min(l[sub_i[m_or]]))
        r_pts = or_hi - or_lo
        if r_pts <= 1e-6:
            continue
        # Exit bar: last bar <= 15:55 (955)
        isf = int(sub_i[-1])
        # First breakout bar in 09:35..11:00 (575..660)
        m_brk = (sub_hm >= 575) & (sub_hm <= 660)
        brk_i = sub_i[m_brk]
        side = 0
        ie = -1
        p0 = 0.0
        for bi in brk_i:
            hit_up = h[bi] >= or_hi
            hit_dn = l[bi] <= or_lo
            if hit_up and hit_dn:
                break  # ambiguous bar, skip day
            if hit_up:
                side = 1
                ie = int(bi)
                p0 = max(float(o[bi]), or_hi)
                break
            if hit_dn:
                side = -1
                ie = int(bi)
                p0 = min(float(o[bi]), or_lo)
                break
        if side == 0 or ie >= isf:
            continue
        # Use stop distance = r_pts (opposite edge of 5m OR)
        out.append({
            "source": "ORB_5M_4",
            "series": f"ORB_5M|{mkt}",
            "strat": "ORB_5M",
            "mkt": mkt,
            "ymd": ymd,
            "ie": ie,
            "isf": isf,
            "side": side,
            "p0": p0,
            "r_pts": r_pts,
            "costo": fric / r_pts,
        })
    return out


def summarize_subset(
    meta: pd.DataFrame, r_tp2: np.ndarray, r_tp1: np.ndarray, r_ov: np.ndarray, label: str, n_perms: int = 10000
) -> dict:
    if len(meta) < 20:
        return {"label": label, "n_trades": int(len(meta)), "skip": True}
    base_br = r_tp2[:, 0]
    costo = meta["costo"].to_numpy(np.float64)
    days = meta["ymd"].to_numpy(np.int64)
    years = (days // 10000).astype(np.int64)
    sers = meta["series"].to_numpy(str)
    uniq_sers = sorted(set(sers.tolist()))
    uniq_days, day_inv = np.unique(days, return_inverse=True)
    n_days = len(uniq_days)

    # Equal-weight-per-series base & net
    ser_base_br = {s: float(base_br[sers == s].mean()) for s in uniq_sers}
    ser_base_net = {s: float((base_br[sers == s] - costo[sers == s]).mean()) for s in uniq_sers}
    n_sers = len(uniq_sers)

    # Max-null on TP=2R (24 rules, day-clustered sums)
    day_mat = np.zeros((n_days, CS.N_RULES - 1), dtype=np.float64)
    for rid in range(1, CS.N_RULES):
        np.add.at(day_mat[:, rid - 1], day_inv, r_tp2[:, rid] - base_br)
    obs_t_arr, max_null = CS._max_null_sign_flip(day_mat, n_perms, seed=20261231 + n_sers * 31 + len(meta) % 997)
    q95 = float(np.quantile(max_null, 0.95))
    q99 = float(np.quantile(max_null, 0.99))

    # Also build equal-weight-per-series t-stat via day-clustered series averages? Keep both trade-pool and eqw_ser mean.
    base_net = base_br - costo
    rules_tp2 = []
    for rid in range(1, CS.N_RULES):
        nm = CS.RULE_NAMES[rid]
        diff = r_tp2[:, rid] - base_br
        mod_net = r_tp2[:, rid] - costo
        st = CS.paired_stats_by_day(diff, days)
        t_null = float(obs_t_arr[rid - 1])
        p_max = float((1 + int((max_null >= abs(t_null)).sum())) / (n_perms + 1))

        ser_diffs = []
        rescued_to_pos = 0
        rescued_sig = 0
        for s in uniq_sers:
            m = sers == s
            d_s = float(diff[m].mean())
            ser_diffs.append(d_s)
            rn_s = float(mod_net[m].mean())
            if ser_base_net[s] <= 0.0 and rn_s > 0.0:
                rescued_to_pos += 1
                st_s = CS.paired_stats_by_day(mod_net[m], days[m])
                if st_s["t_cl"] > 1.65:
                    rescued_sig += 1
        eqw_dr = float(np.mean(ser_diffs))
        breadth_pos = sum(1 for x in ser_diffs if x > 0.0)

        # LOSO (drop one series)
        tot_s = float(diff.sum())
        tot_n = len(diff)
        loso_min = float(min((tot_s - float(diff[sers == s].sum())) / max(1, tot_n - int((sers == s).sum())) for s in uniq_sers)) if n_sers > 1 else st["mean"]
        yr_pos = sum(1 for y in sorted(set(years.tolist())) if (years == y).sum() >= 20 and float(diff[years == y].mean()) > 0.0)
        yr_tot = sum(1 for y in sorted(set(years.tolist())) if (years == y).sum() >= 20)
        sh = CS.delta_sharpe_boot(base_net, mod_net, days, n_boot=1000, seed=500 + rid)

        rules_tp2.append({
            "rule": nm,
            "family": CS.RULE_FAMILY[nm],
            "dr_mean": st["mean"],
            "t_cl_trade": st["t_cl"],
            "t_day_sum": round(t_null, 3),
            "p_max_null": round(p_max, 5),
            "sig_q95": bool(abs(t_null) > q95),
            "mde80": st["mde80"],
            "eqw_series_dr": round(eqw_dr, 5),
            "breadth_pos": f"{breadth_pos}/{n_sers}",
            "rescued_net_pos": f"{rescued_to_pos}/{sum(1 for v in ser_base_net.values() if v <= 0.0)}",
            "rescued_t165": int(rescued_sig),
            "loso_min_dr": round(loso_min, 5),
            "years_pos": f"{yr_pos}/{yr_tot}",
            "dsh": sh["dsh"],
            "sh_base": sh["sh_base"],
            "sh_mod": sh["sh_mod"],
            "dsh_ci95": [sh["ci95_lo"], sh["ci95_hi"]],
        })
    rules_tp2.sort(key=lambda x: x["eqw_series_dr"], reverse=True)

    # TP=1R top check (concise)
    base1 = r_tp1[:, 0]
    tp1_top = []
    for rid in range(1, CS.N_RULES):
        diff1 = r_tp1[:, rid] - base1
        st1 = CS.paired_stats_by_day(diff1, days)
        eqw1 = float(np.mean([float(diff1[sers == s].mean()) for s in uniq_sers]))
        tp1_top.append({"rule": CS.RULE_NAMES[rid], "dr_mean": st1["mean"], "eqw_series_dr": round(eqw1, 5), "t_cl": st1["t_cl"]})
    tp1_top.sort(key=lambda x: x["eqw_series_dr"], reverse=True)

    # Native overlay summary
    ov_base = r_ov[:, 0]
    ov_base_net = ov_base - costo
    ser_ov_base_net = {s: float(ov_base_net[sers == s].mean()) for s in uniq_sers}
    ov_rows = []
    for md, nm in enumerate(CS.OVERLAY_NAMES):
        if md == 0:
            continue
        diff_o = r_ov[:, md] - ov_base
        mod_on = r_ov[:, md] - costo
        st_o = CS.paired_stats_by_day(diff_o, days)
        ser_do = [float(diff_o[sers == s].mean()) for s in uniq_sers]
        resc_o = sum(1 for s in uniq_sers if ser_ov_base_net[s] <= 0.0 and float(mod_on[sers == s].mean()) > 0.0)
        sh_o = CS.delta_sharpe_boot(ov_base_net, mod_on, days, n_boot=1000, seed=700 + md)
        ov_rows.append({
            "mode": nm,
            "dr_mean": st_o["mean"],
            "t_cl": st_o["t_cl"],
            "eqw_series_dr": round(float(np.mean(ser_do)), 5),
            "breadth_pos": f"{sum(1 for x in ser_do if x > 0)}/{n_sers}",
            "rescued_net_pos": f"{resc_o}/{sum(1 for v in ser_ov_base_net.values() if v <= 0.0)}",
            "dsh": sh_o["dsh"],
            "dsh_ci95": [sh_o["ci95_lo"], sh_o["ci95_hi"]],
        })
    ov_rows.sort(key=lambda x: x["eqw_series_dr"], reverse=True)

    return {
        "label": label,
        "n_trades": int(len(meta)),
        "n_days": int(n_days),
        "n_series": int(n_sers),
        "base_tp2_bruto_trade": round(float(base_br.mean()), 5),
        "base_tp2_neto_trade": round(float(base_net.mean()), 5),
        "base_tp2_bruto_eqw": round(float(np.mean(list(ser_base_br.values()))), 5),
        "base_tp2_neto_eqw": round(float(np.mean(list(ser_base_net.values()))), 5),
        "base_ov_bruto_eqw": round(float(np.mean([float(ov_base[sers == s].mean()) for s in uniq_sers])), 5),
        "base_ov_neto_eqw": round(float(np.mean(list(ser_ov_base_net.values()))), 5),
        "max_null_tp2": {
            "q95": round(q95, 3),
            "q99": round(q99, 3),
            "pos_survivors": [r["rule"] for r in rules_tp2 if r["sig_q95"] and r["dr_mean"] > 0],
            "neg_survivors": [r["rule"] for r in rules_tp2 if r["sig_q95"] and r["dr_mean"] < 0],
        },
        "tp2_rules": rules_tp2,
        "tp1_top8": tp1_top[:8],
        "ov_rules": ov_rows,
    }


def main() -> None:
    t0 = time.time()
    print("=== COHORTE 2: UNIVERSO AMPLIADO SL <-> TP (INCLUYE BRUTO+ / NETO-) — SOLO DESC ===", flush=True)

    # Extract uploaded zip
    zdir = Path("/content/c2_inputs")
    zdir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile("/content/estrategias_c2.zip") as zf:
        zf.extractall(zdir)

    # Collect pending trade requests by market
    raw_by_mkt: dict[str, list[dict]] = {}
    def push_row(rec: dict):
        raw_by_mkt.setdefault(rec["mkt"], []).append(rec)

    # 2A: YEN_PAGO & METALES_03
    for nm in ("YEN_PAGO", "METALES_03"):
        fp = zdir / "docs_extra" / f"{nm}.csv.gz"
        if not fp.exists():
            continue
        df = pd.read_csv(fp)
        df["ymd"] = df["sesion"].astype(int)
        df = df[(df["ymd"] >= 20060101) & (df["ymd"] < CS.HOLDOUT_PRIMERA_SESION_INT)]
        df = df[df["ymd"].map(CS.a5_bloque) == "DESC"].copy()
        ent_ns = pd.DatetimeIndex(pd.to_datetime(df["entra_ny"])).as_unit("ns").asi8
        sal_ns = pd.DatetimeIndex(pd.to_datetime(df["sale_ny"])).as_unit("ns").asi8
        for idx, row in enumerate(df.itertuples(index=False)):
            rp = float(row.R_puntos)
            if not (rp > 0):
                continue
            push_row({
                "source": "DOCS_2_EXTRA",
                "series": f"{nm}|{row.mercado}",
                "strat": nm,
                "mkt": str(row.mercado),
                "ymd": int(row.ymd),
                "ent_ns": int(ent_ns[idx]),
                "sal_ns": int(sal_ns[idx]),
                "side": 1 if row.lado == "COMPRA" else -1,
                "p0": float(row.precio_entrada),
                "r_pts": rp,
                "costo": float(row.costo),
            })

    # 2B: FundedSync 15 modules x 4 indices (NQ, ES, YM, RTY)
    for mkt in ("NQ", "ES", "YM", "RTY"):
        fp = zdir / "fs" / f"FS_OPS_{mkt}.csv.gz"
        if not fp.exists():
            continue
        df = pd.read_csv(fp)
        ymd = df["dia"].str.replace("-", "", regex=False).astype(int)
        mask_d = (ymd >= 20060101) & (ymd < CS.HOLDOUT_PRIMERA_SESION_INT)
        df = df.loc[mask_d].copy()
        df["ymd"] = ymd.loc[mask_d].to_numpy(int)
        df = df[df["ymd"].map(CS.a5_bloque) == "DESC"].copy()
        if df.empty:
            continue
        # Convert epoch seconds UTC -> NY naive ns
        t_dt = pd.DatetimeIndex(pd.to_datetime(df["t"].to_numpy(np.int64), unit="s", utc=True)).tz_convert("America/New_York").tz_localize(None).as_unit("ns")
        sal_dt = pd.DatetimeIndex(pd.to_datetime(df["dia"] + " 15:55:00")).as_unit("ns")
        ent_ns = t_dt.asi8
        sal_ns = sal_dt.asi8
        riesgo = pd.to_numeric(df["riesgo"], errors="coerce").to_numpy(float)
        atr20 = pd.to_numeric(df["atr20"], errors="coerce").to_numpy(float)
        sides = df["side"].to_numpy(int)
        mods = df["modulo"].astype(str).to_numpy()
        ymds = df["ymd"].to_numpy(int)
        fric = FRIC_RT_PTS[mkt]
        for k in range(len(df)):
            if ent_ns[k] >= sal_ns[k]:
                continue
            sd = int(sides[k])
            if sd not in (1, -1):
                continue
            rp = riesgo[k] if (np.isfinite(riesgo[k]) and riesgo[k] > 0) else (0.25 * atr20[k] if (np.isfinite(atr20[k]) and atr20[k] > 0) else np.nan)
            if not np.isfinite(rp) or rp <= 1e-6:
                continue
            md = mods[k]
            push_row({
                "source": "FUNDEDSYNC_15",
                "series": f"FS_{md}|{mkt}",
                "strat": f"FS_{md}",
                "mkt": mkt,
                "ymd": int(ymds[k]),
                "ent_ns": int(ent_ns[k]),
                "sal_ns": int(sal_ns[k]),
                "side": sd,
                "p0": float("nan"),  # fill causally from M1 open at ent_ns
                "r_pts": float(rp),
                "costo": float(fric / rp),
            })

    # 2C: 9 ATH intraday templates (includes 4 BRUTO+/NETO-)
    for tag, mkt in ATH_LIST:
        fp = zdir / "ath" / f"OPS_{tag}_DESC.csv.gz"
        if not fp.exists():
            continue
        df = pd.read_csv(fp)
        ent_dt = pd.DatetimeIndex(pd.to_datetime(df["entrada"])).as_unit("ns")
        sal_dt = pd.DatetimeIndex(pd.to_datetime(df["salida"])).as_unit("ns")
        ymd_a = (ent_dt.year * 10000 + ent_dt.month * 100 + ent_dt.day).to_numpy(int)
        ent_ns = ent_dt.asi8
        sal_ns = sal_dt.asi8
        sides = pd.to_numeric(df["lado"], errors="coerce").fillna(0).astype(int).to_numpy()
        fric = FRIC_RT_PTS[mkt]
        for k in range(len(df)):
            yv = int(ymd_a[k])
            if yv < 20060101 or yv >= CS.HOLDOUT_PRIMERA_SESION_INT or CS.a5_bloque(yv) != "DESC":
                continue
            if sides[k] not in (1, -1) or sal_ns[k] <= ent_ns[k]:
                continue
            push_row({
                "source": "ATH_PLANTILLAS_9",
                "series": f"ATH_{tag}",
                "strat": f"ATH_{tag}",
                "mkt": mkt,
                "ymd": yv,
                "ent_ns": int(ent_ns[k]),
                "sal_ns": int(sal_ns[k]),
                "side": int(sides[k]),
                "p0": float("nan"),
                "r_pts": float("nan"),  # fill causally with 0.30 * ATR20_prev20
                "costo": float("nan"),
            })

    dl_dir = Path("/content/m1_c2")
    all_meta = []
    all_tp2 = []
    all_tp1 = []
    all_ov = []
    match_report = {}

    markets_needed = sorted(set(raw_by_mkt.keys()) | {"NQ", "ES", "YM", "RTY"})
    for mkt in markets_needed:
        slug, fname = M1_SOURCE_C2[mkt]
        fp = CS.dl_file(slug, fname, dl_dir / mkt)
        ny_ns, o, h, l, c, v = CS.leer_m1nt8(fp)
        atr_map = compute_daily_atr20_causal(ny_ns, h, l)
        n_bars = len(ny_ns)

        # Build valid arrays for this market
        recs = list(raw_by_mkt.get(mkt, []))
        # Add causal ORB_5M for 4 indices
        orb_recs = build_orb5m_trades(mkt, ny_ns, o, h, l, c) if mkt in ("NQ", "ES", "YM", "RTY") else []
        print(f"  [M1] {mkt:3}: {n_bars:,} bars | req={len(recs):6} + ORB5M={len(orb_recs):4}", flush=True)

        # Align recs
        ie_l, if_l, sd_l, p0_l, rp_l, co_l = [], [], [], [], [], []
        src_l, ser_l, st_l, ym_l = [], [], [], []
        req_by_src = {}
        ok_by_src = {}

        if recs:
            ent_arr = np.array([r["ent_ns"] for r in recs], np.int64)
            sal_arr = np.array([r["sal_ns"] for r in recs], np.int64)
            e_idx = np.searchsorted(ny_ns, ent_arr, side="left")
            s_idx = np.searchsorted(ny_ns, sal_arr, side="left")
            fric = FRIC_RT_PTS[mkt]
            for k, r in enumerate(recs):
                src = r["source"]
                req_by_src[src] = req_by_src.get(src, 0) + 1
                ie = int(e_idx[k])
                isf = int(s_idx[k])
                if ie >= n_bars:
                    continue
                if abs(int(ny_ns[ie]) - r["ent_ns"]) > 10 * 60 * 1_000_000_000:
                    continue
                if isf >= n_bars:
                    isf = n_bars - 1
                if isf <= ie:
                    continue
                if src == "DOCS_2_EXTRA" and abs(int(ny_ns[isf]) - r["sal_ns"]) > 15 * 60 * 1_000_000_000:
                    continue
                p0 = r["p0"] if np.isfinite(r["p0"]) else float(o[ie])
                rp = r["r_pts"]
                if not np.isfinite(rp):
                    atr_v = atr_map.get(r["ymd"], np.nan)
                    if not np.isfinite(atr_v) or atr_v <= 0:
                        continue
                    rp = 0.30 * atr_v
                if rp <= 1e-6:
                    continue
                if np.isfinite(r["p0"]) and abs(0.5 * (o[ie] + c[ie]) - p0) / rp > 0.75:
                    continue
                co = r["costo"] if np.isfinite(r["costo"]) else (fric / rp)
                ie_l.append(ie)
                if_l.append(isf)
                sd_l.append(r["side"])
                p0_l.append(p0)
                rp_l.append(rp)
                co_l.append(co)
                src_l.append(src)
                ser_l.append(r["series"])
                st_l.append(r["strat"])
                ym_l.append(r["ymd"])
                ok_by_src[src] = ok_by_src.get(src, 0) + 1

        for r in orb_recs:
            req_by_src["ORB_5M_4"] = req_by_src.get("ORB_5M_4", 0) + 1
            ok_by_src["ORB_5M_4"] = ok_by_src.get("ORB_5M_4", 0) + 1
            ie_l.append(r["ie"])
            if_l.append(r["isf"])
            sd_l.append(r["side"])
            p0_l.append(r["p0"])
            rp_l.append(r["r_pts"])
            co_l.append(r["costo"])
            src_l.append(r["source"])
            ser_l.append(r["series"])
            st_l.append(r["strat"])
            ym_l.append(r["ymd"])

        match_report[mkt] = {s: f"{ok_by_src.get(s,0)}/{req_by_src[s]}" for s in sorted(req_by_src)}
        print(f"    -> match: {match_report[mkt]}", flush=True)
        if not ie_l:
            del ny_ns, o, h, l, c, v
            gc.collect()
            continue

        ie_a = np.ascontiguousarray(ie_l, dtype=np.int64)
        if_a = np.ascontiguousarray(if_l, dtype=np.int64)
        sd_a = np.ascontiguousarray(sd_l, dtype=np.int8)
        p0_a = np.ascontiguousarray(p0_l, dtype=np.float64)
        rp_a = np.ascontiguousarray(rp_l, dtype=np.float64)
        co_a = np.ascontiguousarray(co_l, dtype=np.float64)

        # Compute causal V_ref per series using rolling 20 prior trades' bar volume / 2 (shift(1)!)
        bvol = _batch_bar_vol_sum(v, ie_a, if_a)
        vref_a = np.empty(len(ie_a), np.float64)
        ser_arr_m = np.array(ser_l, dtype=object)
        # Process chronologically per series
        df_ord = pd.DataFrame({"ser": ser_l, "ym": ym_l, "ie": ie_a, "bvol": bvol, "k": np.arange(len(ie_a))}).sort_values(["ser", "ym", "ie"])
        cur_s = None
        hist: list[float] = []
        for row_o in df_ord.itertuples(index=False):
            if row_o.ser != cur_s:
                cur_s = row_o.ser
                hist = []
            if len(hist) >= 10:
                vr = float(np.median(hist[-20:]))
            else:
                j0 = max(0, row_o.ie - 1000)
                med_bv = float(np.median(v[j0:row_o.ie])) if row_o.ie > j0 else 10.0
                vr = max(1.0, med_bv * 10.0)
            vref_a[row_o.k] = max(1.0, vr)
            hist.append(max(1.0, 0.25 * float(row_o.bvol)))

        # Batch Numba simulate!
        tp2_m = _batch_sim_rules(o, h, l, c, v, ie_a, if_a, sd_a, p0_a, rp_a, vref_a, 2.0)
        tp1_m = _batch_sim_rules(o, h, l, c, v, ie_a, if_a, sd_a, p0_a, rp_a, vref_a, 1.0)
        ov_m = _batch_sim_overlay(o, h, l, c, v, ie_a, if_a, sd_a, p0_a, rp_a, vref_a, len(CS.OVERLAY_NAMES))

        all_meta.append(pd.DataFrame({
            "source": src_l, "series": ser_l, "strat": st_l, "mkt": mkt, "ymd": ym_l, "costo": co_a
        }))
        all_tp2.append(tp2_m)
        all_tp1.append(tp1_m)
        all_ov.append(ov_m)
        del ny_ns, o, h, l, c, v
        gc.collect()

    meta_df = pd.concat(all_meta, ignore_index=True)
    tp2_all = np.vstack(all_tp2)
    tp1_all = np.vstack(all_tp1)
    ov_all = np.vstack(all_ov)
    print(f"\n[COHORTE 2 TOTAL] {len(meta_df):,} trades | {meta_df['series'].nunique()} series | {meta_df['source'].value_counts().to_dict()}", flush=True)

    # Classify each series by its empirical BASE (native overlay SL=1R+time) AND TP=2R
    ser_table = []
    ser_class_ov = {}
    ser_class_tp2 = {}
    for ser_nm, grp in meta_df.groupby("series"):
        idx = grp.index.to_numpy()
        co = grp["costo"].to_numpy(float)
        br_o = float(ov_all[idx, 0].mean())
        nt_o = float((ov_all[idx, 0] - co).mean())
        br_2 = float(tp2_all[idx, 0].mean())
        nt_2 = float((tp2_all[idx, 0] - co).mean())
        cl_o = "NET_POS" if (br_o > 0 and nt_o > 0) else ("BRUTO_POS_NETO_NEG" if (br_o > 0 and nt_o <= 0) else "BRUTO_NEG")
        cl_2 = "NET_POS" if (br_2 > 0 and nt_2 > 0) else ("BRUTO_POS_NETO_NEG" if (br_2 > 0 and nt_2 <= 0) else "BRUTO_NEG")
        ser_class_ov[ser_nm] = cl_o
        ser_class_tp2[ser_nm] = cl_2
        ser_table.append({
            "series": ser_nm,
            "source": str(grp["source"].iloc[0]),
            "n": int(len(idx)),
            "ov_base_bruto": round(br_o, 4),
            "ov_base_neto": round(nt_o, 4),
            "ov_class": cl_o,
            "tp2_base_bruto": round(br_2, 4),
            "tp2_base_neto": round(nt_2, 4),
            "tp2_class": cl_2,
        })
    meta_df["cls_ov"] = meta_df["series"].map(ser_class_ov)
    meta_df["cls_tp2"] = meta_df["series"].map(ser_class_tp2)
    print("  Classes (OV native):", meta_df.drop_duplicates("series")["cls_ov"].value_counts().to_dict(), flush=True)
    print("  Classes (TP=2R):    ", meta_df.drop_duplicates("series")["cls_tp2"].value_counts().to_dict(), flush=True)

    # Summarize strata & sources
    strata = {}
    for lbl, mask in (
        ("ALL_COHORTE2", np.ones(len(meta_df), bool)),
        ("STRATUM_TP2_NET_POS", (meta_df["cls_tp2"] == "NET_POS").to_numpy()),
        ("STRATUM_TP2_BRUTO_POS_NETO_NEG", (meta_df["cls_tp2"] == "BRUTO_POS_NETO_NEG").to_numpy()),
        ("STRATUM_TP2_BRUTO_NEG", (meta_df["cls_tp2"] == "BRUTO_NEG").to_numpy()),
        ("STRATUM_OV_BRUTO_POS_NETO_NEG", (meta_df["cls_ov"] == "BRUTO_POS_NETO_NEG").to_numpy()),
    ):
        strata[lbl] = summarize_subset(meta_df.loc[mask].reset_index(drop=True), tp2_all[mask], tp1_all[mask], ov_all[mask], lbl, n_perms=10000)

    by_source = {}
    for src_nm in sorted(meta_df["source"].unique()):
        mask = (meta_df["source"] == src_nm).to_numpy()
        by_source[src_nm] = summarize_subset(meta_df.loc[mask].reset_index(drop=True), tp2_all[mask], tp1_all[mask], ov_all[mask], src_nm, n_perms=5000)

    out = {
        "generado_utc": pd.Timestamp.now("UTC").isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP, CERO HOLDOUT, CERO EMBARGO, CERO >= 2026-10-01",
        "elapsed_s": round(time.time() - t0, 1),
        "n_trades_total": int(len(meta_df)),
        "n_series_total": int(meta_df["series"].nunique()),
        "match_report": match_report,
        "series_classification": ser_table,
        "strata": strata,
        "by_source": by_source,
    }
    out_fp = Path("/content/gestion_dinamica_cohorte2_desc.json")
    out_fp.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[SAVED] {out_fp} ({out_fp.stat().st_size} B) in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
