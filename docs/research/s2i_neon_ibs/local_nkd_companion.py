#!/usr/bin/env python3
"""Local companion check: NKD (Nikkei 225 CME) Swing-to-Intraday Prop conversion (STRICTLY A5 DESC ONLY).

Uses canonical EdgeLab loaders (`edgelab.sdk.senales.cargar("NKD", ("DESC",))`) and canonical NKD costs.
NEVER reads REP, EMBARGO, HOLDOUT, or TERMINAL (>= 2026-10-01).
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import costos, holdout  # noqa: E402
from edgelab.sdk import disparadores as DI  # noqa: E402
from edgelab.sdk import senales as Q  # noqa: E402
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, mdd_acumulado  # noqa: E402


def sharpe_m(m: np.ndarray) -> float:
    if len(m) < 6:
        return 0.0
    sd = float(np.std(m, ddof=1))
    return 0.0 if sd <= 1e-12 else float(m.mean() / sd * math.sqrt(12.0))


def sharpe_no3(m: np.ndarray) -> float:
    if len(m) < 10:
        return 0.0
    return sharpe_m(np.sort(m)[:-3])


def eval_single_market(
    ses: np.ndarray,
    bruto: np.ndarray,
    cost_base: np.ndarray,
    cost_adv: np.ndarray,
    act: np.ndarray,
    val: np.ndarray,
    shots: np.ndarray,
    stops: np.ndarray,
    unit_scale: float = 1.0,
    seed: int = 20261221,
) -> dict[str, Any]:
    months = ses // 100
    u_m, m_idx = np.unique(months, return_inverse=True)
    n_m = len(u_m)
    ok = act & val & np.isfinite(bruto)
    n_ops = int(ok.sum())
    if n_ops < 25:
        return dict(valid=False, ops=n_ops)

    Rb = (bruto - cost_base) * unit_scale
    Ra = (bruto - cost_adv) * unit_scale
    Br = bruto * unit_scale
    Cb = cost_base * unit_scale

    day_b = np.where(ok, Rb, 0.0)
    day_a = np.where(ok, Ra, 0.0)
    m_b = np.bincount(m_idx, weights=day_b, minlength=n_m)
    m_a = np.bincount(m_idx, weights=day_a, minlength=n_m)

    m22 = u_m >= 202201
    ok22 = ok & (ses >= 20220101)
    ok0613 = ok & (ses <= 20131231)
    ok1421 = ok & (ses >= 20140101) & (ses <= 20211231)

    # Calendar circular-shift placebo
    obs = float(Rb[ok].mean())
    Rb_f = np.where(val & np.isfinite(Rb), Rb, 0.0)
    V_ok = val & np.isfinite(Rb)
    rng = np.random.default_rng(seed + 7)
    ge = 0
    for shf in rng.integers(15, len(ses) - 15, size=400):
        wk = np.roll(act, int(shf)) & V_ok
        c = int(wk.sum())
        if c > 0 and float(Rb_f[wk].sum() / c) >= obs:
            ge += 1
    p_pl = float((1 + ge) / 401.0)

    return dict(
        valid=True,
        ops=n_ops,
        ops_22=int(ok22.sum()),
        dias_mes=round(n_ops / n_m, 2),
        disparos_ses=round(float(shots[ok].mean()), 2),
        stops=round(float(stops[ok].mean()), 3),
        bruto_op=round(float(Br[ok].mean()), 4),
        costo_base_op=round(float(Cb[ok].mean()), 4),
        neto_base_op=round(obs, 4),
        neto_adv_op=round(float(Ra[ok].mean()), 4),
        R_mes_base=round(float(m_b.mean()), 4),
        R_mes_adv=round(float(m_a.mean()), 4),
        sharpe_base=round(sharpe_m(m_b), 3),
        sharpe_adv=round(sharpe_m(m_a), 3),
        sharpe_no3_base=round(sharpe_no3(m_b), 3),
        p_boot_base=round(bootstrap_p_mensual(m_b, reps=3000, seed=seed), 4),
        p_placebo_base=round(p_pl, 4),
        neto_0613=round(float(Rb[ok0613].mean()), 4) if ok0613.any() else 0.0,
        neto_1421=round(float(Rb[ok1421].mean()), 4) if ok1421.any() else 0.0,
        neto_2022=round(float(Rb[ok22].mean()), 4) if ok22.any() else 0.0,
        R_mes_2022=round(float(m_b[m22].mean()), 4) if m22.any() else 0.0,
        sharpe_2022=round(sharpe_m(m_b[m22]), 3) if m22.any() else 0.0,
        worst_day_R=round(float(day_b.min()), 3),
        worst_month_R=round(float(m_b.min()), 3),
        mdd_R=round(mdd_acumulado(day_b), 3),
        _m_series=m_b,
        _u_months=u_m,
    )


def sim_nkd_fixed(
    M: Q.Mercado,
    start_hhmm: str,
    end_hhmm: str,
    stop_atr: float,
    u: np.ndarray,
    c1: float,
    c2: float,
    tol: int = 15,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    n = len(M.ses)
    i0 = M.col(Q.minuto(start_hhmm))
    i1 = M.col(Q.minuto(end_hhmm))
    bruto = np.full(n, np.nan)
    cb = np.full(n, np.nan)
    ca = np.full(n, np.nan)
    htr = np.zeros(n, dtype=bool)
    st = np.zeros(n, dtype=float)
    limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]

    for i in range(n):
        if not limpia[i] or not np.isfinite(u[i]) or u[i] <= 0:
            continue
        e = -1
        for j in range(i0, min(i0 + tol, i1) + 1):
            if np.isfinite(M.O[i, j]):
                e = j
                break
        if e < 0:
            continue
        fin = -1
        for j in range(i1, min(i1 + tol, M.O.shape[1] - 1) + 1):
            if np.isfinite(M.O[i, j]):
                fin = j
                break
        if fin < 0 or fin <= e:
            continue
        pe, px = M.O[i, e], M.O[i, fin]
        risk = u[i] * (stop_atr if stop_atr > 0 else 1.0)
        sp = pe - risk
        sale, toca = px, 0.0
        if stop_atr > 0:
            for m in range(e, fin):
                if not np.isfinite(M.L[i, m]):
                    continue
                if M.L[i, m] <= sp:
                    sale = min(sp, M.O[i, m]) if (m > e and np.isfinite(M.O[i, m])) else sp
                    toca = 1.0
                    break
        bruto[i] = (sale - pe) / risk
        cb[i] = c1 / risk
        ca[i] = c2 / risk
        htr[i] = True
        st[i] = toca
    return bruto, cb, ca, htr, st


def sim_nkd_trig(
    M: Q.Mercado,
    trig_name: str,
    params: dict,
    start_hhmm: str,
    end_hhmm: str,
    hasta_hhmm: str,
    stop_atr: float,
    tope: int,
    u: np.ndarray,
    c1: float,
    c2: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    n = len(M.ses)
    i0 = M.col(Q.minuto(start_hhmm))
    i1 = M.col(Q.minuto(end_hhmm))
    hasta = M.col(Q.minuto(hasta_hhmm))
    limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]
    W_end = np.isfinite(M.O[:, i1 : i1 + 16])
    hay_end = W_end.any(1)
    fin = i1 + W_end.argmax(1)
    px = np.where(hay_end, M.O[np.arange(n), np.minimum(fin, M.O.shape[1] - 1)], np.nan)
    val = limpia & hay_end & np.isfinite(u) & (u > 0)
    w = int(fin.max()) + 1
    V = M.V[:, :w] if M.V is not None else np.full((n, w), np.nan)
    D, S = DI.DISPARADORES[trig_name](DI.Sesion(M.O[:, :w], M.H[:, :w], M.L[:, :w], M.C[:, :w], V, i0, u), **params)
    x = DI.ejecutar(
        np.ascontiguousarray(D), np.ascontiguousarray(S), M.O[:, :w], M.L[:, :w], M.H[:, :w], u,
        i0, hasta, fin.astype(np.int64), px, val, float(stop_atr), False, 0.0, int(tope), 0.05, 1.5, 0,
    )
    bruto = np.full(n, np.nan)
    cb = np.full(n, np.nan)
    ca = np.full(n, np.nan)
    htr = np.zeros(n, dtype=bool)
    shots = np.zeros(n, dtype=float)
    st = np.zeros(n, dtype=float)
    if len(x):
        df = pd.DataFrame(dict(i=x[:, 0].astype(int), b=(x[:, 4] - x[:, 3]) / u[x[:, 0].astype(int)],
                               cb=c1 / u[x[:, 0].astype(int)], ca=c2 / u[x[:, 0].astype(int)], st=x[:, 6]))
        g = df.groupby("i").agg(b=("b", "sum"), cb=("cb", "sum"), ca=("ca", "sum"), sh=("b", "size"), st=("st", "mean"))
        idx = g.index.to_numpy()
        bruto[idx] = g.b.to_numpy()
        cb[idx] = g.cb.to_numpy()
        ca[idx] = g.ca.to_numpy()
        htr[idx] = True
        shots[idx] = g.sh.to_numpy()
        st[idx] = g.st.to_numpy()
    return bruto, cb, ca, htr, shots, st


def main() -> None:
    t0 = time.time()
    M = Q.cargar("NKD", ("DESC",))
    # Verify strict DESC only
    assert all(holdout.a5_bloque(int(f)) == "DESC" for f in M.ses), "Non-DESC leaked!"
    assert int(M.ses.max()) < holdout.HOLDOUT_PRIMERA_SESION_INT, "TERMINAL leaked!"
    print(f"Loaded NKD DESC: {len(M.ses)} sessions ({M.ses[0]}..{M.ses[-1]})")

    # Also load ES DESC strictly for cross-trigger & monthly correlation check
    MES_M = Q.cargar("ES", ("DESC",))
    es_ibs_prev = pd.Series(Q.ibs(MES_M, tope=0.10)["activa"], index=MES_M.ses)
    es_ibs_val = pd.Series(Q._ibs(MES_M, "apertura_1555"), index=MES_M.ses)
    es_ibs_prev_val = pd.Series(MES_M.previo(Q._ibs(MES_M, "apertura_1555")), index=MES_M.ses)

    # NKD ATR20 (using full session range [19:00, 15:56) so Tokyo + US are both captured cleanly)
    h_full, l_full = M.rango(-300, 956)
    atr_full = pd.Series(np.where(h_full > l_full, h_full - l_full, np.nan)).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    # Tokyo-only ATR20 [19:00, 02:25)
    h_tky, l_tky = M.rango(-300, 145)
    atr_tky = pd.Series(np.where(h_tky > l_tky, h_tky - l_tky, np.nan)).rolling(20, min_periods=10).mean().shift(1).to_numpy()

    # IBS definitions on NKD:
    # 1) Tokyo session IBS [19:00, 02:25 ET], close at 02:25 ET (15:25 JST approx)
    c_0225 = M.primera(M.O, 145, 10)
    with np.errstate(invalid="ignore", divide="ignore"):
        ibs_tky_today = np.where(h_tky > l_tky, (c_0225 - l_tky) / (h_tky - l_tky), np.nan)
    ibs_tky_prev = M.previo(ibs_tky_today)

    # 2) Full-day / CME 15:55 ET IBS [19:00, 15:55 ET]
    c_1555 = M.primera(M.O, 955, 10)
    with np.errstate(invalid="ignore", divide="ignore"):
        ibs_cme_today = np.where(h_full > l_full, (c_1555 - l_full) / (h_full - l_full), np.nan)
    ibs_cme_prev = M.previo(ibs_cme_today)

    # 3) US RTH IBS on NKD [09:30, 15:55 ET]
    ibs_us_prev = M.previo(Q._ibs(M, "apertura_1555"))

    # 4) Cross-trigger from ES previous IBS
    es_ibs_on_nkd = es_ibs_prev_val.reindex(M.ses).to_numpy(float)

    c1 = costos.friccion_rt_puntos("NKD", "base")
    c2 = costos.friccion_rt_puntos("NKD", "adverso")
    print(f"NKD canonical friction: base={c1:.3f} pt, adv={c2:.3f} pt")

    # Compute ES IBS10 18:30-16:35 no-stop monthly series for correlation reference
    es_h, es_l = MES_M.rango(570, 956)
    es_atr = pd.Series(np.where(es_h > es_l, es_h - es_l, np.nan)).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    es_b, es_cb, es_ca, es_htr, es_st = sim_nkd_fixed(
        MES_M, "18:30", "16:35", 0.0, es_atr,
        costos.friccion_rt_puntos("MES", "base"), costos.friccion_rt_puntos("MES", "adverso"),
    )
    es_act = (MES_M.previo(Q._ibs(MES_M, "apertura_1555")) < 0.10) & es_htr
    es_m = pd.Series(np.where(es_act, es_b - es_cb, 0.0)).groupby(MES_M.ses // 100).sum()

    results = []
    # Fixed window grid
    specs = [
        # Tokyo IBS known at 02:25 ET -> next-session Tokyo / full CME
        ("TKY_IBS_PREV", ibs_tky_prev, "19:05", "02:25", atr_full),
        ("TKY_IBS_PREV", ibs_tky_prev, "19:05", "09:25", atr_full),
        ("TKY_IBS_PREV", ibs_tky_prev, "19:05", "15:55", atr_full),
        ("TKY_IBS_PREV", ibs_tky_prev, "19:05", "16:35", atr_full),
        # Tokyo IBS known at 02:25 ET -> SAME DAY London/US! (100% causal since 02:25 < 03:00!)
        ("TKY_IBS_TODAY", ibs_tky_today, "03:00", "16:35", atr_full),
        ("TKY_IBS_TODAY", ibs_tky_today, "09:30", "15:55", atr_full),
        # CME full-day IBS (15:55 ET) -> next session
        ("CME_IBS_PREV", ibs_cme_prev, "19:05", "02:25", atr_full),
        ("CME_IBS_PREV", ibs_cme_prev, "19:05", "15:55", atr_full),
        ("CME_IBS_PREV", ibs_cme_prev, "19:05", "16:35", atr_full),
        ("CME_IBS_PREV", ibs_cme_prev, "18:30", "16:35", atr_full),
        ("CME_IBS_PREV", ibs_cme_prev, "09:30", "15:55", atr_full),
        # US RTH IBS of NKD -> next session
        ("US_IBS_PREV", ibs_us_prev, "19:05", "15:55", atr_full),
        ("US_IBS_PREV", ibs_us_prev, "18:30", "16:35", atr_full),
        # Cross-trigger: ES IBS < th -> trade NKD Tokyo/CME!
        ("ES_XTRIG", es_ibs_on_nkd, "19:05", "02:25", atr_full),
        ("ES_XTRIG", es_ibs_on_nkd, "19:05", "15:55", atr_full),
        ("ES_XTRIG", es_ibs_on_nkd, "18:30", "16:35", atr_full),
    ]

    for sname, sig_arr, ws, we, u_arr in specs:
        ths = (0.10, 0.15, 0.20) if sname == "ES_XTRIG" else (0.15, 0.20, 0.30)
        for st in (0.0, 1.0, 1.5):
            br, cb, ca, htr, stf = sim_nkd_fixed(M, ws, we, st, u_arr, c1, c2)
            scale = st if st > 0 else 1.0
            for th in ths:
                act = (sig_arr < th) & np.isfinite(sig_arr)
                val = htr & np.isfinite(sig_arr)
                r = eval_single_market(M.ses, br, cb, ca, act, val, np.ones(len(M.ses)), stf, unit_scale=scale)
                if r.get("valid"):
                    ms = pd.Series(r.pop("_m_series"), index=r.pop("_u_months"))
                    common = ms.index.intersection(es_m.index)
                    r["corr_es_ibs10"] = round(float(ms.loc[common].corr(es_m.loc[common])), 3)
                else:
                    r.pop("_m_series", None)
                    r.pop("_u_months", None)
                r["id"] = f"NKD_{sname}_LT{int(th*100)}_{ws.replace(':','')}_{we.replace(':','')}_S{int(st*10):02d}"
                r["signal"] = sname
                r["win"] = f"{ws}-{we}"
                r["th"] = th
                r["stop"] = st
                results.append(r)

    # Trigger tests on NKD (giro & inmediata re-entry on 19:05-16:35 & 18:30-16:35)
    for sname, sig_arr in (("CME_IBS_PREV", ibs_cme_prev), ("TKY_IBS_PREV", ibs_tky_prev), ("ES_XTRIG", es_ibs_on_nkd)):
        for tname, tparams in (
            ("inmediata", {}),
            ("giro", dict(atr=0.30, velas=5, memoria=60)),
            ("giro", dict(atr=0.40, velas=5, memoria=60)),
        ):
            for st in (0.75, 1.0):
                br, cb, ca, htr, sh, stf = sim_nkd_trig(M, tname, tparams, "19:05", "16:35", "15:00", st, 3, atr_full, c1, c2)
                for th in ((0.10, 0.15) if sname == "ES_XTRIG" else (0.20, 0.30)):
                    act = (sig_arr < th) & np.isfinite(sig_arr)
                    val = htr & np.isfinite(sig_arr)
                    r = eval_single_market(M.ses, br, cb, ca, act, val, sh, stf, unit_scale=1.0)
                    if r.get("valid"):
                        ms = pd.Series(r.pop("_m_series"), index=r.pop("_u_months"))
                        common = ms.index.intersection(es_m.index)
                        r["corr_es_ibs10"] = round(float(ms.loc[common].corr(es_m.loc[common])), 3)
                    else:
                        r.pop("_m_series", None)
                        r.pop("_u_months", None)
                    tag = f"{tname}_{int(tparams.get('atr', 0)*100)}" if tname == "giro" else "reent"
                    r["id"] = f"NKD_{sname}_LT{int(th*100)}_{tag}_S{int(st*100):03d}"
                    r["signal"] = sname
                    r["win"] = "19:05-16:35"
                    r["th"] = th
                    r["stop"] = st
                    results.append(r)

    valid = [r for r in results if r.get("valid")]
    _, qs = bh_fdr([r["p_boot_base"] for r in valid], 0.10)
    for r, q in zip(valid, qs):
        r["q_bh_base"] = round(float(q), 4)

    valid_sorted = sorted(valid, key=lambda x: x["sharpe_base"] + 0.4 * x["sharpe_2022"], reverse=True)
    print(f"\nCompleted {len(results)} NKD trials ({len(valid)} valid) in {time.time() - t0:.1f}s")
    print("\n=== TOP 20 NKD INTRADAY PROP CANDIDATES (DESC ONLY) ===")
    for x in valid_sorted[:20]:
        print(
            f"{x['id']:44s} ops={x['ops']:3d} d/m={x['dias_mes']:4.2f} "
            f"netB={x['neto_base_op']:+.3f} netA={x['neto_adv_op']:+.3f} "
            f"ShB={x['sharpe_base']:+.2f} no3={x['sharpe_no3_base']:+.2f} "
            f"22n={x['neto_2022']:+.3f} 22Sh={x['sharpe_2022']:+.2f} "
            f"wm={x['worst_month_R']:+.2f} q={x['q_bh_base']:.3f} pl={x['p_placebo_base']:.3f} corrES={x['corr_es_ibs10']:+.2f}"
        )

    out_path = Path(__file__).resolve().parent / "RESULTADOS_NKD_LOCAL.json"
    out_path.write_text(
        json.dumps(dict(bloque="DESC_ONLY_A5", n_trials=len(results), n_valid=len(valid), top20=valid_sorted[:20], all_results=valid), indent=1, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
