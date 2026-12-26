#!/usr/bin/env python3
"""Track 2: Evaluación profunda y cartera ortogonal de 3 flujos fuera de NQ:
  1. MGC reapertura (18:05 ref, 18:06-20:00 trigger -> 02:00 NY, thr=0.30 & 0.20 ATR)
  2. SIL reapertura (18:05 ref, 18:06-20:00 trigger -> 02:00 NY, thr=0.30 & 0.20 ATR)
  3. 6J / M6J Fix Tokio (09:55 JST días 25 y último hábil -> 02:00 NY)

Reglas de gobernanza:
- Estrictamente DESC (< 2026-10-01). Cero lecturas de P&L en REP, HOLDOUT, EMBARGO o TERMINAL.
- Compara HIST_COMPLETO_DESC (ATR20 causal sobre historia continua pre-holdout, evaluando SOLO días DESC,
  siguiendo el hallazgo de `historia_oculta_20261226`, commit 5b5b1848b) vs SOLO_DESC_CONTIGUO (paridad P1).
- Usa spreads reales medidos en ticks (`P3` 263M ticks + `RESULTADO_LOTE2.json`).
- Reloj exacto `Asia/Tokyo` 09:55 -> `America/New_York` (maneja DST de EE.UU. sin errores).
- Simulación Lucid Flex 50K / 150K y cuenta cash combinando con TRZV V2 (`DAILY_R.json` en scratch).
"""
from __future__ import annotations

import calendar
import datetime as dt
import json
import math
import sys
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque
from edgelab.metasimu.roll_nt8 import detectar_rolls
from edgelab.research import diagnostico_grilla as DG
from edgelab.sdk import senales as Q

STAGE_M1 = Path(r"C:\EdgeLab\m1_futuros_stage")
DAILY_R_DIR = Path(r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\scratch\daily_r")
OUT_DIR = ROOT / "docs/research/flujos_ortogonales_3patas_20261226"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TZ_NY = ZoneInfo("America/New_York")
TZ_TYO = ZoneInfo("Asia/Tokyo")

# Especificaciones y costos reales medidos en ticks (P3 + LOTE2)
SPEC = {
    "MGC": {
        "file": ROOT / "data/m1nt8/GC_M1_nonadj_utc.parquet",
        "tick": 0.1,
        "pt_usd": 10.0,
        "sp_ent_t": 3.88,    # promedio 18-20 NY en P3 (4.99, 3.37, 3.27)
        "sp_ext_t": 2.70,    # 02:00 NY en P3
        "fee_rt_usd": 1.64,
    },
    "SIL": {
        "file": STAGE_M1 / "SI_M1_nonadj_utc.parquet",
        "tick": 0.005,
        "pt_usd": 1000.0,
        "sp_ent_t": 2.95,    # LOTE2 17-18 CT
        "sp_ext_t": 1.95,    # LOTE2 01 CT
        "fee_rt_usd": 2.44,
    },
    "6J": {
        "file": STAGE_M1 / "6J_M1_nonadj_utc.parquet",
        "tick": 0.0000005,
        "pt_usd": 12_500_000.0,
        "sp_ent_t": 1.07,    # P3 19-20 NY (94% a 1 tick)
        "sp_ext_t": 1.06,    # P3 02:00 NY
        "fee_rt_usd": 4.30,
    },
    "M6J": {
        "file": STAGE_M1 / "6J_M1_nonadj_utc.parquet",
        "tick": 0.000001,
        "pt_usd": 1_250_000.0,
        # M6J es 1/10 de 6J; si se compara con el spread de 6J en ticks de 6J (0.0000005):
        # 1.065 * 0.0000005 * 1.25M = $0.6656 (también se estresa a 1.5x y 2x!)
        "sp_ent_t": 0.535,   # en ticks de M6J (equivale a 1.07 ticks de 6J)
        "sp_ext_t": 0.530,   # en ticks de M6J (equivale a 1.06 ticks de 6J)
        "fee_rt_usd": 1.24,
    },
}

STOP_GRID: list[float | None] = [None, 0.40, 0.60, 0.80, 1.00]


def _load_preholdout_m1(fp: Path) -> pd.DataFrame:
    D = pd.read_parquet(fp, columns=["open", "high", "low", "close"])
    if "datetime" in D.columns:
        idx = pd.to_datetime(D["datetime"])
    else:
        idx = pd.to_datetime(D.index)
    if idx.tz is None:
        idx = idx.tz_localize("UTC")
    else:
        idx = idx.tz_convert("UTC")
    ny = idx.tz_convert("America/New_York").tz_localize(None)
    ny_s = ny + pd.Timedelta(hours=6)
    ses = (ny_s.year.to_numpy(np.int64) * 10000 + ny_s.month.to_numpy(np.int64) * 100 + ny_s.day.to_numpy(np.int64))
    keep = ses < HOLDOUT_PRIMERA_SESION_INT
    D = D.iloc[keep].copy()
    ny = ny[keep]
    ses = ses[keep]
    D["ses"] = ses
    D["ny_min"] = (ny.hour * 60 + ny.minute).to_numpy(np.int32)
    return D


def _build_atr_maps(D: pd.DataFrame, sym_key: str) -> tuple[dict[int, float], dict[int, float], set[int], int]:
    """Devuelve (atr_hist_completo, atr_solo_desc_contiguo, roll_sessions, n_rolls)."""
    g = D.groupby("ses", sort=True).agg(hi=("high", "max"), lo=("low", "min"), op=("open", "first"), cl=("close", "last"))
    g["rng"] = g["hi"] - g["lo"]
    # Detectar saltos de roll CME (sin mirar P&L) con detectar_rolls si aplica, o fallback salto overnight > 4x mediana
    roll_ses: set[int] = set()
    try:
        # detectar_rolls espera Series/DF con índice Datetime o fechas; usamos wrapper seguro sobre `g`
        g_idx = pd.to_datetime(g.index.astype(str), format="%Y%m%d")
        df_roll = pd.DataFrame(
            {"open": g["op"].to_numpy(), "high": g["hi"].to_numpy(), "low": g["lo"].to_numpy(), "close": g["cl"].to_numpy()},
            index=g_idx,
        )
        found = detectar_rolls(df_roll, sym_key if sym_key in ("GC", "SI", "6J") else "GC")
        if hasattr(found, "__iter__"):
            for x in found:
                if hasattr(x, "strftime"):
                    roll_ses.add(int(x.strftime("%Y%m%d")))
                elif isinstance(x, (int, np.integer)):
                    roll_ses.add(int(x))
                elif isinstance(x, str) and len(x) >= 10:
                    roll_ses.add(int(x[:10].replace("-", "")))
    except Exception:
        # Fallback determinista por salto de cierre->apertura extremo (>5x mediana de rango diario)
        prev_cl = g["cl"].shift(1)
        med_rng = float(g["rng"].median()) if len(g) else 1.0
        jump = (g["op"] - prev_cl).abs()
        roll_idx = g.index[(jump > 5.0 * med_rng) & (prev_cl > 0)]
        roll_ses = set(int(s) for s in roll_idx)

    # 1. HIST_COMPLETO_DESC: ATR20 causal sobre TODA la historia pre-holdout (< 2026-10-01), saltando días roll
    rng_clean = g["rng"].where(~g.index.isin(roll_ses), np.nan)
    atr_full = rng_clean.shift(1).rolling(20, min_periods=15).mean().ffill()
    atr_full_map = {int(s): float(v) for s, v in atr_full.items() if np.isfinite(v) and v > 0}

    # 2. SOLO_DESC_CONTIGUO (paridad exacta con P1): solo sesiones DESC, reset cuando gap > 5 días
    desc_ses = [int(s) for s in g.index if a5_bloque(int(s)) == "DESC"]
    gd = g.loc[desc_ses].copy()
    gd["rng_c"] = gd["rng"].where(~gd.index.isin(roll_ses), np.nan)
    ts_d = pd.to_datetime(gd.index.astype(str), format="%Y%m%d")
    gaps = np.r_[99, np.diff(ts_d.to_numpy()).astype("timedelta64[D]").astype(int)]
    seg = (gaps > 5).cumsum()
    atr_desc = gd.groupby(seg)["rng_c"].transform(lambda s: s.shift(1).rolling(20, min_periods=20).mean())
    atr_desc_map = {int(s): float(v) for s, v in atr_desc.items() if np.isfinite(v) and v > 0}

    return atr_full_map, atr_desc_map, roll_ses, len(roll_ses)


def _stats_trades(df: pd.DataFrame, desc_months: list[str], extra_meta: dict[str, Any]) -> dict[str, Any]:
    if df.empty:
        return {"n": 0, **extra_meta}

    def _st(sub: pd.DataFrame, col: str) -> tuple[float, float]:
        if len(sub) < 2:
            return (round(float(sub[col].mean()), 4) if len(sub) else 0.0), 0.0
        v = sub[col].to_numpy(float)
        sd = float(v.std(ddof=1))
        return round(float(v.mean()), 4), round(float(v.mean() / (sd / math.sqrt(len(v)))) if sd > 0 else 0.0, 2)

    g_m, g_t = _st(df, "gross_atr")
    n1_m, n1_t = _st(df, "net_1x_atr")
    n15_m, n15_t = _st(df, "net_15_atr")
    n2_m, n2_t = _st(df, "net_2x_atr")
    p19_m, p19_t = _st(df[df["year"] >= 2019], "net_1x_atr")
    par_m, par_t = _st(df[df["year"] % 2 == 0], "net_1x_atr")
    imp_m, imp_t = _st(df[df["year"] % 2 == 1], "net_1x_atr")
    eq_usd = df["net_1x_usd"].cumsum()
    dd_usd = float((eq_usd - eq_usd.cummax().clip(lower=0.0)).min())
    stops_hit = int((df["exit_reason"] == "STOP").sum())
    n_m = max(1, len(desc_months))
    return {
        **extra_meta,
        "n": int(len(df)),
        "ops_mes": round(len(df) / n_m, 2),
        "stops_hit_pct": round(100.0 * stops_hit / len(df), 1),
        "cost_atr_1x": round(float(df["cost_atr_1x"].mean()), 4),
        "gross_atr": g_m, "gross_t": g_t,
        "net_1x_atr": n1_m, "net_1x_t": n1_t,
        "net_15_atr": n15_m, "net_15_t": n15_t,
        "net_2x_atr": n2_m, "net_2x_t": n2_t,
        "y2019_n": int((df["year"] >= 2019).sum()),
        "y2019_net_atr": p19_m, "y2019_t": p19_t,
        "pares_net_atr": par_m, "pares_t": par_t,
        "impares_net_atr": imp_m, "impares_t": imp_t,
        "wr_pct": round(100.0 * float((df["net_1x_usd"] > 0).mean()), 1),
        "usd_1x_mean": round(float(df["net_1x_usd"].mean()), 1),
        "usd_1x_std": round(float(df["net_1x_usd"].std(ddof=1)) if len(df) > 1 else 0.0, 1),
        "usd_1x_sum": round(float(df["net_1x_usd"].sum()), 0),
        "usd_dd": round(dd_usd, 0),
        "worst_usd": round(float(df["net_1x_usd"].min()), 1),
        "frecuencia": DG.frecuencia(df.rename(columns={"net_1x_atr": "R"})[["R", "mes"]], n_m)["linea"],
        "episodios": DG.episodios(df.rename(columns={"net_1x_atr": "R"})[["R", "mes"]])["linea"],
    }


def _sim_reapertura(
    D: pd.DataFrame,
    spec_name: str,
    atr_map: dict[int, float],
    roll_ses: set[int],
    thr_atr: float,
    stop_atr: float | None,
) -> pd.DataFrame:
    cfg = SPEC[spec_name]
    tk = cfg["tick"]
    pt_usd = cfg["pt_usd"]
    half_rt_pts = 0.5 * (cfg["sp_ent_t"] + cfg["sp_ext_t"]) * tk
    fee_usd = cfg["fee_rt_usd"]

    # Filtrar solo sesiones DESC (y no roll)
    ses_vals = D["ses"].to_numpy()
    u_desc = sorted(int(s) for s in np.unique(ses_vals) if a5_bloque(int(s)) == "DESC" and int(s) not in roll_ses)
    rows = []
    # Pre-agrupar una sola vez por sesión
    by_ses = {int(k): v for k, v in D[D["ses"].isin(u_desc)].groupby("ses", sort=True)}
    for ses in u_desc:
        atr = atr_map.get(ses)
        if atr is None or not (atr > 0):
            continue
        df_s = by_ses.get(ses)
        if df_s is None:
            continue
        m_min = df_s["ny_min"].to_numpy()
        o = df_s["open"].to_numpy(float)
        h = df_s["high"].to_numpy(float)
        l = df_s["low"].to_numpy(float)
        c = df_s["close"].to_numpy(float)

        i_ref = np.flatnonzero(m_min == 1085)  # 18:05 NY
        if len(i_ref) == 0:
            continue
        ref = float(c[i_ref[0]])
        i_win = np.flatnonzero((m_min >= 1086) & (m_min <= 1200))
        if len(i_win) == 0:
            continue
        dev = c[i_win] - ref
        hits = np.flatnonzero(np.abs(dev) >= thr_atr * atr)
        if len(hits) == 0:
            continue
        ih = int(i_win[hits[0]])
        ie = ih + 1  # entrada a mercado apertura minuto siguiente
        if ie >= len(o) or m_min[ie] > 1205:
            continue
        side = -1.0 if dev[hits[0]] > 0 else 1.0
        px_e = float(o[ie])
        # Salida objetivo 02:00 NY (m_min >= 120 y < 1020)
        i_ext = np.flatnonzero((m_min >= 120) & (m_min <= 135))
        if len(i_ext) == 0:
            continue
        ix = int(i_ext[0])
        if ix <= ie:
            continue
        px_x = float(o[ix])
        reason = "TIME_0200"

        if stop_atr is not None and stop_atr > 0:
            stop_px = px_e - side * stop_atr * atr
            for k in range(ie, ix):
                if side > 0 and l[k] <= stop_px:
                    px_x = min(stop_px, o[k]) if k > ie else stop_px
                    reason = "STOP"
                    break
                if side < 0 and h[k] >= stop_px:
                    px_x = max(stop_px, o[k]) if k > ie else stop_px
                    reason = "STOP"
                    break

        gross_pts = side * (px_x - px_e)
        net_1x_usd = (gross_pts - half_rt_pts) * pt_usd - fee_usd
        net_15_usd = (gross_pts - 1.5 * half_rt_pts) * pt_usd - fee_usd
        net_2x_usd = (gross_pts - 2.0 * half_rt_pts) * pt_usd - fee_usd
        rows.append({
            "ses": int(ses), "year": int(ses) // 10000, "mes": str(int(ses))[:6],
            "gross_atr": gross_pts / atr,
            "cost_atr_1x": (half_rt_pts + fee_usd / pt_usd) / atr,
            "net_1x_atr": (net_1x_usd / pt_usd) / atr,
            "net_15_atr": (net_15_usd / pt_usd) / atr,
            "net_2x_atr": (net_2x_usd / pt_usd) / atr,
            "net_1x_usd": net_1x_usd,
            "exit_reason": reason,
        })
    return pd.DataFrame(rows)


def _tokyo_fix_entry_ny_min(ses_int: int) -> tuple[bool, int]:
    """Devuelve (es_dia_25_o_ultimo_habil, ny_min_0955_jst) para la sesión CME `ses_int`.

    Nota: el Fix Tokio 09:55 JST del día calendario `D` ocurre la tarde-noche NY de `D-1`,
    que pertenece exactamente a la sesión CME etiquetada `D`!
    """
    y = ses_int // 10000
    m = (ses_int // 100) % 100
    d = ses_int % 100
    cur_d = dt.date(y, m, d)
    if cur_d.weekday() >= 5:
        return False, -1
    # Día 25 o viernes previo si cae sábado/domingo
    d25 = dt.date(y, m, 25)
    if d25.weekday() == 5:
        d25 = dt.date(y, m, 24)
    elif d25.weekday() == 6:
        d25 = dt.date(y, m, 23)
    # Último día hábil del mes
    last_dom = calendar.monthrange(y, m)[1]
    d_last = dt.date(y, m, last_dom)
    while d_last.weekday() >= 5:
        d_last -= dt.timedelta(days=1)
    if cur_d != d25 and cur_d != d_last:
        return False, -1
    # Convertir exactamente 09:55 JST del día cur_d a America/New_York
    dt_tyo = dt.datetime(y, m, d, 9, 55, tzinfo=TZ_TYO)
    dt_ny = dt_tyo.astimezone(TZ_NY)
    return True, dt_ny.hour * 60 + dt_ny.minute


def _sim_6j_tokio(
    D: pd.DataFrame,
    spec_name: str,
    atr_map: dict[int, float],
    roll_ses: set[int],
    stop_atr: float | None,
    delay_min: int = 1,
) -> pd.DataFrame:
    cfg = SPEC[spec_name]
    tk = cfg["tick"]
    pt_usd = cfg["pt_usd"]
    half_rt_pts = 0.5 * (cfg["sp_ent_t"] + cfg["sp_ext_t"]) * tk
    fee_usd = cfg["fee_rt_usd"]

    ses_vals = D["ses"].to_numpy()
    u_desc = [int(s) for s in np.unique(ses_vals) if a5_bloque(int(s)) == "DESC" and int(s) not in roll_ses]
    cand = {}
    for s in u_desc:
        ok, ny_m = _tokyo_fix_entry_ny_min(s)
        if ok:
            cand[s] = ny_m
    if not cand:
        return pd.DataFrame()
    by_ses = {int(k): v for k, v in D[D["ses"].isin(list(cand.keys()))].groupby("ses", sort=True)}
    rows = []
    for ses, fix_min in sorted(cand.items()):
        atr = atr_map.get(ses)
        if atr is None or not (atr > 0):
            continue
        df_s = by_ses.get(ses)
        if df_s is None:
            continue
        m_min = df_s["ny_min"].to_numpy()
        o = df_s["open"].to_numpy(float)
        h = df_s["high"].to_numpy(float)
        l = df_s["low"].to_numpy(float)
        # Entrada a mercado en fix_min + delay_min (barra de entrada en tarde-noche NY: >= 1080)
        target_min = fix_min + delay_min
        i_ent = np.flatnonzero((m_min >= target_min) & (m_min <= target_min + 10) & (m_min >= 1080))
        if len(i_ent) == 0:
            continue
        ie = int(i_ent[0])
        px_e = float(o[ie])
        # Salida 02:00 NY (m_min 120..135)
        i_ext = np.flatnonzero((m_min >= 120) & (m_min <= 135))
        if len(i_ext) == 0:
            continue
        ix = int(i_ext[0])
        if ix <= ie:
            continue
        px_x = float(o[ix])
        reason = "TIME_0200"
        side = 1.0  # comprar 6J / M6J tras fix Tokio

        if stop_atr is not None and stop_atr > 0:
            stop_px = px_e - side * stop_atr * atr
            for k in range(ie, ix):
                if l[k] <= stop_px:
                    px_x = min(stop_px, o[k]) if k > ie else stop_px
                    reason = "STOP"
                    break

        gross_pts = side * (px_x - px_e)
        net_1x_usd = (gross_pts - half_rt_pts) * pt_usd - fee_usd
        net_15_usd = (gross_pts - 1.5 * half_rt_pts) * pt_usd - fee_usd
        net_2x_usd = (gross_pts - 2.0 * half_rt_pts) * pt_usd - fee_usd
        rows.append({
            "ses": int(ses), "year": int(ses) // 10000, "mes": str(int(ses))[:6],
            "gross_atr": gross_pts / atr,
            "cost_atr_1x": (half_rt_pts + fee_usd / pt_usd) / atr,
            "net_1x_atr": (net_1x_usd / pt_usd) / atr,
            "net_15_atr": (net_15_usd / pt_usd) / atr,
            "net_2x_atr": (net_2x_usd / pt_usd) / atr,
            "net_1x_usd": net_1x_usd,
            "exit_reason": reason,
        })
    return pd.DataFrame(rows)


def _sim_lucid_account(
    daily_usd: np.ndarray,
    edge_mult: float,
    fee_usd: float,
    budget_usd: float,
    eval_target: float,
    max_dd: float,
    payout_cap: float,
    n_paths: int = 800,
    horizon_days: int = 252,
    seed: int = 42,
) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    mu0 = float(daily_usd.mean())
    adj = (daily_usd - mu0) + mu0 * edge_mult
    n = len(adj)
    blk = 5
    nets = np.zeros(n_paths, dtype=float)
    first_payout_m = []

    for p in range(n_paths):
        need_b = (horizon_days + blk - 1) // blk
        starts = rng.integers(0, n - blk, size=need_b)
        path = np.concatenate([adj[s:s + blk] for s in starts])[:horizon_days]

        cash = budget_usd - fee_usd
        state = "eval"
        bal = 0.0
        hwm = 0.0
        best_day = 0.0
        win_days = 0
        payouts = 0
        first_m = None

        for t in range(horizon_days):
            if state == "dead":
                break
            pnl = float(path[t])
            bal += pnl
            hwm = max(hwm, bal)
            if state == "eval":
                best_day = max(best_day, pnl)
                if bal <= hwm - max_dd:
                    if cash >= fee_usd:
                        cash -= fee_usd
                        bal = hwm = best_day = 0.0
                    else:
                        state = "dead"
                    continue
                if bal >= eval_target and best_day <= 0.50 * max(bal, 1e-6):
                    state = "funded"
                    bal = hwm = 0.0
                    win_days = 0
            else:
                if bal <= hwm - max_dd:
                    if cash >= fee_usd:
                        cash -= fee_usd
                        state = "eval"
                        bal = hwm = best_day = 0.0
                        win_days = 0
                        payouts = 0
                    else:
                        state = "dead"
                    continue
                if pnl >= 150.0:
                    win_days += 1
                if win_days >= 5 and bal > 0.0:
                    take = min(0.50 * bal, payout_cap)
                    cash += take * 0.90
                    bal -= take
                    hwm = min(hwm, bal)
                    win_days = 0
                    payouts += 1
                    if first_m is None:
                        first_m = (t + 1) / 21.0
                    if payouts >= 5:
                        if cash >= fee_usd:
                            cash -= fee_usd
                            state = "eval"
                            bal = hwm = best_day = 0.0
                            payouts = 0
                        else:
                            state = "dead"
        nets[p] = cash - budget_usd
        if first_m is not None:
            first_payout_m.append(first_m)

    return {
        "neto_medio": round(float(nets.mean()), 0),
        "neto_mediana": round(float(np.median(nets)), 0),
        "p_perder": round(float((nets < 0).mean()), 2),
        "primer_cobro_m": round(float(np.mean(first_payout_m)), 1) if first_payout_m else None,
    }


def main() -> int:
    print("Loading GC, SI, 6J M1 parquets (< 2026-10-01)...", flush=True)
    D_gc = _load_preholdout_m1(SPEC["MGC"]["file"])
    D_si = _load_preholdout_m1(SPEC["SIL"]["file"])
    D_6j = _load_preholdout_m1(SPEC["6J"]["file"])

    atr_gc_full, atr_gc_desc, roll_gc, n_rgc = _build_atr_maps(D_gc, "GC")
    atr_si_full, atr_si_desc, roll_si, n_rsi = _build_atr_maps(D_si, "SI")
    atr_6j_full, atr_6j_desc, roll_6j, n_r6j = _build_atr_maps(D_6j, "6J")
    print(f"Rolls excluded: GC={n_rgc}, SI={n_rsi}, 6J={n_r6j}", flush=True)

    # All DESC months in each dataset (for ops_mes)
    def _months(D: pd.DataFrame) -> list[str]:
        s = sorted(int(x) for x in np.unique(D["ses"].to_numpy()) if a5_bloque(int(x)) == "DESC")
        return sorted({str(x)[:6] for x in s})

    m_gc, m_si, m_6j = _months(D_gc), _months(D_si), _months(D_6j)

    grid_results: list[dict[str, Any]] = []
    trades_cache: dict[str, pd.DataFrame] = {}

    for mode_name, agc, asi, a6j in (
        ("HIST_COMPLETO_DESC", atr_gc_full, atr_si_full, atr_6j_full),
        ("SOLO_DESC_CONTIGUO", atr_gc_desc, atr_si_desc, atr_6j_desc),
    ):
        for sym, D, amap, rset, mlist in (
            ("MGC", D_gc, agc, roll_gc, m_gc),
            ("SIL", D_si, asi, roll_si, m_si),
        ):
            for thr in (0.30, 0.20):
                for stp in STOP_GRID:
                    df = _sim_reapertura(D, sym, amap, rset, thr_atr=thr, stop_atr=stp)
                    st = _stats_trades(df, mlist, {
                        "pata": f"{sym}_thr{thr:.2f}", "mode": mode_name,
                        "stop": "sin_stop" if stp is None else f"{stp:.2f}ATR",
                    })
                    grid_results.append(st)
                    trades_cache[f"{mode_name}|{sym}|{thr:.2f}|{stp}"] = df

        for sym in ("6J", "M6J"):
            for stp in STOP_GRID:
                df = _sim_6j_tokio(D_6j, sym, a6j, roll_6j, stop_atr=stp, delay_min=1)
                st = _stats_trades(df, m_6j, {
                    "pata": f"{sym}_TOKIO", "mode": mode_name,
                    "stop": "sin_stop" if stp is None else f"{stp:.2f}ATR",
                })
                grid_results.append(st)
                trades_cache[f"{mode_name}|{sym}|TOKIO|{stp}"] = df

    # Latency stress (+1m vs +10m) on 6J HIST_COMPLETO_DESC sin_stop
    lat_6j = {}
    for dmin in (1, 5, 10):
        df = _sim_6j_tokio(D_6j, "6J", atr_6j_full, roll_6j, stop_atr=None, delay_min=dmin)
        lat_6j[f"delay_{dmin}m"] = _stats_trades(df, m_6j, {"delay_min": dmin})

    # Load TRZV V2 daily USD series (2020-2026 DESC) from scratch exports
    M_nq = Q.cargar("NQ", ("DESC",))
    u_nq = Q.ancho_sesion(M_nq)
    ok_dates = []
    atr_nq_map = {}
    for s, v in zip(M_nq.ses, u_nq):
        si = int(s)
        ds = str(si)
        if si < HOLDOUT_PRIMERA_SESION_INT and a5_bloque(si) == "DESC" and "20200101" <= ds <= "20260731" and np.isfinite(v) and v > 0:
            ok_dates.append(ds)
            atr_nq_map[ds] = float(v)

    mods: dict[str, Any] = {}
    for fn in ("trwn_daily_r.json", "zvs_daily_r.json"):
        mods.update(json.loads((DAILY_R_DIR / fn).read_text(encoding="utf-8"))["modules"])

    risk_frac = {"T_V2": 0.15, "R_V2": 0.50, "Z_V2": 0.30, "V_V2": 0.30}
    trzv_usd = np.zeros(len(ok_dates), dtype=float)
    for i, d in enumerate(ok_dates):
        atr = atr_nq_map[d]
        for nm, rf in risk_frac.items():
            rv = float(mods[nm]["daily_r_mnq"].get(d, 0.0))
            if rv != 0.0:
                trzv_usd[i] += rv * rf * atr * 2.0

    def _to_series(df: pd.DataFrame) -> np.ndarray:
        if df.empty:
            return np.zeros(len(ok_dates), dtype=float)
        g = df.groupby("ses")["net_1x_usd"].sum().to_dict()
        return np.array([float(g.get(int(d), 0.0)) for d in ok_dates], dtype=float)

    s_mgc_ns = _to_series(trades_cache["HIST_COMPLETO_DESC|MGC|0.30|None"])
    s_mgc_s60 = _to_series(trades_cache["HIST_COMPLETO_DESC|MGC|0.30|0.6"])
    s_sil_ns = _to_series(trades_cache["HIST_COMPLETO_DESC|SIL|0.30|None"])
    s_sil_s40 = _to_series(trades_cache["HIST_COMPLETO_DESC|SIL|0.30|0.4"])
    s_sil_s60 = _to_series(trades_cache["HIST_COMPLETO_DESC|SIL|0.30|0.6"])
    s_6j_ns = _to_series(trades_cache["HIST_COMPLETO_DESC|6J|TOKIO|None"])
    s_6j_s60 = _to_series(trades_cache["HIST_COMPLETO_DESC|6J|TOKIO|0.6"])
    s_m6j_ns = _to_series(trades_cache["HIST_COMPLETO_DESC|M6J|TOKIO|None"])

    corr_df = pd.DataFrame({
        "TRZV_V2": trzv_usd,
        "MGC_030": s_mgc_ns,
        "SIL_030": s_sil_ns,
        "6J_TOKIO": s_6j_ns,
        "M6J_TOKIO": s_m6j_ns,
    }).corr().round(3)

    portfolios = {
        "TRZV_V2_solo": trzv_usd,
        "3F_sin_stop_MGC_SIL_6J": s_mgc_ns + s_sil_ns + s_6j_ns,
        "3F_stop060_MGC_SIL_6J": s_mgc_s60 + s_sil_s60 + s_6j_s60,
        "2F_bajoDD_MGC_M6J_ns": s_mgc_ns + s_m6j_ns,
        "TRZV_V2 + MGC + M6J (ns)": trzv_usd + s_mgc_ns + s_m6j_ns,
        "TRZV_V2 + MGC + 6J (ns)": trzv_usd + s_mgc_ns + s_6j_ns,
        "TRZV_V2 + 3F (sin_stop)": trzv_usd + s_mgc_ns + s_sil_ns + s_6j_ns,
        "TRZV_V2 + 3F (stop060)": trzv_usd + s_mgc_s60 + s_sil_s60 + s_6j_s60,
        "TRZV_V2 + 3F (SIL_s40)": trzv_usd + s_mgc_s60 + s_sil_s40 + s_6j_ns,
    }

    sim_res = {}
    for pname, arr in portfolios.items():
        sd = float(arr.std(ddof=1))
        sh = float(arr.mean() / sd * math.sqrt(252.0)) if sd > 0 else 0.0
        eq = np.cumsum(arr)
        dd = float(np.min(eq - np.maximum.accumulate(np.maximum(eq, 0.0))))
        sim_res[pname] = {
            "cash": {
                "usd_dia": round(float(arr.mean()), 2),
                "desvio_dia": round(sd, 1),
                "usd_mes": round(float(arr.mean() * 21.0), 0),
                "peor_dia": round(float(arr.min()), 0),
                "max_dd": round(dd, 0),
                "sharpe": round(sh, 2),
            },
            "lucid_50k": {
                f"em_{em}": _sim_lucid_account(arr, em, fee_usd=97.60, budget_usd=500.0, eval_target=3000.0, max_dd=2000.0, payout_cap=2000.0)
                for em in (0.5, 1.0, 0.25, 0.0)
            },
            "lucid_150k": {
                f"em_{em}": _sim_lucid_account(arr, em, fee_usd=292.0, budget_usd=1500.0, eval_target=9000.0, max_dd=4500.0, payout_cap=3000.0)
                for em in (0.5, 1.0, 0.25, 0.0)
            },
        }

    payload = {
        "familia": "FLUJOS_ORTOGONALES_3PATAS_20261226",
        "rolls_excluidos": {"GC": n_rgc, "SI": n_rsi, "6J": n_r6j},
        "costos_reales_p3_lote2": {k: {ck: cv for ck, cv in v.items() if ck != "file"} for k, v in SPEC.items()},
        "grid_resultados": grid_results,
        "latencia_6j": lat_6j,
        "correlacion_diaria_usd_2020_2026": corr_df.to_dict(),
        "portafolios": sim_res,
        "n_sesiones_2020_2026": len(ok_dates),
    }
    (OUT_DIR / "RESULTADO.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    # Build Markdown Report
    md = [
        "# Flujos Ortogonales a `NQ`: `MGC 0.30 ATR`, `SIL 0.30 ATR` y `6J/M6J Fix Tokio`",
        "",
        "Fecha: 2026-12-26",
        "Estado: RESULTADO_EXPLORATORIO",
        "Alcance: estrictamente `DESC (< 2026-10-01)` en partición `HOLDOUT-A5`. `REP`/`HOLDOUT` sin leer.",
        "Costos reales en ticks (`P3` `263 M` ticks `bid/ask` + `RESULTADO_LOTE2.json`):",
        "- `MGC`: `sp_ent=3.88t` (`18-20 NY`), `sp_ext=2.70t` (`02:00 NY`), ½ spread RT `3.29t` (`USD 3.29`) + fee `USD 1.64` = **`USD 4.93/rt`**.",
        "- `SIL`: `sp_ent=2.95t`, `sp_ext=1.95t`, ½ spread RT `2.45t` (`USD 12.25`) + fee `USD 2.44` = **`USD 14.69/rt`**.",
        "- `6J`: `sp_ent=1.07t`, `sp_ext=1.06t`, ½ spread RT `1.065t` (`USD 6.66`) + fee `USD 4.30` = **`USD 10.96/rt`**.",
        "- `M6J` (1/10 de `6J`): ½ spread RT equiv. `USD 0.67` + fee `USD 1.24` = **`USD 1.91/rt`** (estresado `1.5x` y `2x`).",
        f"- Sesiones de roll CME excluidas: `GC={n_rgc}`, `SI={n_rsi}`, `6J={n_r6j}`.",
        "",
        "## 1. Comparativa `HIST_COMPLETO_DESC` (sin perder días por huecos) vs `SOLO_DESC_CONTIGUO` (paridad `P1`)",
        "Siguiendo `historia_oculta_20261226` (`5b5b1848b`): `HIST_COMPLETO_DESC` calcula el `ATR20` causal sobre historia continua `< 2026-10-01` (sin mirar P&L fuera de `DESC`) y evalúa **únicamente días `DESC`**.",
        "",
        "### A. `sin_stop` — impacto real de `HIST_COMPLETO_DESC` y costos `P3`",
        "| Pata | Modo `ATR20` | `N` (`ops/m`) | Costo `1x` | Bruto (`t`) | **Neto `1x` (`t`)** | `1.5x` (`t`) | `2x` (`t`) | `2019+` (`N`, `t`) | Pares / Impares | `USD/op` (`Desv` / `DD`) |",
        "| :--- | :--- | ---: | ---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in grid_results:
        if r["stop"] == "sin_stop" and r["pata"] in ("MGC_thr0.30", "MGC_thr0.20", "SIL_thr0.30", "SIL_thr0.20", "6J_TOKIO", "M6J_TOKIO"):
            md.append(
                f"| `{r['pata']}` | `{r['mode']}` | {r['n']} ({r['ops_mes']:.1f}) | {r['cost_atr_1x']:.4f} | "
                f"{r['gross_atr']:+.4f} ({r['gross_t']:+.1f}) | **{r['net_1x_atr']:+.4f} ({r['net_1x_t']:+.1f})** | "
                f"{r['net_15_atr']:+.4f} ({r['net_15_t']:+.1f}) | {r['net_2x_atr']:+.4f} ({r['net_2x_t']:+.1f}) | "
                f"{r['y2019_net_atr']:+.4f} ({r['y2019_n']}, {r['y2019_t']:+.1f}) | "
                f"{r['pares_net_atr']:+.3f} / {r['impares_net_atr']:+.3f} | "
                f"{r['usd_1x_mean']:+.1f} ({r['usd_1x_std']:.0f} / {r['usd_dd']:.0f}) |"
            )

    md += [
        "",
        "### B. Grilla de stops protectores (`HIST_COMPLETO_DESC`, `MGC 0.30`, `SIL 0.30`, `6J TOKIO`, `M6J TOKIO`)",
        "| Pata | Stop | `N` | `%Stop` | **Neto `1x` (`t`)** | `2x` (`t`) | `WR%` | `USD/op` | `Desv/op` | Peor op | `Sum USD` | `MaxDD USD` |",
        "| :--- | :--- | ---: | ---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in grid_results:
        if r["mode"] == "HIST_COMPLETO_DESC" and r["pata"] in ("MGC_thr0.30", "SIL_thr0.30", "6J_TOKIO", "M6J_TOKIO"):
            md.append(
                f"| `{r['pata']}` | `{r['stop']}` | {r['n']} | {r['stops_hit_pct']:.1f}% | "
                f"**{r['net_1x_atr']:+.4f} ({r['net_1x_t']:+.1f})** | {r['net_2x_atr']:+.4f} ({r['net_2x_t']:+.1f}) | "
                f"{r['wr_pct']:.1f}% | {r['usd_1x_mean']:+.1f} | {r['usd_1x_std']:.0f} | {r['worst_usd']:.0f} | "
                f"{r['usd_1x_sum']:+.0f} | {r['usd_dd']:.0f} |"
            )

    md += [
        "",
        "### C. Latencia `6J Fix Tokio` (`HIST_COMPLETO_DESC`, `sin_stop`)",
        "| Delay | `N` | Bruto (`t`) | Neto `1x` (`t`) | `USD/op` |",
        "| :--- | ---: | :---: | :---: | ---: |",
    ]
    for k, r in lat_6j.items():
        md.append(f"| `{k}` | {r['n']} | {r['gross_atr']:+.4f} ({r['gross_t']:+.1f}) | {r['net_1x_atr']:+.4f} ({r['net_1x_t']:+.1f}) | {r['usd_1x_mean']:+.1f} |")

    md += [
        "",
        f"## 2. Correlación diaria USD (`2020–2026 DESC`, `{len(ok_dates)}` sesiones)",
        "| | `TRZV_V2` | `MGC_030` | `SIL_030` | `6J_TOKIO` | `M6J_TOKIO` |",
        "| :--- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for rn in corr_df.index:
        vals = " | ".join(f"{corr_df.loc[rn, cn]:+.3f}" for cn in corr_df.columns)
        md.append(f"| **`{rn}`** | {vals} |")

    md += [
        "",
        "## 3. Simulación combinada: Cuenta Cash, Lucid Flex `50K` y Lucid Flex `150K` (`12m`, `800` bootstrap bloques `5d`)",
        "| Cartera | `USD/mes` | `Desv/d` | `Peor d` | `MaxDD` | `Sh` | `50K` **MITAD** (`P_p`) | `50K` `ENTERA` | `150K` **MITAD** (`P_p`) | `150K` `ENTERA` |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: |",
    ]
    for pname, sr in sim_res.items():
        c = sr["cash"]
        l50m = sr["lucid_50k"]["em_0.5"]
        l50e = sr["lucid_50k"]["em_1.0"]
        l150m = sr["lucid_150k"]["em_0.5"]
        l150e = sr["lucid_150k"]["em_1.0"]
        md.append(
            f"| `{pname}` | {c['usd_mes']:+.0f} | {c['desvio_dia']:.0f} | {c['peor_dia']:.0f} | {c['max_dd']:.0f} | {c['sharpe']:.2f} | "
            f"**{l50m['neto_medio']:+.0f}** ({l50m['p_perder']:.2f}) | {l50e['neto_medio']:+.0f} | "
            f"**{l150m['neto_medio']:+.0f}** ({l150m['p_perder']:.2f}) | {l150e['neto_medio']:+.0f} |"
        )

    md += [
        "",
        "## 4. Gobernanza (K55 / K56 / v7)",
        "- Diagnóstico de grilla: evaluación dirigida de 3 flujos pre-existentes (`MGC`, `SIL`, `6J/M6J`), 2 modos de `ATR20` y 5 stops protectores.",
    ]
    for pkey in ("HIST_COMPLETO_DESC|MGC|0.30|None", "HIST_COMPLETO_DESC|SIL|0.30|None", "HIST_COMPLETO_DESC|6J|TOKIO|None"):
        parts = pkey.split("|")
        lbl = f"{parts[1]}_{parts[2]}_sin_stop"
        row = next((r for r in grid_results if r["mode"] == parts[0] and r["stop"] == "sin_stop" and r["pata"].startswith(parts[1])), None)
        if row and row.get("n", 0) > 0:
            md.append(f"- **`{lbl}`:** {row['frecuencia']}")
            md.append(f"- **`{lbl}`:** {row['episodios']}")

    (OUT_DIR / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("DONE ->", (OUT_DIR / "RESULTADO.md").relative_to(ROOT))
    print("\n--- KEY ROWS (HIST_COMPLETO_DESC, sin_stop) ---")
    for r in grid_results:
        if r["mode"] == "HIST_COMPLETO_DESC" and r["stop"] == "sin_stop":
            print(f"  {r['pata']:12s} n={r['n']:3d} net1x={r['net_1x_atr']:+.4f} (t={r['net_1x_t']:+.2f}) usd={r['usd_1x_mean']:+.1f} std={r['usd_1x_std']:.0f} dd={r['usd_dd']:.0f}")
    print("\n--- PORTFOLIOS (USD/mes | Sh | 50K MITAD | 150K MITAD) ---")
    for pname, sr in sim_res.items():
        print(f"  {pname:28s} {sr['cash']['usd_mes']:+6.0f}/m Sh={sr['cash']['sharpe']:.2f} DD={sr['cash']['max_dd']:.0f} | 50K_M={sr['lucid_50k']['em_0.5']['neto_medio']:+5.0f} (p={sr['lucid_50k']['em_0.5']['p_perder']:.2f}) | 150K_M={sr['lucid_150k']['em_0.5']['neto_medio']:+6.0f} (p={sr['lucid_150k']['em_0.5']['p_perder']:.2f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
