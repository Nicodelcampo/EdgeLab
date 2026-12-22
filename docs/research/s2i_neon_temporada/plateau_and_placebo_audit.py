#!/usr/bin/env python3
"""Surgical DESC-only audit of Red Flag #1 (3w overlap vs non-overlapping off-season)
and Red Flag #2 (window/stop plateau around 15:30-21:55 CET and MonTue / MonTueFri).
STRICTLY A5 DESC ONLY (< 2026-10-01).
"""
from __future__ import annotations

import datetime as dt
import math
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(r"E:\EdgeLab-wt-s2i-neon-kaggle-20261221")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "research" / "s2i_neon_temporada"))

from edgelab import holdout  # noqa: E402
from edgelab.sdk.datos import cargar_vix_dtb3_causal, sesiones_y_velas_nt8  # noqa: E402
from local_intl_companion import load_dk_cme_aligned, sim_window_dk, sim_window_fut, dias_post_trimestre, make_mask, eval_series, season_mask_dates  # noqa: E402

vdf = cargar_vix_dtb3_causal()
deu = load_dk_cme_aligned("DEUIDXEUR", "Europe/Berlin", vdf)
fra = load_dk_cme_aligned("FRAIDXEUR", "Europe/Paris", vdf)

S_d = deu["S"]
fe_d = S_d["fecha"].to_numpy(np.int64)
u_d = S_d["atr"].to_numpy(float)
val_d = np.isfinite(u_d) & (u_d > 0)
dts_d = [dt.date(int(x)//10000, int(x)//100%100, int(x)%100) for x in fe_d]
dq_d = np.array([dias_post_trimestre(x) for x in dts_d], dtype=np.int64)
dow_d = S_d["dow"].to_numpy(np.int64)
months_d = np.unique(fe_d[val_d] // 100)

# 1. Exact decomposition of [10..45] vs [31..45] overlap vs [46..66] non-overlap vs [67..95 / 1..9] off-season!
g, n, a, c, stp = sim_window_dk(deu["AO"], deu["BO"], deu["BH"], deu["BL"], deu["BC"], deu["MO"], deu["MC"], u_d, val_d, 930, 1315, 15, 1.5)
ok = np.isfinite(n)
print("=== 1. DEUIDXEUR 15:30-21:55 S15 CALENDAR DECOMPOSITION (DESC ONLY) ===")
for dk_lbl, dmask in [("ALL", np.ones(len(fe_d), bool)), ("MonTueFri", (dow_d==0)|(dow_d==1)|(dow_d==4)), ("MonTue", (dow_d==0)|(dow_d==1)), ("TueFri", (dow_d==1)|(dow_d==4)), ("WedThu", (dow_d==2)|(dow_d==3))]:
    parts = []
    for lbl, cmask in [
        ("Season[10..45]", (dq_d>=10)&(dq_d<=45)),
        ("Early[10..30]", (dq_d>=10)&(dq_d<=30)),
        ("Overlap[31..45]", (dq_d>=31)&(dq_d<=45)),
        ("Post[46..66]", (dq_d>=46)&(dq_d<=66)),
        ("LateOff[67+|0..9]", (dq_d>=67)|(dq_d<10)),
        ("AllNonSeason", ~((dq_d>=10)&(dq_d<=45))),
    ]:
        sel = ok & dmask & cmask
        parts.append(f"{lbl}:{n[sel].mean():+.4f}(n={sel.sum()})")
    print(f"  {dk_lbl:10s}: " + " | ".join(parts))

# 2. DEU 15:30-21:55 S15 DOW-by-DOW: Season vs Non-Season!
print("\n=== 2. DEUIDXEUR 15:30-21:55 S15 BY DOW: SEASON [10..45] vs NON-SEASON ===")
for d_i, d_nm in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri"]):
    s_in = ok & (dow_d == d_i) & (dq_d >= 10) & (dq_d <= 45)
    s_out = ok & (dow_d == d_i) & ~((dq_d >= 10) & (dq_d <= 45))
    se_diff = math.sqrt(n[s_in].var(ddof=1)/s_in.sum() + n[s_out].var(ddof=1)/s_out.sum())
    z = (n[s_in].mean() - n[s_out].mean()) / se_diff
    print(f"  {d_nm}: Season={n[s_in].mean():+.4f}(n={s_in.sum()}) | NonSeason={n[s_out].mean():+.4f}(n={s_out.sum()}) | diff={n[s_in].mean()-n[s_out].mean():+.4f} (z={z:+.2f})")

# 3. Non-overlapping +42d (6-week) placebo test on DEU 15:30-21:55!
print("\n=== 3. DEUIDXEUR 15:30-21:55 S15 NON-OVERLAPPING (+42d) & OFF-SEASON WELCH TEST ===")
se_m = (dq_d >= 10) & (dq_d <= 45)
pl42 = season_mask_dates(fe_d, 10, 45, shift_days=42)
for dk_lbl, dmask in [("MonTueFri", (dow_d==0)|(dow_d==1)|(dow_d==4)), ("TueFri", (dow_d==1)|(dow_d==4)), ("MonTue", (dow_d==0)|(dow_d==1)), ("ALL", np.ones(len(fe_d), bool))]:
    a_in = n[ok & dmask & se_m]
    a_42 = n[ok & dmask & pl42]
    a_non = n[ok & dmask & (~se_m)]
    z42 = (a_in.mean() - a_42.mean()) / math.sqrt(a_in.var(ddof=1)/len(a_in) + a_42.var(ddof=1)/len(a_42))
    znon = (a_in.mean() - a_non.mean()) / math.sqrt(a_in.var(ddof=1)/len(a_in) + a_non.var(ddof=1)/len(a_non))
    p42 = 0.5 * math.erfc(z42 / math.sqrt(2.0))
    pnon = 0.5 * math.erfc(znon / math.sqrt(2.0))
    print(f"  {dk_lbl:10s}: Season={a_in.mean():+.4f} | +42d={a_42.mean():+.4f} (p42={p42:.4f}) | NonSeas={a_non.mean():+.4f} (pNon={pnon:.4f})")

# 4. FINE WINDOW PLATEAU CHECK around 15:30-21:55 Berlin on DEU & FRA (MonTueFri and MonTue)
print("\n=== 4. FINE ENTRY/EXIT PLATEAU AROUND 15:30-21:55 CET (DEU & FRA, S15, DESC ONLY) ===")
win_grid = [
    ("14:00-21:55", 840, 1315),
    ("14:30-21:55", 870, 1315),
    ("15:00-21:55", 900, 1315),
    ("15:30-21:55", 930, 1315),
    ("16:00-21:55", 960, 1315),
    ("16:30-21:55", 990, 1315),
    ("15:30-21:00", 930, 1260),
    ("15:30-21:30", 930, 1290),
    ("15:30-20:30", 930, 1230),
]
S_f = fra["S"]; fe_f = S_f["fecha"].to_numpy(np.int64); u_f = S_f["atr"].to_numpy(float); val_f = np.isfinite(u_f)&(u_f>0)
months_f = np.unique(fe_f[val_f]//100); se_f = season_mask_dates(fe_f, 10, 45, 0); pl3_f = season_mask_dates(fe_f, 10, 45, 21)
pl3_d = season_mask_dates(fe_d, 10, 45, 21)

for wlbl, i0, i1 in win_grid:
    gd, nd, ad, cd, stpd = sim_window_dk(deu["AO"], deu["BO"], deu["BH"], deu["BL"], deu["BC"], deu["MO"], deu["MC"], u_d, val_d, i0, i1, 15, 1.5)
    gf, nf, af, cf, stpf = sim_window_dk(fra["AO"], fra["BO"], fra["BH"], fra["BL"], fra["BC"], fra["MO"], fra["MC"], u_f, val_f, i0, i1, 15, 1.5)
    r_d_mtf = eval_series("d", "p", "DEU", {}, fe_d, gd, nd, ad, cd, stpd, make_mask(S_d, "MonTueFri", "NONE"), se_m, pl3_d, months_d)
    r_d_mt  = eval_series("d", "p", "DEU", {}, fe_d, gd, nd, ad, cd, stpd, make_mask(S_d, "MonTue", "NONE"), se_m, pl3_d, months_d)
    r_f_mtf = eval_series("f", "p", "FRA", {}, fe_f, gf, nf, af, cf, stpf, make_mask(S_f, "MonTueFri", "NONE"), se_f, pl3_f, months_f)
    print(
        f"  {wlbl} | DEU MonTueFri: net={r_d_mtf['net_R']:+.4f} Sh={r_d_mtf['sharpe']:+.2f} no3={r_d_mtf['sharpe_no3']:+.2f} 22+={r_d_mtf['net_2022_2026']:+.4f} pPC={r_d_mtf['p_placebo_circ']:.3f} "
        f"| DEU MonTue: Sh={r_d_mt['sharpe']:+.2f} no3={r_d_mt['sharpe_no3']:+.2f} "
        f"| FRA MonTueFri: net={r_f_mtf['net_R']:+.4f} Sh={r_f_mtf['sharpe']:+.2f} pPC={r_f_mtf['p_placebo_circ']:.3f}"
    )

# 5. Also check RTY FULL 18:05-16:35 MonTue calendar decomposition!
S_r, D_r = sesiones_y_velas_nt8("RTY", bloques=("DESC",))
S_r = S_r.copy(); S_r["fecha"] = S_r.index.to_numpy(np.int64); S_r = S_r.reset_index(drop=True)
fe_r = S_r["fecha"].to_numpy(np.int64)
dts_r = [dt.date(int(x)//10000, int(x)//100%100, int(x)%100) for x in fe_r]
dq_r = np.array([dias_post_trimestre(x) for x in dts_r], dtype=np.int64)
dow_r = np.array([x.weekday() for x in dts_r], dtype=np.int64)
emp_r = S_r["empalme"].to_numpy(bool)
val_r = (S_r["contigua"].to_numpy(bool) & (~emp_r) & (~np.r_[False, emp_r[:-1]]) & np.isfinite(S_r["atr"].to_numpy(float)) & (S_r["atr"].to_numpy(float) > 0)).astype(np.bool_)
f_map_r = {int(fv): i for i, fv in enumerate(fe_r)}
rows_r = np.array([f_map_r.get(int(fv), -1) for fv in D_r["f"].to_numpy(np.int64)], dtype=np.int64)
sm_r = np.where(D_r["m"].to_numpy(np.int64) >= 1080, D_r["m"].to_numpy(np.int64) - 1080, D_r["m"].to_numpy(np.int64) + 360)
ok_rr = (rows_r >= 0) & (sm_r >= 0) & (sm_r < 1380)
sh_r = (len(fe_r), 1380)
Or, Hr, Lr, Cr = (np.full(sh_r, np.nan) for _ in range(4))
Or[rows_r[ok_rr], sm_r[ok_rr]] = D_r["o"].to_numpy(float)[ok_rr]
Hr[rows_r[ok_rr], sm_r[ok_rr]] = D_r["h"].to_numpy(float)[ok_rr]
Lr[rows_r[ok_rr], sm_r[ok_rr]] = D_r["l"].to_numpy(float)[ok_rr]
Cr[rows_r[ok_rr], sm_r[ok_rr]] = D_r["c"].to_numpy(float)[ok_rr]
_, nr, _, _, _ = sim_window_fut(Or, Hr, Lr, Cr, S_r["atr"].to_numpy(float), val_r, 5, 1355, 15, 1.5, 0.5761, 0.7761)
okr = np.isfinite(nr)
print("\n=== 5. RTY FULL 18:05-16:35 S15 BY DOW: SEASON [10..45] vs NON-SEASON ===")
for d_i, d_nm in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri"]):
    s_in = okr & (dow_r == d_i) & (dq_r >= 10) & (dq_r <= 45)
    s_out = okr & (dow_r == d_i) & ~((dq_r >= 10) & (dq_r <= 45))
    se_diff = math.sqrt(nr[s_in].var(ddof=1)/s_in.sum() + nr[s_out].var(ddof=1)/s_out.sum())
    z = (nr[s_in].mean() - nr[s_out].mean()) / se_diff
    print(f"  {d_nm}: Season={nr[s_in].mean():+.4f}(n={s_in.sum()}) | NonSeason={nr[s_out].mean():+.4f}(n={s_out.sum()}) | diff={nr[s_in].mean()-nr[s_out].mean():+.4f} (z={z:+.2f})")

se_r = (dq_r >= 10) & (dq_r <= 45)
pl42_r = season_mask_dates(fe_r, 10, 45, shift_days=42)
for dk_lbl, dmask in [("MonTue", (dow_r==0)|(dow_r==1)), ("MonTueFri", (dow_r==0)|(dow_r==1)|(dow_r==4)), ("ALL", np.ones(len(fe_r), bool))]:
    a_in = nr[okr & dmask & se_r]
    a_42 = nr[okr & dmask & pl42_r]
    a_non = nr[okr & dmask & (~se_r)]
    z42 = (a_in.mean() - a_42.mean()) / math.sqrt(a_in.var(ddof=1)/len(a_in) + a_42.var(ddof=1)/len(a_42))
    znon = (a_in.mean() - a_non.mean()) / math.sqrt(a_in.var(ddof=1)/len(a_in) + a_non.var(ddof=1)/len(a_non))
    print(f"  RTY {dk_lbl:10s}: Season={a_in.mean():+.4f} | +42d={a_42.mean():+.4f} (p42={0.5*math.erfc(z42/math.sqrt(2)):.4f}) | NonSeas={a_non.mean():+.4f} (pNon={0.5*math.erfc(znon/math.sqrt(2)):.4f})")
