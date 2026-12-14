#!/usr/bin/env python3
"""Lectura única HOLDOUT A5 bajo A6-2 para `DIVERSIFICACION_ORT_20261213` (5 celdas BH).

Celdas evaluadas (pre-registradas en `docs/research/holdout_a6_div_ort_20261213/PREREGISTRO.md`):
  1. `FTQ_VIX__GC`
  2. `VOLCOMP_M1__DEUIDXEUR`
  3. `VOLCOMP_M1__FRAIDXEUR`
  4. `VOLCOMP_M1__JPNIDXJPY`
  5. `TT_M1__JPNIDXJPY`

Gobernanza:
  - `TERMINAL >= 2026-10-01` permanece 100% SELLADO (`< HOLDOUT_APERTURA_UTC_NS` y `es_holdout_trade_date`).
  - Construye listas target-free y registra apertura A6-2 (`HOLDOUT_VENTANAS.jsonl`)
    ANTES de computar P&L en `HOLDOUT A5`.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import costos, holdout  # noqa: E402
from edgelab.metasimu import roll_nt8 as RN  # noqa: E402
from edgelab.research import (  # noqa: E402
    catalogo_condiciones as CC,
    diagnostico_grilla as DG,
    holdout_ventanas as HV,
)
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402

DATOS_NT8 = ROOT / "data" / "m1nt8"
PARQUET_DK = Path(r"E:\dukascopy_parquet_dev")
VIX_PATH = DATOS_NT8 / "cboe_volatility_daily.parquet"
OUT_DIR = ROOT / "docs" / "research" / "holdout_a6_div_ort_20261213"

OPS_IBS_HO = ROOT / "docs" / "research" / "holdout_a6_ibs_donch_20261212" / "OPS_HOLDOUT_A5_IBS_YM_RTY_EMD.csv.gz"
OPS_INTL_HO = ROOT / "docs" / "research" / "holdout_a6_intl_m1_20261213" / "OPS_HOLDOUT_A5_INTL_M1.csv.gz"
SER_CRIPTO = ROOT / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"
SCRATCH_DIV = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\diversificacion_series.json")
SCRATCH_OUT = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\holdout_supercartera_series.json")

FAMILIA = "DIVERSIFICACION_ORT_20261213"
CID = "DIVERSIFICACION_ORT_20261213::holdout_a5_5bh_20261213"
SEED = 20261213
RNG = np.random.default_rng(SEED)
REPS_BOOT = 10000
REPS_PLACEBO = 400


def _bh(ps: list[float], q: float = 0.10) -> tuple[list[bool], list[float]]:
    k = len(ps)
    p = np.clip(np.asarray(ps, dtype=float), 0.0, 1.0)
    ord_i = np.argsort(p, kind="mergesort")
    p_ord = p[ord_i]
    ranks = np.arange(1, k + 1, dtype=float)
    q_ord = np.minimum.accumulate(np.clip((k * p_ord) / ranks, 0.0, 1.0)[::-1])[::-1]
    qv = np.empty_like(q_ord)
    qv[ord_i] = q_ord
    return (qv <= q).tolist(), qv.tolist()


def _boot_p(m: np.ndarray, reps: int = REPS_BOOT) -> float:
    m = np.asarray(m, dtype=float)
    if len(m) < 3 or np.std(m, ddof=1) == 0.0:
        return 1.0
    rng = np.random.default_rng(SEED)
    b = rng.choice(m - m.mean(), size=(int(reps), len(m))).mean(1)
    return float((b >= m.mean()).mean())


def _sharpe_ic90(m: np.ndarray, reps: int = 2000, bloque: int = 3) -> tuple[float, list[float]]:
    m = np.asarray(m, dtype=float)
    n = len(m)
    if n < 3 or m.std(ddof=1) == 0.0:
        return 0.0, [0.0, 0.0]
    rng = np.random.default_rng(SEED)
    sh = []
    for _ in range(reps):
        idx = []
        i = int(rng.integers(n))
        while len(idx) < n:
            idx.append(i)
            i = int(rng.integers(n)) if rng.random() < 1.0 / bloque else (i + 1) % n
        x = m[idx]
        sd = x.std(ddof=1)
        sh.append(0.0 if sd == 0.0 else float(x.mean() / sd * math.sqrt(12.0)))
    return float(m.mean() / m.std(ddof=1) * math.sqrt(12.0)), [float(np.quantile(sh, 0.05)), float(np.quantile(sh, 0.95))]


def _mdd_r(m: np.ndarray) -> float:
    eq = np.cumsum(np.asarray(m, dtype=float))
    peak = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    return float(np.max(peak - eq)) if len(eq) else 0.0


def _neff(corr: np.ndarray) -> float:
    vals = np.linalg.eigvalsh(np.nan_to_num(corr, nan=0.0))
    vals = np.maximum(vals, 0.0)
    s1 = vals.sum()
    s2 = (vals ** 2).sum()
    return float((s1 ** 2) / s2) if s2 > 0 else 1.0


def _bloques(fe: np.ndarray, blq: np.ndarray) -> np.ndarray:
    dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
    bid = np.zeros(len(fe), dtype=np.int64)
    for i in range(1, len(fe)):
        bid[i] = bid[i - 1] + (1 if (blq[i] != blq[i - 1] or (dts[i] - dts[i - 1]).days > 5) else 0)
    return bid


def _dias_cal(f1: int, f2: int) -> int:
    d1 = dt.date(f1 // 10000, f1 // 100 % 100, f1 % 100)
    d2 = dt.date(f2 // 10000, f2 // 100 % 100, f2 % 100)
    return max(int((d2 - d1).days), 1)


def _cargar_vix_causal() -> pd.DataFrame:
    V = pd.read_parquet(VIX_PATH)
    V.index = pd.to_datetime(V.index)
    V = V.sort_index()
    V = V[V.index < pd.Timestamp("2026-10-01")].copy()
    vc = V["vix_close"].astype(float)
    sma20 = vc.rolling(20, min_periods=15).mean()
    m6 = vc.rolling(6, min_periods=6).mean()
    s6 = vc.rolling(6, min_periods=6).std(ddof=1)
    z6 = (vc - m6) / s6.replace(0.0, np.nan)
    fe_vix = np.array([int(d.strftime("%Y%m%d")) for d in V.index], dtype=np.int64)
    return pd.DataFrame({"fecha": fe_vix, "vc": vc.to_numpy(float), "sma20": sma20.to_numpy(float), "z6": z6.to_numpy(float)}).dropna(subset=["vc"]).reset_index(drop=True)


def _vix_previo(fe: np.ndarray, vdf: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    vf = vdf["fecha"].to_numpy(np.int64)
    pos = np.searchsorted(vf, fe, side="left") - 1
    ok = pos >= 0
    idx = np.maximum(pos, 0)
    return (
        np.where(ok, vdf["vc"].to_numpy(float)[idx], np.nan),
        np.where(ok, vdf["sma20"].to_numpy(float)[idx], np.nan),
        np.where(ok, vdf["z6"].to_numpy(float)[idx], np.nan),
    )


def _cargar_nt8_sesiones(sym: str) -> pd.DataFrame:
    D = leer_m1nt8(DATOS_NT8 / f"{sym}_M1_nonadj_utc.parquet")
    fe_m1 = CC.fecha_operativa(D.index)
    u_fe = np.unique(fe_m1)
    bad = [int(f) for f in u_fe if holdout.es_holdout_trade_date(int(f))]
    if bad:
        raise ValueError(f"{sym}: contiene TERMINAL {bad[:3]}")
    bmap = {int(f): holdout.a5_bloque(int(f)) for f in u_fe}
    blq_m1 = np.array([bmap[int(f)] for f in fe_m1], dtype=object)
    M = D[np.isin(blq_m1, ["DESC", "REP", "HOLDOUT"])].sort_index()
    saltos = CC.saltos_por_empalme(M, sym, RN)
    S = CC.resumen_sesiones(M, saltos)
    h, l, c = S["h"].to_numpy(float), S["l"].to_numpy(float), S["c"].to_numpy(float)
    cp = CC._previo(c)
    ok_c = S["contigua"].to_numpy(bool) & np.isfinite(cp)
    tr = np.where(ok_c, np.maximum(h, cp) - np.minimum(l, cp), h - l)
    S["atr"] = CC._previo(pd.Series(tr).rolling(CC.VENTANA_ATR, min_periods=15).mean().to_numpy())
    S["fecha"] = S.index.to_numpy(np.int64)
    S["blq"] = [bmap[int(f)] for f in S["fecha"]]
    return S.reset_index(drop=True)


def _cargar_dk_sesiones(inst: str, tz: str, ap_m: int, ci_m: int, min_ibs: int, mv: int) -> pd.DataFrame:
    D = pd.read_parquet(PARQUET_DK / inst / f"{inst}_m1.parquet")
    if (D["time_utc_ns"] >= holdout.HOLDOUT_APERTURA_UTC_NS).any():
        raise ValueError(f"{inst}: contiene barras TERMINAL >= {holdout.HOLDOUT_APERTURA_UTC_NS}")
    t = pd.to_datetime(D["time_utc_ns"].to_numpy(np.int64), unit="ns", utc=True).tz_convert(tz).tz_localize(None)
    M = pd.DataFrame({
        "o": (0.5 * (D["bid_open"] + D["ask_open"])).to_numpy(float),
        "h": (0.5 * (D["bid_high"] + D["ask_high"])).to_numpy(float),
        "l": (0.5 * (D["bid_low"] + D["ask_low"])).to_numpy(float),
        "c": (0.5 * (D["bid_close"] + D["ask_close"])).to_numpy(float),
        "sp": (D["ask_close"] - D["bid_close"]).to_numpy(float),
    }, index=t).sort_index()
    f_all = (M.index.year * 10000 + M.index.month * 100 + M.index.day).to_numpy(np.int64)
    m_all = (M.index.hour * 60 + M.index.minute).to_numpy(np.int64)
    u_f = np.unique(f_all)
    bmap = {int(f): holdout.a5_bloque(int(f)) for f in u_f if not holdout.es_holdout_trade_date(int(f))}
    keep = np.isin(f_all, [k for k, v in bmap.items() if v in ("DESC", "REP", "HOLDOUT")]) & (m_all >= ap_m) & (m_all < ci_m)
    M = M.loc[keep].copy()
    M["f"] = f_all[keep]
    M["m"] = m_all[keep]
    vf = M.groupby("f")["c"].count()
    vf = vf[vf >= mv].index
    M = M[M["f"].isin(vf)]
    g = M.groupby("f")
    S = pd.DataFrame({
        "fecha": vf.to_numpy(np.int64),
        "o": g["o"].first().to_numpy(float),
        "h": g["h"].max().to_numpy(float),
        "l": g["l"].min().to_numpy(float),
        "c": g["c"].last().to_numpy(float),
    })
    Mibs = M[M["m"] <= min_ibs].groupby("f")
    S["p_ibs"] = Mibs["c"].last().reindex(vf).to_numpy(float)
    S["spread"] = Mibs["sp"].last().reindex(vf).to_numpy(float)
    S = S.dropna().sort_values("fecha").reset_index(drop=True)
    h, l, c = S["h"].to_numpy(float), S["l"].to_numpy(float), S["c"].to_numpy(float)
    cp = np.r_[np.nan, c[:-1]]
    tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    S["atr"] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    S["blq"] = [bmap[int(f)] for f in S["fecha"]]
    return S


def _pares_ftq(S: pd.DataFrame, vdf: pd.DataFrame, target_blq: str) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    fe = S["fecha"].to_numpy(np.int64)
    blq = S["blq"].to_numpy(str)
    bid = _bloques(fe, blq)
    emp = S["empalme"].to_numpy(bool)
    o, c, atr = S["o"].to_numpy(float), S["c16"].to_numpy(float), S["atr"].to_numpy(float)
    vc, sma, _ = _vix_previo(fe, vdf)
    pares, pool = [], []
    d = 0
    while d < len(fe) - 4:
        e = d + 4
        ok_v = blq[d] == target_blq and blq[e] == target_blq and bid[e] == bid[d] and (not emp[d : e + 1].any()) and np.isfinite(atr[d]) and atr[d] > 0 and np.isfinite(o[d]) and np.isfinite(c[e])
        if ok_v:
            pool.append((d, e))
        if ok_v and np.isfinite(vc[d]) and np.isfinite(sma[d]) and vc[d] >= 20.0 and vc[d] > 1.20 * sma[d]:
            pares.append((d, e))
            d = e + 1
        else:
            d += 1
    return pares, pool


def _pares_volcomp(S: pd.DataFrame, vdf: pd.DataFrame, target_blq: str) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    fe = S["fecha"].to_numpy(np.int64)
    blq = S["blq"].to_numpy(str)
    bid = _bloques(fe, blq)
    o, c, atr = S["o"].to_numpy(float), S["c"].to_numpy(float), S["atr"].to_numpy(float)
    _, _, z6 = _vix_previo(fe, vdf)
    pares, pool = [], []
    d = 0
    while d < len(fe) - 2:
        e = d + 2
        ok_v = blq[d] == target_blq and blq[e] == target_blq and bid[e] == bid[d] and np.isfinite(atr[d]) and atr[d] > 0 and np.isfinite(o[d]) and np.isfinite(c[e])
        if ok_v:
            pool.append((d, e))
        if ok_v and np.isfinite(z6[d]) and z6[d] < -1.0:
            pares.append((d, e))
            d = e + 1
        else:
            d += 1
    return pares, pool


def _pares_tt(S: pd.DataFrame, target_blq: str) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    fe = S["fecha"].to_numpy(np.int64)
    blq = S["blq"].to_numpy(str)
    bid = _bloques(fe, blq)
    o, p, atr = S["o"].to_numpy(float), S["p_ibs"].to_numpy(float), S["atr"].to_numpy(float)
    dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
    pool = []
    for i in range(len(fe) - 1):
        if blq[i] != target_blq or not (np.isfinite(atr[i]) and atr[i] > 0):
            continue
        e_p = next((j for j in range(i + 1, min(i + 4, len(fe) - 1) + 1) if p[j] > p[i]), min(i + 4, len(fe) - 1))
        if blq[e_p] == target_blq and bid[e_p] == bid[i]:
            pool.append((i, e_p))
    pares, d = [], 0
    while d < len(fe) - 1:
        is_mon = (dts[d].weekday() == 0) or (dts[d].weekday() == 1 and (d == 0 or (dts[d] - dts[d - 1]).days > 2))
        if blq[d] == target_blq and is_mon and np.isfinite(atr[d]) and atr[d] > 0 and (p[d] - o[d]) / atr[d] < -0.25:
            e = next((j for j in range(d + 1, min(d + 4, len(fe) - 1) + 1) if p[j] > p[d]), min(d + 4, len(fe) - 1))
            if blq[e] == target_blq and bid[e] == bid[d]:
                pares.append((d, e))
                d = e + 1
                continue
        d += 1
    return pares, pool


def _evaluar_pares(
    celda: str,
    mercado: str,
    regla: str,
    S: pd.DataFrame,
    pares: list[tuple[int, int]],
    pool_pares: list[tuple[int, int]],
    col_in: str,
    col_out: str,
    fb_const: float | None,
    fa_const: float | None,
    meses_ho: list[int],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    fe = S["fecha"].to_numpy(np.int64)
    pin = S[col_in].to_numpy(float)
    pout = S[col_out].to_numpy(float)
    atr = S["atr"].to_numpy(float)
    sp = S["spread"].to_numpy(float) if "spread" in S.columns else np.zeros(len(S), dtype=float)

    ops = []
    for d, e in pares:
        rb = (pout[e] - pin[d]) / atr[d]
        fb = (fb_const / atr[d]) if fb_const is not None else (sp[d] / atr[d])
        fa = (fa_const / atr[d]) if fa_const is not None else (2.0 * sp[d] / atr[d])
        ops.append({
            "celda": celda,
            "mercado": mercado,
            "regla": regla,
            "entrada": int(fe[d]),
            "salida": int(fe[e]),
            "noches": _dias_cal(int(fe[d]), int(fe[e])),
            "mes": str(int(fe[d]) // 100),
            "precio_entrada": float(pin[d]),
            "atr_entrada": float(atr[d]),
            "notional_por_1R": float(pin[d] / atr[d]),
            "R_bruto": float(rb),
            "R": float(rb - fb),
            "R_adverso": float(rb - fa),
            "fric_R": float(fb),
        })

    pool_r = []
    for d, e in pool_pares:
        rb = (pout[e] - pin[d]) / atr[d]
        fb = (fb_const / atr[d]) if fb_const is not None else (sp[d] / atr[d])
        pool_r.append(float(rb - fb))

    df = pd.DataFrame(ops)
    ms = df.groupby(df["entrada"] // 100)["R"].sum().reindex(meses_ho).fillna(0.0)
    m_arr = ms.to_numpy(float)
    sh, ic90 = _sharpe_ic90(m_arr)

    pm_med, p_pm = float("nan"), float("nan")
    if len(ops) >= 5 and len(pool_r) >= len(ops):
        arr_p = np.asarray(pool_r, dtype=float)
        obs = float(df["R"].mean())
        sims = np.array([RNG.choice(arr_p, size=len(ops), replace=False).mean() for _ in range(REPS_PLACEBO)])
        pm_med, p_pm = float(sims.mean()), float((sims >= obs).mean())

    return {
        "celda": celda,
        "mercado": mercado,
        "regla": regla,
        "n": int(len(df)),
        "meses": int(len(meses_ho)),
        "ops_mes": float(len(df) / max(len(meses_ho), 1)),
        "noches_med": float(df["noches"].mean()),
        "notional_1R_med": float(df["notional_por_1R"].mean()),
        "R_bruto": float(df["R_bruto"].mean()),
        "R": float(df["R"].mean()),
        "R_adverso": float(df["R_adverso"].mean()),
        "R_mes": float(m_arr.mean()),
        "sharpe": sh,
        "ic90": ic90,
        "p_boot": _boot_p(m_arr),
        "pct_pos": float((m_arr > 0).mean()),
        "mdd_R": _mdd_r(m_arr),
        "pm_med": pm_med,
        "p_pm": p_pm,
        "extra": f"pm={pm_med:+.3f} (p={p_pm:.2f})",
        "mes_serie": ms,
        "episodios": DG.episodios(df[["R", "mes"]].copy(), valor="R", mes="mes")["linea"],
    }, ops


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if HV.aperturas_vigentes(FAMILIA):
        raise RuntimeError(f"{FAMILIA} ya tiene apertura vigente: {HV.aperturas_vigentes(FAMILIA)}")

    print("[1/4] Preparando entradas target-free en HOLDOUT A5 (sin P&L)...", flush=True)
    vdf = _cargar_vix_causal()
    S_gc = _cargar_nt8_sesiones("GC")
    dk_specs = [
        ("DEUIDXEUR", "Europe/Berlin", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("FRAIDXEUR", "Europe/Paris", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("JPNIDXJPY", "Asia/Tokyo", 9 * 60, 15 * 60, 14 * 60 + 55, 220),
    ]
    dk = {s[0]: _cargar_dk_sesiones(*s) for s in dk_specs}

    pares_ftq, pool_ftq = _pares_ftq(S_gc, vdf, "HOLDOUT")
    pares_vc = {inst: _pares_volcomp(dk[inst], vdf, "HOLDOUT") for inst in ("DEUIDXEUR", "FRAIDXEUR", "JPNIDXJPY")}
    pares_tt, pool_tt = _pares_tt(dk["JPNIDXJPY"], "HOLDOUT")

    n_fijo = len(pares_ftq) + sum(len(v[0]) for v in pares_vc.values()) + len(pares_tt)
    plan = HV.plan_potencia(
        "fijo",
        efecto=0.095,  # mitad del promedio DESC+REP de las 5 celdas BH (~+0.19 R/op)
        sd_op=1.00,
        n=n_fijo,
        fuente_efecto="mitad DESC+REP de las 5 celdas BH de DIVERSIFICACION_ORT_20261213",
        alfa=0.05,
    )

    print(f"[2/4] Registrando apertura única A6-2 ({FAMILIA}, n_fijo={n_fijo})...", flush=True)
    HV.registrar_apertura_a6(FAMILIA, CID, 20080101, n_fijo, plan=plan, informativa=True)

    print("[3/4] Calculando P&L y estadísticas HOLDOUT A5...", flush=True)
    with costos.estimados_permitidos(OUT_DIR / "PREREGISTRO.md"):
        fb_gc = costos.friccion_rt_puntos("GC", "base")
        fa_gc = costos.friccion_rt_puntos("GC", "adverso")

    def _meses_ho(S: pd.DataFrame) -> list[int]:
        return sorted({int(f // 100) for f, b, a in zip(S["fecha"], S["blq"], S["atr"]) if b == "HOLDOUT" and np.isfinite(a)})

    m_gc = _meses_ho(S_gc)
    m_dk = {inst: _meses_ho(dk[inst]) for inst in dk}

    res_list, all_ops = [], []
    r_ftq, ops_ftq = _evaluar_pares("FTQ_VIX__GC", "GC", "FTQ_VIX", S_gc, pares_ftq, pool_ftq, "o", "c16", fb_gc, fa_gc, m_gc)
    res_list.append(r_ftq); all_ops.extend(ops_ftq)
    for inst in ("DEUIDXEUR", "FRAIDXEUR", "JPNIDXJPY"):
        p_i, pl_i = pares_vc[inst]
        r_i, ops_i = _evaluar_pares(f"VOLCOMP_M1__{inst}", inst, "VOLCOMP_M1", dk[inst], p_i, pl_i, "o", "c", None, None, m_dk[inst])
        res_list.append(r_i); all_ops.extend(ops_i)
    r_tt, ops_tt = _evaluar_pares("TT_M1__JPNIDXJPY", "JPNIDXJPY", "TT_M1", dk["JPNIDXJPY"], pares_tt, pool_tt, "p_ibs", "p_ibs", None, None, m_dk["JPNIDXJPY"])
    res_list.append(r_tt); all_ops.extend(ops_tt)

    pasa_bh, q_bh = _bh([r["p_boot"] for r in res_list], q=0.10)
    for r, pb, qb in zip(res_list, pasa_bh, q_bh):
        r["pasa_bh"], r["q_bh"] = bool(pb), float(qb)

    pd.DataFrame(all_ops).to_csv(OUT_DIR / "OPS_HOLDOUT_A5_DIV_ORT.csv.gz", index=False, compression="gzip")

    # Sub-canasta VOLCOMP_M1_3 en HOLDOUT A5
    vc_cells = [r for r in res_list if r["regla"] == "VOLCOMP_M1"]
    df_vc_ho = pd.concat([r["mes_serie"] for r in vc_cells], axis=1).fillna(0.0)
    m_vc_ho = df_vc_ho.mean(axis=1).sort_index()
    sh_vc, ic_vc = _sharpe_ic90(m_vc_ho.to_numpy(float))
    p_vc = _boot_p(m_vc_ho.to_numpy(float))
    mdd_vc = _mdd_r(m_vc_ho.to_numpy(float))

    print("[4/4] Evaluando Super-Cartera Limpia en HOLDOUT A5 con pesos ex-ante DESC+REP...", flush=True)
    # Desviaciones estándar ex-ante (DESC+REP únicamente)
    div_prev = json.loads(SCRATCH_DIV.read_text(encoding="utf-8"))
    sd_temp_intl4 = float(pd.Series(div_prev["base_4p"]["TEMP_INTL4"]).std(ddof=1))

    # Calcular series DESC+REP exactas para FTQ_VIX__GC, VOLCOMP_M1_3, TT_M1__JPNIDXJPY
    def _serie_dr(S: pd.DataFrame, pairs_d: list[tuple[int, int]], col_in: str, col_out: str, fb_c: float | None) -> pd.Series:
        fe = S["fecha"].to_numpy(np.int64)
        pin, pout, atr = S[col_in].to_numpy(float), S[col_out].to_numpy(float), S["atr"].to_numpy(float)
        sp = S["spread"].to_numpy(float) if "spread" in S.columns else np.zeros(len(S), dtype=float)
        ms_dr = sorted({int(f // 100) for f, b, a in zip(fe, S["blq"], atr) if b in ("DESC", "REP") and np.isfinite(a)})
        rows = []
        for d, e in pairs_d:
            rb = (pout[e] - pin[d]) / atr[d]
            fb = (fb_c / atr[d]) if fb_c is not None else (sp[d] / atr[d])
            rows.append((int(fe[d]) // 100, rb - fb))
        return pd.DataFrame(rows, columns=["m", "R"]).groupby("m")["R"].sum().reindex(ms_dr).fillna(0.0)

    p_ftq_dr = _pares_ftq(S_gc, vdf, "DESC")[0] + _pares_ftq(S_gc, vdf, "REP")[0]
    s_ftq_dr = _serie_dr(S_gc, p_ftq_dr, "o", "c16", fb_gc)

    vc_dr_list = []
    for inst in ("DEUIDXEUR", "FRAIDXEUR", "JPNIDXJPY"):
        p_d = _pares_volcomp(dk[inst], vdf, "DESC")[0] + _pares_volcomp(dk[inst], vdf, "REP")[0]
        vc_dr_list.append(_serie_dr(dk[inst], p_d, "o", "c", None))
    s_vc3_dr = pd.concat(vc_dr_list, axis=1).fillna(0.0).mean(axis=1)

    p_tt_dr = _pares_tt(dk["JPNIDXJPY"], "DESC")[0] + _pares_tt(dk["JPNIDXJPY"], "REP")[0]
    s_tt_dr = _serie_dr(dk["JPNIDXJPY"], p_tt_dr, "p_ibs", "p_ibs", None)

    # Cripto DESC+REP (Lighter post-only y Binance BNB post-only)
    cr = pd.read_csv(SER_CRIPTO)
    cr["mes"] = cr["dt"].str.slice(0, 7).str.replace("-", "").astype(int)
    cr_dr_s = cr[cr["bloque"].isin(["DESC", "REP"])].groupby("mes")["combo_50_50_lighter_postonly"].sum()
    sd_cripto = float(cr_dr_s.std(ddof=1))

    # IBS_US2 (YM+RTY) DESC+REP SD ex-ante desde M1 NT8
    s_ibs2_dr_parts = []
    for sym in ("YM", "RTY"):
        S_u = _cargar_nt8_sesiones(sym)
        fe_u = S_u["fecha"].to_numpy(np.int64)
        blq_u = S_u["blq"].to_numpy(str)
        bid_u = _bloques(fe_u, blq_u)
        emp_u = S_u["empalme"].to_numpy(bool)
        c_u, h_u, l_u, atr_u = S_u["c"].to_numpy(float), S_u["h"].to_numpy(float), S_u["l"].to_numpy(float), S_u["atr"].to_numpy(float)
        v_u = np.where((h_u - l_u) > 0, (c_u - l_u) / np.where((h_u - l_u) > 0, h_u - l_u, 1.0), np.nan)
        with costos.estimados_permitidos(OUT_DIR / "PREREGISTRO.md"):
            fb_u = costos.friccion_rt_puntos(sym, "base")
        ms_u = sorted({int(f // 100) for f, b, a in zip(fe_u, blq_u, atr_u) if b in ("DESC", "REP") and np.isfinite(a)})
        rows_u, d = [], 0
        while d < len(fe_u) - 1:
            if blq_u[d] in ("DESC", "REP") and np.isfinite(v_u[d]) and v_u[d] < 0.10 and np.isfinite(atr_u[d]) and atr_u[d] > 0:
                e = next((j for j in range(d + 1, min(d + 10, len(fe_u) - 1) + 1) if np.isfinite(v_u[j]) and v_u[j] > 0.50), min(d + 10, len(fe_u) - 1))
                if blq_u[e] == blq_u[d] and bid_u[e] == bid_u[d] and (not emp_u[d : e + 1].any()):
                    rows_u.append((int(fe_u[d]) // 100, (c_u[e] - c_u[d] - fb_u) / atr_u[d]))
                    d = e + 1
                    continue
            d += 1
        s_ibs2_dr_parts.append(pd.DataFrame(rows_u, columns=["m", "R"]).groupby("m")["R"].sum().reindex(ms_u).fillna(0.0))
    s_ibs2_dr = pd.concat(s_ibs2_dr_parts, axis=1).fillna(0.0).mean(axis=1)
    sd_ibs2 = float(s_ibs2_dr.std(ddof=1))

    sds_ex_ante = {
        "IBS_US2": sd_ibs2,
        "TEMPORADA_INTL4": sd_temp_intl4,
        "CRIPTO": sd_cripto,
        "VOLCOMP_M1_3": float(s_vc3_dr.std(ddof=1)),
        "FTQ_VIX__GC": float(s_ftq_dr.std(ddof=1)),
        "TT_M1__JPNIDXJPY": float(s_tt_dr.std(ddof=1)),
    }

    # Series mensuales reales ya emitidas en HOLDOUT A5
    df_ibs_ho = pd.read_csv(OPS_IBS_HO)
    df_ibs2_ho = df_ibs_ho[df_ibs_ho["mercado"].isin(["YM", "RTY"])]
    m_all_ibs = sorted({int(x) for x in df_ibs2_ho["mes"].unique()})
    s_ibs2_ho = pd.concat([
        df_ibs2_ho[df_ibs2_ho["mercado"] == s].groupby("mes")["R"].sum().reindex(m_all_ibs).fillna(0.0)
        for s in ("YM", "RTY")
    ], axis=1).mean(axis=1)

    df_intl_ho = pd.read_csv(OPS_INTL_HO)
    df_tmp4_ho = df_intl_ho[df_intl_ho["regla"] == "TEMPORADA"]
    s_tmp4_ho = pd.concat([
        df_tmp4_ho[df_tmp4_ho["mercado"] == s].groupby("mes")["R"].sum().reindex(m_dk["DEUIDXEUR"]).fillna(0.0)
        for s in ("DEUIDXEUR", "FRAIDXEUR", "JPNIDXJPY", "AUSIDXAUD")
    ], axis=1).mean(axis=1)

    s_cr_ho = cr[cr["bloque"] == "HOLDOUT"].groupby("mes")["combo_50_50_lighter_postonly"].sum().sort_index()
    s_ftq_ho = r_ftq["mes_serie"]
    s_tt_ho = r_tt["mes_serie"]

    # Ventana larga M1 HOLDOUT A5 (2016–2026-09, ~33 meses sin cripto)
    m_larga = sorted(set(s_ibs2_ho.index) & set(s_tmp4_ho.index) & set(m_vc_ho.index) & set(s_ftq_ho.index) & set(s_tt_ho.index))
    df_larga = pd.DataFrame({
        "IBS_US2": s_ibs2_ho.reindex(m_larga).fillna(0.0) / sds_ex_ante["IBS_US2"],
        "TEMPORADA_INTL4": s_tmp4_ho.reindex(m_larga).fillna(0.0) / sds_ex_ante["TEMPORADA_INTL4"],
        "VOLCOMP_M1_3": m_vc_ho.reindex(m_larga).fillna(0.0) / sds_ex_ante["VOLCOMP_M1_3"],
        "FTQ_VIX__GC": s_ftq_ho.reindex(m_larga).fillna(0.0) / sds_ex_ante["FTQ_VIX__GC"],
        "TT_M1__JPNIDXJPY": s_tt_ho.reindex(m_larga).fillna(0.0) / sds_ex_ante["TT_M1__JPNIDXJPY"],
    })

    # Ventana común con Cripto en HOLDOUT A5 (2021–2026-09, ~18 meses)
    m_comun = sorted(set(m_larga) & set(s_cr_ho.index))
    df_comun = df_larga.loc[m_comun].copy()
    df_comun["CRIPTO"] = s_cr_ho.reindex(m_comun).fillna(0.0) / sds_ex_ante["CRIPTO"]

    # Qué celdas nuevas pasan criterio HOLDOUT (R neto > 0 y R adverso > 0)
    sobrev_ho = [r["celda"] for r in res_list if r["R"] > 0 and r["R_adverso"] > 0]

    combos = {}
    for nombre, df_sub, cols in [
        ("Base 2P (IBS2 + TEMP_INTL4) [33m]", df_larga, ["IBS_US2", "TEMPORADA_INTL4"]),
        ("Base 2P + VOLCOMP_M1_3 [33m]", df_larga, ["IBS_US2", "TEMPORADA_INTL4", "VOLCOMP_M1_3"]),
        ("5 Pilares Macro s/Cripto [33m]", df_larga, ["IBS_US2", "TEMPORADA_INTL4", "VOLCOMP_M1_3", "FTQ_VIX__GC", "TT_M1__JPNIDXJPY"]),
        ("Base 3P (IBS2 + TEMP_INTL4 + CRIPTO) [18m]", df_comun, ["IBS_US2", "TEMPORADA_INTL4", "CRIPTO"]),
        ("Super-Cartera + VOLCOMP_M1_3 [18m]", df_comun, ["IBS_US2", "TEMPORADA_INTL4", "CRIPTO", "VOLCOMP_M1_3"]),
        ("Super-Cartera Completa 6P [18m]", df_comun, ["IBS_US2", "TEMPORADA_INTL4", "CRIPTO", "VOLCOMP_M1_3", "FTQ_VIX__GC", "TT_M1__JPNIDXJPY"]),
    ]:
        z = df_sub[cols].mean(axis=1).to_numpy(float)
        sh, ic = _sharpe_ic90(z)
        combos[nombre] = {
            "n_meses": len(z),
            "media_z": float(z.mean()),
            "sharpe": sh,
            "ic90": ic,
            "p_boot": _boot_p(z),
            "mdd_z": _mdd_r(z),
            "pct_pos": float((z > 0).mean()),
            "neff": _neff(df_sub[cols].corr().to_numpy()),
            "serie": {int(idx): float(val) for idx, val in zip(df_sub.index, z)},
        }

    SCRATCH_OUT.parent.mkdir(parents=True, exist_ok=True)
    SCRATCH_OUT.write_text(json.dumps({
        "celdas": {r["celda"]: {int(k): float(v) for k, v in r["mes_serie"].items()} for r in res_list},
        "volcomp_m1_3": {int(k): float(v) for k, v in m_vc_ho.items()},
        "sds_ex_ante": sds_ex_ante,
        "df_larga": {c: {int(k): float(v) for k, v in df_larga[c].items()} for c in df_larga.columns},
        "df_comun": {c: {int(k): float(v) for k, v in df_comun[c].items()} for c in df_comun.columns},
        "combos": combos,
        "corr_comun": df_comun.corr().round(3).to_dict(),
    }, indent=2), encoding="utf-8")

    elapsed = time.perf_counter() - t0
    L = [
        "# Resultado Lectura Única A6-2 `HOLDOUT A5` — `DIVERSIFICACION_ORT_20261213` (`5` celdas BH)",
        "",
        f"Estado: RESULTADO HOLDOUT A5 (primera lectura informativa A6-2). Pre-registro: `PREREGISTRO.md`. Tiempo: `{elapsed:.1f}s`.",
        "Gobernanza: `TERMINAL >= 2026-10-01` 100% SELLADO; apertura registrada en `HOLDOUT_VENTANAS.jsonl` antes de calcular P&L.",
        "",
        "## 1. Desempeño individual de las `5` celdas congeladas en `HOLDOUT A5`",
        "",
        "| Celda | `n` (`m`) | `ops/m` | Noches | Noc/`1R` | Bruto `R` | **Neto `R`** | Adv `R` | `R/mes` | **`Sharpe` (`IC90`)** | `p_boot` (`q_BH`) | Placebo momento |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for r in res_list:
        mark = " **BH**" if r["pasa_bh"] else ""
        L.append(
            f"| **{r['celda']}**{mark} | {r['n']} ({r['meses']}) | {r['ops_mes']:.2f} | {r['noches_med']:.1f} | {r['notional_1R_med']:.0f}x | "
            f"{r['R_bruto']:+.3f} | **{r['R']:+.3f}** | {r['R_adverso']:+.3f} | {r['R_mes']:+.3f} | "
            f"**{r['sharpe']:.2f}** (`[{r['ic90'][0]:+.2f}, {r['ic90'][1]:+.2f}]`) | {r['p_boot']:.4f} (`{r['q_bh']:.3f}`) | {r['extra']} |"
        )
    L += [
        "",
        f"- **Sub-canasta `VOLCOMP_M1_3` (`DEUIDXEUR + FRAIDXEUR + JPNIDXJPY`, `{len(m_vc_ho)}` meses `HOLDOUT A5`):** "
        f"`R/mes = {m_vc_ho.mean():+.3f}`, **`Sharpe = {sh_vc:.2f}`** (`IC90 [{ic_vc[0]:+.2f}, {ic_vc[1]:+.2f}]`), "
        f"`p_boot = {p_vc:.4f}`, `{(m_vc_ho > 0).mean()*100:.0f}%` meses positivos, `MDD = {mdd_vc:.2f} R`.",
        "",
        "## 2. Contribución incremental en `HOLDOUT A5` con pesos `1/SD` ex-ante (`DESC+REP`)",
        f"Pesos ex-ante `SD(DESC+REP)`: `IBS_US2={sds_ex_ante['IBS_US2']:.3f}`, `TEMPORADA_INTL4={sds_ex_ante['TEMPORADA_INTL4']:.3f}`, "
        f"`CRIPTO(Lighter)={sds_ex_ante['CRIPTO']:.1f} bps`, `VOLCOMP_M1_3={sds_ex_ante['VOLCOMP_M1_3']:.3f}`, "
        f"`FTQ_VIX__GC={sds_ex_ante['FTQ_VIX__GC']:.3f}`, `TT_M1__JPNIDXJPY={sds_ex_ante['TT_M1__JPNIDXJPY']:.3f}`.",
        "",
        "| Cartera `HOLDOUT A5` | Meses | Media `z` | **`Sharpe` (`IC90`)** | `p_boot` | `MDD (z)` | `% meses > 0` | `N_eff` |",
        "|---|---:|---:|---|---:|---:|---:|---:|",
    ]
    for nombre, d in combos.items():
        L.append(
            f"| **{nombre}** | {d['n_meses']} | {d['media_z']:+.3f} | **{d['sharpe']:.2f}** (`[{d['ic90'][0]:+.2f}, {d['ic90'][1]:+.2f}]`) | "
            f"{d['p_boot']:.4f} | {d['mdd_z']:.2f} | {d['pct_pos']*100:.0f}% | {d['neff']:.2f} |"
        )

    L += [
        "",
        f"Lectura en dos preguntas: celdas con neto>0 y adverso>0 en HOLDOUT A5 `{sobrev_ho}`; "
        f"`VOLCOMP_M1_3 Sh={sh_vc:.2f} (p={p_vc:.4f})`; Super-Cartera 6P (`{combos['Super-Cartera Completa 6P [18m]']['n_meses']}m`) "
        f"`Sh={combos['Super-Cartera Completa 6P [18m]']['sharpe']:.2f}` vs Base 3P `Sh={combos['Base 3P (IBS2 + TEMP_INTL4 + CRIPTO) [18m]']['sharpe']:.2f}`.",
        f"Frecuencia: {sum(r['n'] for r in res_list)} ops evaluadas en HOLDOUT A5 (~{sum(r['ops_mes'] for r in res_list):.1f} ops/mes en fase M1).",
        f"Episodios: {r_ftq.get('episodios', 'n/a')} (FTQ_VIX__GC); {vc_cells[0].get('episodios', 'n/a')} (VOLCOMP_M1__DEUIDXEUR).",
    ]
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_DIR / 'RESULTADO.md'} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
