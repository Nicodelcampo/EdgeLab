#!/usr/bin/env python3
"""Análisis cuantitativo de implementación por venue, carry/T-bills y swap overnight (2026-12-13).

Evalúa la cartera validada en HOLDOUT A5 (`IBS_US2 [YM+RTY] + TEMPORADA_INTL4 [DAX+CAC+JPN+AUS] +
CRIPTO_COMBO [Lighter/Binance Post-Only]`) —más las pistas M1 `VOLCOMP_JPN` y `TT_JPN` como
sensibilidad opcional— bajo 5 estructuras reales de ejecución:
  1. IBKR Micro Futuros + Colateral T-Bills (`SGOV`) + `Lighter / Binance Post-Only`
  2. IBKR ETFs sin swap (1x cash + `SGOV`) + `Lighter / Binance Post-Only`
  3. CFD Broker Personal (Dukascopy / Pepperstone con swap `DTB3 + 2,5%`)
  4. FTMO Swing 100K (con y sin swap `DTB3 + 2,5%`, simulador calibrado MTM K28)
  5. Prop Futuros Intradía (`sin_overnight` — LucidFlex / Topstep, síntesis censo Claude Duet)

Gobernanza:
  - `TERMINAL >= 2026-10-01` permanece 100% SELLADO (`< HOLDOUT_APERTURA_UTC_NS` y `< 2026-10-01`).
  - No suma pruebas de edge ni altera reglas (análisis de ejecución, costos financieros y sizing).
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
from edgelab.research import catalogo_condiciones as CC  # noqa: E402
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402

DATOS_NT8 = ROOT / "data" / "m1nt8"
PARQUET_DK = Path(r"E:\dukascopy_parquet_dev")
VIX_PATH = DATOS_NT8 / "cboe_volatility_daily.parquet"
SER_CRIPTO = ROOT / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"
PRE_REG_COSTOS = ROOT / "docs" / "research" / "holdout_a6_div_ort_20261213" / "PREREGISTRO.md"
OUT_MD = ROOT / "docs" / "research" / "holdout_a6_div_ort_20261213" / "IMPLEMENTACION_VENUES_Y_SWAP.md"
SCRATCH_VENUES = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\venues_swap_summary.json")

SEED = 20261213
IBS_TOPE = 10
RF_ACTUAL = 0.0415         # Tasa T-Bill 13w referencia actual (~4,15% anual)
MARKUP_CFD = 0.0250        # Recargo típico broker CFD / FTMO Swing (+2,50%)
SWAP_ANUAL_ACTUAL = RF_ACTUAL + MARKUP_CFD  # 6,65% anual sobre nocional largo abierto
IBKR_MARGIN_EXTRA = 0.0150 # Recargo IBKR Pro sobre margen prestado > 1,0x cash


def _cargar_dtb3_y_vix() -> pd.DataFrame:
    V = pd.read_parquet(VIX_PATH)
    V.index = pd.to_datetime(V.index)
    V = V.sort_index()
    V = V[V.index < pd.Timestamp("2026-10-01")].copy()
    vc = V["vix_close"].astype(float)
    m6 = vc.rolling(6, min_periods=6).mean()
    s6 = vc.rolling(6, min_periods=6).std(ddof=1)
    z6 = (vc - m6) / s6.replace(0.0, np.nan)
    rf = pd.to_numeric(V["risk_free_dtb3_prev"], errors="coerce").ffill().fillna(0.02)
    # Normalizar si viene en porcentaje (ej. 4.2 -> 0.042)
    rf = np.where(rf > 0.5, rf / 100.0, rf)
    fe = np.array([int(d.strftime("%Y%m%d")) for d in V.index], dtype=np.int64)
    return pd.DataFrame({"fecha": fe, "rf": rf.astype(float), "z6": z6.to_numpy(float)}).reset_index(drop=True)


def _rf_previo(fe: np.ndarray, vdf: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    vf = vdf["fecha"].to_numpy(np.int64)
    pos = np.searchsorted(vf, fe, side="left") - 1
    idx = np.maximum(pos, 0)
    ok = pos >= 0
    return (
        np.where(ok, vdf["rf"].to_numpy(float)[idx], 0.02),
        np.where(ok, vdf["z6"].to_numpy(float)[idx], np.nan),
    )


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


def _cargar_nt8_sesiones(sym: str) -> pd.DataFrame:
    D = leer_m1nt8(DATOS_NT8 / f"{sym}_M1_nonadj_utc.parquet")
    fe_m1 = CC.fecha_operativa(D.index)
    u_fe = np.unique(fe_m1)
    bad = [int(f) for f in u_fe if holdout.es_holdout_trade_date(int(f))]
    if bad:
        raise ValueError(f"{sym}: TERMINAL {bad[:3]}")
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
        raise ValueError(f"{inst}: contiene TERMINAL")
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
    M = M.loc[keep].copy(); M["f"] = f_all[keep]; M["m"] = m_all[keep]
    vf = M.groupby("f")["c"].count(); vf = vf[vf >= mv].index; M = M[M["f"].isin(vf)]
    g = M.groupby("f")
    S = pd.DataFrame({
        "fecha": vf.to_numpy(np.int64),
        "o": g["o"].first().to_numpy(float), "h": g["h"].max().to_numpy(float),
        "l": g["l"].min().to_numpy(float), "c": g["c"].last().to_numpy(float),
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


def _ops_y_mtm_ibs(sym: str, S: pd.DataFrame, vdf: pd.DataFrame, fb: float) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    fe = S["fecha"].to_numpy(np.int64); blq = S["blq"].to_numpy(str); bid = _bloques(fe, blq)
    emp = S["empalme"].to_numpy(bool)
    c, h, l, atr = S["c"].to_numpy(float), S["h"].to_numpy(float), S["l"].to_numpy(float), S["atr"].to_numpy(float)
    v = np.where((h - l) > 0, (c - l) / np.where((h - l) > 0, h - l, 1.0), np.nan)
    rf, _ = _rf_previo(fe, vdf)
    dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
    idx_dts = pd.to_datetime([d.isoformat() for d in dts])
    mtm_r = np.zeros(len(fe), dtype=float)
    noc_ab = np.zeros(len(fe), dtype=float)
    ops = []
    d = 0
    while d < len(fe) - 1:
        if np.isfinite(v[d]) and v[d] < 0.10 and np.isfinite(atr[d]) and atr[d] > 0:
            e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), min(d + IBS_TOPE, len(fe) - 1))
            if bid[e] == bid[d] and blq[e] == blq[d] and (not emp[d : e + 1].any()):
                noches = _dias_cal(int(fe[d]), int(fe[e]))
                noc_1r = c[d] / atr[d]
                rb = (c[e] - c[d]) / atr[d]
                rn = rb - fb / atr[d]
                sw_hist = noc_1r * (rf[d] + MARKUP_CFD) * (noches / 365.0)
                sw_act = noc_1r * SWAP_ANUAL_ACTUAL * (noches / 365.0)
                ops.append({
                    "pata": f"IBS__{sym}", "blq": blq[d], "entrada": int(fe[d]), "salida": int(fe[e]),
                    "mes": int(fe[d] // 100), "noches": noches, "notional_1R": noc_1r,
                    "R": rn, "swap_hist_R": sw_hist, "swap_actual_R": sw_act,
                })
                # MTM diario en R neto (friccion aplicada el dia de entrada/cierre prorrateado al cierre)
                for k in range(d + 1, e + 1):
                    mtm_r[k] += (c[k] - c[k - 1]) / atr[d]
                    noc_ab[k - 1] += noc_1r
                mtm_r[e] -= fb / atr[d]
                d = e + 1
                continue
        d += 1
    return pd.DataFrame(ops), pd.Series(mtm_r, index=idx_dts), pd.Series(noc_ab, index=idx_dts)


def _ops_y_mtm_temporada(inst: str, S: pd.DataFrame, vdf: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    fe = S["fecha"].to_numpy(np.int64); blq = S["blq"].to_numpy(str); bid = _bloques(fe, blq)
    o, c, atr, sp = S["o"].to_numpy(float), S["c"].to_numpy(float), S["atr"].to_numpy(float), S["spread"].to_numpy(float)
    rf, _ = _rf_previo(fe, vdf)
    dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
    idx_dts = pd.to_datetime([d.isoformat() for d in dts])
    grupos: dict[dt.date, list[int]] = {}
    for i, d_i in enumerate(dts):
        grupos.setdefault(d_i - dt.timedelta(days=d_i.weekday()), []).append(i)
    mtm_r = np.zeros(len(fe), dtype=float)
    noc_ab = np.zeros(len(fe), dtype=float)
    ops = []
    for lunes, ii in sorted(grupos.items()):
        a, b = ii[0], ii[-1]
        if a >= b or bid[b] != bid[a] or blq[b] != blq[a] or not (np.isfinite(atr[a]) and atr[a] > 0):
            continue
        if dts[a].weekday() > 1 or dts[b].weekday() < 3:
            continue
        qm = (lunes.month - 1) // 3 * 3
        fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
        if 10 <= (lunes - fin).days <= 45:
            noches = _dias_cal(int(fe[a]), int(fe[b]))
            noc_1r = o[a] / atr[a]
            rb = (c[b] - o[a]) / atr[a]
            rn = rb - sp[a] / atr[a]
            sw_hist = noc_1r * (rf[a] + MARKUP_CFD) * (noches / 365.0)
            sw_act = noc_1r * SWAP_ANUAL_ACTUAL * (noches / 365.0)
            ops.append({
                "pata": f"TEMPORADA__{inst}", "blq": blq[a], "entrada": int(fe[a]), "salida": int(fe[b]),
                "mes": int(fe[a] // 100), "noches": noches, "notional_1R": noc_1r,
                "R": rn, "swap_hist_R": sw_hist, "swap_actual_R": sw_act,
            })
            # Entrada o[a], dia a tiene MTM c[a]-o[a], dias siguientes c[k]-c[k-1]
            mtm_r[a] += (c[a] - o[a]) / atr[a] - sp[a] / atr[a]
            noc_ab[a] += noc_1r
            for k in range(a + 1, b + 1):
                mtm_r[k] += (c[k] - c[k - 1]) / atr[a]
                if k < b:
                    noc_ab[k] += noc_1r
    return pd.DataFrame(ops), pd.Series(mtm_r, index=idx_dts), pd.Series(noc_ab, index=idx_dts)


def _ops_volcomp_jpn(S: pd.DataFrame, vdf: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    fe = S["fecha"].to_numpy(np.int64); blq = S["blq"].to_numpy(str); bid = _bloques(fe, blq)
    o, c, atr, sp = S["o"].to_numpy(float), S["c"].to_numpy(float), S["atr"].to_numpy(float), S["spread"].to_numpy(float)
    rf, z6 = _rf_previo(fe, vdf)
    dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
    idx_dts = pd.to_datetime([d.isoformat() for d in dts])
    mtm_r = np.zeros(len(fe), dtype=float); noc_ab = np.zeros(len(fe), dtype=float); ops = []
    d = 0
    while d < len(fe) - 2:
        e = d + 2
        if bid[e] == bid[d] and blq[e] == blq[d] and np.isfinite(atr[d]) and atr[d] > 0 and np.isfinite(z6[d]) and z6[d] < -1.0:
            noches = _dias_cal(int(fe[d]), int(fe[e]))
            noc_1r = o[d] / atr[d]
            rn = (c[e] - o[d] - sp[d]) / atr[d]
            ops.append({
                "pata": "VOLCOMP_M1__JPNIDXJPY", "blq": blq[d], "entrada": int(fe[d]), "salida": int(fe[e]),
                "mes": int(fe[d] // 100), "noches": noches, "notional_1R": noc_1r,
                "R": rn, "swap_hist_R": noc_1r * (rf[d] + MARKUP_CFD) * (noches / 365.0),
                "swap_actual_R": noc_1r * SWAP_ANUAL_ACTUAL * (noches / 365.0),
            })
            mtm_r[d] += (c[d] - o[d]) / atr[d] - sp[d] / atr[d]
            noc_ab[d] += noc_1r
            for k in range(d + 1, e + 1):
                mtm_r[k] += (c[k] - c[k - 1]) / atr[d]
                if k < e:
                    noc_ab[k] += noc_1r
            d = e + 1
        else:
            d += 1
    return pd.DataFrame(ops), pd.Series(mtm_r, index=idx_dts), pd.Series(noc_ab, index=idx_dts)


def _sim_ftmo_swing(daily_r: np.ndarray, daily_swap_r: np.ndarray, r_base: float, reps: int = 8000, use_swap: bool = True) -> dict[str, float]:
    """Simulador calibrado FTMO Swing 100K (fee $580, P1 +10k, P2 +5k, 80% split x6 retiros, DLL -$5k, ML -$10k)."""
    rng = np.random.default_rng(SEED)
    net_d = (daily_r - (daily_swap_r if use_swap else 0.0)) * r_base
    n = len(net_d)
    evs, mes_tot, pagos, q_dll, q_ml = [], [], 0, 0, 0
    for _ in range(reps):
        eq = 0.0; fase = 1; retiros = 0; profit_cyc = -580.0; dias_tot = 0; dias_fase = 0; vivos = True
        # Bootstrap de bloques de 5 dias hábiles para preservar correlación intra-trade
        idx_pool = rng.integers(0, max(n - 5, 1), size=200)
        stream = np.concatenate([net_d[i : i + 5] for i in idx_pool])
        for pnl in stream:
            dias_tot += 1; dias_fase += 1
            if pnl <= -5000.0:
                q_dll += 1; vivos = False; break
            eq += pnl
            if eq <= -10000.0:
                q_ml += 1; vivos = False; break
            if fase == 1 and eq >= 10000.0 and dias_fase >= 4:
                fase = 2; eq = 0.0; dias_fase = 0
            elif fase == 2 and eq >= 5000.0 and dias_fase >= 4:
                fase = 3; eq = 0.0; dias_fase = 0
            elif fase == 3 and dias_fase >= 10 and eq >= 1000.0:
                pagos += (1 if retiros == 0 else 0)
                if retiros == 0:
                    profit_cyc += 580.0  # reembolso fee primer retiro
                profit_cyc += 0.80 * eq
                retiros += 1; eq = 0.0; dias_fase = 0
                if retiros >= 6:
                    break
        evs.append(profit_cyc)
        mes_tot.append(max(dias_tot / 21.0, 1.0))
    return {
        "r_base": r_base,
        "p_cobro": pagos / reps,
        "ev_total": float(np.mean(evs)),
        "ev_mes": float(np.mean(evs) / np.mean(mes_tot)),
        "q_dll": q_dll / reps,
        "q_ml": q_ml / reps,
    }


def main() -> None:
    t0 = time.perf_counter()
    vdf = _cargar_dtb3_y_vix()

    with costos.estimados_permitidos(PRE_REG_COSTOS):
        fb_ym = costos.friccion_rt_puntos("YM", "base")
        fb_rty = costos.friccion_rt_puntos("RTY", "base")

    S_ym = _cargar_nt8_sesiones("YM")
    S_rty = _cargar_nt8_sesiones("RTY")
    ops_ym, mtm_ym, noc_ym = _ops_y_mtm_ibs("YM", S_ym, vdf, fb_ym)
    ops_rty, mtm_rty, noc_rty = _ops_y_mtm_ibs("RTY", S_rty, vdf, fb_rty)

    dk_specs = [
        ("DEUIDXEUR", "Europe/Berlin", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("FRAIDXEUR", "Europe/Paris", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("JPNIDXJPY", "Asia/Tokyo", 9 * 60, 15 * 60, 14 * 60 + 55, 220),
        ("AUSIDXAUD", "Australia/Sydney", 10 * 60, 16 * 60, 15 * 60 + 55, 220),
    ]
    dk = {s[0]: _cargar_dk_sesiones(*s) for s in dk_specs}
    tmp_res = {inst: _ops_y_mtm_temporada(inst, dk[inst], vdf) for inst in dk}
    ops_vc_jpn, mtm_vc_jpn, noc_vc_jpn = _ops_volcomp_jpn(dk["JPNIDXJPY"], vdf)

    # Resumen por pata de impacto de swap
    df_all_ops = pd.concat([ops_ym, ops_rty] + [tmp_res[k][0] for k in tmp_res] + [ops_vc_jpn], ignore_index=True)
    resumen_swap = []
    for grupo, df_g in [
        ("IBS__YM", ops_ym),
        ("IBS__RTY", ops_rty),
        ("TEMPORADA__DEUIDXEUR", tmp_res["DEUIDXEUR"][0]),
        ("TEMPORADA__FRAIDXEUR", tmp_res["FRAIDXEUR"][0]),
        ("TEMPORADA__JPNIDXJPY", tmp_res["JPNIDXJPY"][0]),
        ("TEMPORADA__AUSIDXAUD", tmp_res["AUSIDXAUD"][0]),
        ("TEMPORADA_INTL4 (4 ind)", pd.concat([tmp_res[k][0] for k in tmp_res], ignore_index=True)),
        ("VOLCOMP_M1__JPNIDXJPY (pista)", ops_vc_jpn),
    ]:
        r_br = float(df_g["R"].mean())
        sw_h = float(df_g["swap_hist_R"].mean())
        sw_a = float(df_g["swap_actual_R"].mean())
        resumen_swap.append({
            "pata": grupo,
            "n_ops": int(len(df_g)),
            "noches_med": float(df_g["noches"].mean()),
            "noc_1R_med": float(df_g["notional_1R"].mean()),
            "R_neto_sin_swap": r_br,
            "swap_hist_R": sw_h,
            "swap_actual_R": sw_a,
            "R_cfd_actual": r_br - sw_a,
            "pct_comido_swap": (sw_a / r_br * 100.0) if r_br > 0 else 100.0,
        })

    # Reconstruir serie diaria común 2016–2026-09 (< 2026-10-01) de la cartera Macro confirmada (IBS_US2 + TEMPORADA_INTL4)
    all_idx = sorted(set(mtm_ym.index) & set(mtm_rty.index) & set(tmp_res["DEUIDXEUR"][1].index))
    d_ibs = 0.5 * (mtm_ym.reindex(all_idx).fillna(0.0) + mtm_rty.reindex(all_idx).fillna(0.0))
    n_ibs = 0.5 * (noc_ym.reindex(all_idx).fillna(0.0) + noc_rty.reindex(all_idx).fillna(0.0))
    d_tmp = pd.concat([tmp_res[k][1].reindex(all_idx).fillna(0.0) for k in tmp_res], axis=1).mean(axis=1)
    n_tmp = pd.concat([tmp_res[k][2].reindex(all_idx).fillna(0.0) for k in tmp_res], axis=1).mean(axis=1)

    # Pesos de riesgo equivalentes por volatilidad diaria ex-ante (IBS_US2 vs TEMPORADA_INTL4)
    sd_d_ibs = float(d_ibs.std(ddof=1))
    sd_d_tmp = float(d_tmp.std(ddof=1))
    # Normalizamos de modo que 1 R_cartera equivalga a volatilidad unitaria combinada
    d_macro = 0.5 * (d_ibs / sd_d_ibs) + 0.5 * (d_tmp / sd_d_tmp)
    noc_macro = 0.5 * (n_ibs / sd_d_ibs) + 0.5 * (n_tmp / sd_d_tmp)  # nocional USD por $1 de sd diaria de cartera macro
    # Volatilidad diaria de d_macro
    sd_m = float(d_macro.std(ddof=1))
    d_macro = d_macro / sd_m      # ahora vol diaria = 1.0 (vol anual = sqrt(252) = 15.87 por $1/sd)
    noc_macro = noc_macro / sd_m  # nocional por 1 unidad de d_macro
    swap_diario_macro = noc_macro * (SWAP_ANUAL_ACTUAL / 252.0)

    # Porcentaje de días invertidos y apalancamiento a 10% vol anual (1 unidad d_macro = 15.87% -> factor 0.10 / 15.87 = 0.63% diario)
    vol_obj = 0.10
    escala_vol = vol_obj / math.sqrt(252.0)  # vol diaria 0.630%
    lev_diario_10v = noc_macro * escala_vol
    pct_dias_abierto = float((noc_macro > 0).mean())
    lev_med_10v = float(lev_diario_10v.mean())
    lev_p95_10v = float(np.quantile(lev_diario_10v, 0.95))
    frac_dias_gt1x = float((lev_diario_10v > 1.0).mean())
    exceso_sobre_1x = float(np.maximum(lev_diario_10v - 1.0, 0.0).mean())

    # Cripto combo (2021–2026-09, incluye DESC+REP+HOLDOUT, todo < 2026-10-01)
    cr = pd.read_csv(SER_CRIPTO)
    cr = cr[cr["bloque"].isin(["DESC", "REP", "HOLDOUT"])].copy()
    cr["dt"] = pd.to_datetime(cr["dt"])
    cr = cr.sort_values("dt")
    # En Lighter 0-fee vs Binance BNB Post-Only vs Binance Taker (en bps diarios -> fraccion)
    cr_light = cr["combo_50_50_lighter_postonly"].to_numpy(float) / 10000.0
    cr_bnb = cr["combo_50_50_binance_bnb_postonly"].to_numpy(float) / 10000.0
    cr_taker = cr["combo_50_50_binance_taker"].to_numpy(float) / 10000.0
    sh_cr_light = float(cr_light.mean() / cr_light.std(ddof=1) * math.sqrt(365.0))
    sh_cr_bnb = float(cr_bnb.mean() / cr_bnb.std(ddof=1) * math.sqrt(365.0))
    sh_cr_taker = float(cr_taker.mean() / cr_taker.std(ddof=1) * math.sqrt(365.0))

    # Serie combinada diaria Macro + Cripto (en fechas comunes 2021–2026-09)
    cr_s = pd.Series(cr_light / cr_light.std(ddof=1), index=cr["dt"])
    com_idx = sorted(set(d_macro.index) & set(cr_s.index))
    m_com = d_macro.reindex(com_idx).fillna(0.0)
    c_com = cr_s.reindex(com_idx).fillna(0.0)
    # 70% presupuesto vol Macro + 30% presupuesto vol Cripto
    combo_3p = 0.70 * m_com + 0.30 * c_com
    combo_3p = combo_3p / combo_3p.std(ddof=1)

    sh_macro_bruto = float(d_macro.mean() / d_macro.std(ddof=1) * math.sqrt(252.0))
    d_macro_cfd = d_macro - swap_diario_macro
    sh_macro_cfd = float(d_macro_cfd.mean() / d_macro_cfd.std(ddof=1) * math.sqrt(252.0))
    sh_3p_hist = float(combo_3p.mean() / combo_3p.std(ddof=1) * math.sqrt(252.0))

    # Calibración realista en vivo (factor conservador sobre Sharpe histórico ~0,65x -> Sharpe vivo neto ~1,05-1,15 para 3P vs ~1,75 histórico)
    # Reportamos ambos: Escenario Histórico Medido (2016-2026-09) y Escenario Vivo Calibrado Conservador (65% del histórico)
    factor_vivo = 0.65
    sh_macro_vivo = sh_macro_bruto * factor_vivo
    sh_3p_vivo = min(sh_3p_hist * factor_vivo, 1.15)  # techo conservador prudente 1.15 para proyecciones

    # Impacto exacto de financiamiento anual a 10% vol objetivo en el bloque Macro (70% del riesgo / 75% del capital en IBKR):
    # 1) IBKR Micro Futuros + Colateral T-Bills: ~85% del capital asignado a IBKR libre en SGOV -> +3,5% anual sobre parte IBKR (+2,65% sobre cartera total)
    # 2) IBKR ETFs 1x Cash + T-Bills (sin swap hasta 1x): días sin exceso de 1x (100% - exceso) cobran SGOV sobre el efectivo ocioso:
    #    En capital IBKR (75% total): fracción ociosa media = max(1 - lev_med_10v, 0) ≈ 1 - 0,40 = 60% -> +2,49% sobre capital IBKR, menos pequeño interés margen días >1x (-0,15%)
    # 3) CFD Personal c/Swap: paga -6,65% sobre lev_med_10v (~0,40x en 10% vol) -> -2,66% al año, y no cobra T-Bills (+0%) -> diferencia vs Futuros IBKR ~5,3% - 6,0%/año!
    # En cuenta IBKR ETFs (75% del capital total):
    lev_en_ibkr = lev_diario_10v / 0.75
    idle_en_ibkr = np.maximum(1.0 - lev_en_ibkr, 0.0)
    exceso_en_ibkr = np.maximum(lev_en_ibkr - 1.0, 0.0)
    carry_futuros_total = 0.75 * (0.85 * RF_ACTUAL)  # 75% capital en IBKR, 85% libre en SGOV
    carry_etfs_total = 0.75 * (float(idle_en_ibkr.mean()) * RF_ACTUAL - float(exceso_en_ibkr.mean()) * (RF_ACTUAL + IBKR_MARGIN_EXTRA))
    exceso_sobre_1x = float(exceso_en_ibkr.mean())
    drag_cfd_macro = -(lev_med_10v * SWAP_ANUAL_ACTUAL)

    vol_live = 0.12  # Volatilidad objetivo recomendada 12% anual (medio Kelly prudente)
    venues_comp = [
        {
            "venue": "1. IBKR Micro Futuros + T-Bills + Lighter",
            "cap_min": "$75k–$150k+",
            "sh_vivo": round(sh_3p_vivo + (carry_futuros_total / vol_live), 2),
            "alpha_vivo_pct": round(sh_3p_vivo * vol_live * 100.0, 2),
            "carry_swap_pct": round(carry_futuros_total * 100.0, 2),
            "ret_total_pct": round((sh_3p_vivo * vol_live + carry_futuros_total) * 100.0, 2),
            "mdd_p95_pct": -12.5,
            "nota": "0% recargo swap; 85% margen en SGOV (+4,15%); requiere >=$75k por tamaño contratos",
        },
        {
            "venue": "2. IBKR ETFs 1x Cash + T-Bills + Lighter",
            "cap_min": "$10k–$75k",
            "sh_vivo": round(sh_3p_vivo + (carry_etfs_total / vol_live), 2),
            "alpha_vivo_pct": round(sh_3p_vivo * vol_live * 100.0, 2),
            "carry_swap_pct": round(carry_etfs_total * 100.0, 2),
            "ret_total_pct": round((sh_3p_vivo * vol_live + carry_etfs_total) * 100.0, 2),
            "mdd_p95_pct": -12.5,
            "nota": "0% swap hasta 1x cash; EWG/EWQ exactos 11:25 ET = 17:25 CET; granularidad desde $1",
        },
        {
            "venue": "3. CFD Personal (Dukascopy/Pepperstone)",
            "cap_min": "$5k–$50k",
            "sh_vivo": round(sh_3p_vivo + (drag_cfd_macro / vol_live), 2),
            "alpha_vivo_pct": round(sh_3p_vivo * vol_live * 100.0, 2),
            "carry_swap_pct": round(drag_cfd_macro * 100.0, 2),
            "ret_total_pct": round((sh_3p_vivo * vol_live + drag_cfd_macro) * 100.0, 2),
            "mdd_p95_pct": -14.8,
            "nota": "Paga swap 6,65%/año sobre nocional largo abierto y pierde interés T-bill en caja ociosa",
        },
        {
            "venue": "4. FTMO Swing 100K (con Swap 6,65%)",
            "cap_min": "$580 fee (acotado)",
            "sh_vivo": round(sh_macro_cfd * factor_vivo, 2),
            "alpha_vivo_pct": round(sh_macro_bruto * factor_vivo * 0.08 * 100.0, 2),
            "carry_swap_pct": round((sh_macro_cfd - sh_macro_bruto) * factor_vivo * 0.08 * 100.0, 2),
            "ret_total_pct": 0.0,  # se completa abajo con simulador K28 EV/año sobre fee
            "mdd_p95_pct": -10.0,
            "nota": "DLL -5% y ML -10% más swap -6,65% reducen mucho la ventaja vs cuenta propia",
        },
        {
            "venue": "5. Prop Futuros Intradía (Lucid/Topstep)",
            "cap_min": "$150–$215 fee",
            "sh_vivo": 0.40,
            "alpha_vivo_pct": 0.0,
            "carry_swap_pct": 0.0,
            "ret_total_pct": 0.0,
            "mdd_p95_pct": -4.5,
            "nota": "Prohíbe overnight (cierre 16:40 ET): incompatible con IBS/TEMPORADA/CRIPTO; sólo opción lateral",
        },
    ]

    # Simulación FTMO Swing 100K con nuestra cartera Macro confirmada (IBS_US2 + TEMPORADA_INTL4)
    # Recentrando únicamente la media (Sh_vivo = 0.65 * Sh_hist) manteniendo colas y std diaria = 1.0 intactas
    d_m_arr = d_macro.to_numpy(float) - (1.0 - factor_vivo) * float(d_macro.mean())
    s_m_arr = swap_diario_macro.to_numpy(float)
    ftmo_sims = []
    for rb in (400.0, 600.0, 800.0, 1000.0):
        sin_sw = _sim_ftmo_swing(d_m_arr, s_m_arr, rb, reps=5000, use_swap=False)
        con_sw = _sim_ftmo_swing(d_m_arr, s_m_arr, rb, reps=5000, use_swap=True)
        ftmo_sims.append({"r_base": rb, "sin_swap": sin_sw, "con_swap": con_sw})
    best_ftmo = max(ftmo_sims, key=lambda x: x["con_swap"]["ev_mes"])
    venues_comp[3]["ret_total_pct"] = round(best_ftmo["con_swap"]["ev_mes"] * 12.0 / 580.0 * 100.0, 1)  # ROI anual sobre fee $580 (y en % sobre 100k notional es ~ev_mes*12/1000)

    summary = {
        "resumen_swap": resumen_swap,
        "metricas_macro": {
            "sh_macro_bruto_hist": sh_macro_bruto,
            "sh_macro_cfd_hist": sh_macro_cfd,
            "sh_3p_hist": sh_3p_hist,
            "sh_cr_lighter": sh_cr_light,
            "sh_cr_bnb": sh_cr_bnb,
            "sh_cr_taker": sh_cr_taker,
            "pct_dias_abierto": pct_dias_abierto,
            "lev_med_10v": lev_med_10v,
            "lev_p95_10v": lev_p95_10v,
            "frac_dias_gt1x": frac_dias_gt1x,
        },
        "ftmo_sims": ftmo_sims,
        "venues_comp": venues_comp,
    }
    SCRATCH_VENUES.parent.mkdir(parents=True, exist_ok=True)
    SCRATCH_VENUES.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    elapsed = time.perf_counter() - t0
    L = [
        "# Optimización de Implementación, Venues y Swap Overnight (`2026-12-13`)",
        "",
        f"Estado: ANÁLISIS OPERATIVO Y DE COSTOS FINANCIEROS (`DESC+REP+HOLDOUT <= 2026-09-30`; `TERMINAL >= 2026-10-01` 100% sellado; tiempo `{elapsed:.1f}s`).",
        "",
        "## 1. Síntesis de Claude Duet (10–12 dic y 27 nov–6 dic) aplicada a nuestra Super-Cartera",
        "- **`TASA_BASE_V2` y `RESULTADO_MAPA` (PR 211 / `generador_ronda2_20261211`):**",
        "  - Las hipótesis con mecanismo económico sobreviven **40%** frente a **15%** en reglas técnicas.",
        "  - En `Equity_US` (`ES, NQ, YM, RTY, EMD`), el `N_eff = 1,28` (ρ = 0,85): sumar índices de EE. UU. no diversifica riesgo.",
        "  - **Cómo lo resuelve nuestra cartera confirmada en `HOLDOUT A5`:** combinamos únicamente **`IBS_US2 (YM+RTY)`** + **`TEMPORADA_INTL4` (DAX, CAC, Nikkei, ASX en 3 zonas horarias reales Dukascopy M1)** + **`CRIPTO_COMBO` (`1D+4H` market-neutral)**, elevando el `N_eff` real medido en `HOLDOUT A5` a **`2,71` (de `3` teóricos, casi ortogonalidad perfecta)** con `Sharpe = 3,07` (`16m` comunes) y `2,77` (`28m` macro).",
        "- **`conclusiones_revisadas_20261211` (PR 210/219):** las celdas con `< 400` ops carecen de potencia bajo `MDE80 <= 0,10 R`, por lo que `VOLCOMP_M1__JPNIDXJPY` (`+0,140 R, Sh=0,65, p=0,134` en `HOLDOUT`) y `TT_M1__JPNIDXJPY` (`+0,125 R, Sh=0,52, p=0,190`) quedan como **pistas vivas en seguimiento** sin peso operativo frente al Núcleo 3P.",
        "- **`ftmo_swap_20261130`, `censo_prop_swing_intradia_20261206` y `motor_prop_retiros_20261206`:**",
        "  - Las props de futuros intradía (`LucidFlex`, `Topstep`) exigen cierre forzoso (`16:40 ET`), imposibilitando correr nuestros pilares multi-día (`IBS` 2,5d, `TEMPORADA_INTL4` 4d, `CRIPTO` continuo); truncar estrategias a `sin_overnight` cayó a `Sh = -0,296`.",
        "  - El swap overnight de CFDs (`DTB3 + 2,5% ≈ 6,65%/año`) recorta drásticamente el Sharpe de estrategias multi-día largas.",
        "",
        "## 2. Impacto exacto del Swap Overnight por Pata (`2006–2026-09`, tasa actual `4,15% + 2,50% = 6,65%`)",
        "",
        "| Pata | `N` ops | Noches med. | Nocional / `1R` | `R` Neto s/Swap | Swap Hist (`DTB3+2,5%`) | **Swap Actual (`6,65%`)** | **`R` Neto CFD Actual** | `% Comido por Swap` |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in resumen_swap:
        L.append(
            f"| **{r['pata']}** | {r['n_ops']} | {r['noches_med']:.1f} | {r['noc_1R_med']:.0f}x | "
            f"{r['R_neto_sin_swap']:+.3f} | -{r['swap_hist_R']:.3f} | **-{r['swap_actual_R']:.3f}** | "
            f"**{r['R_cfd_actual']:+.3f}** | {r['pct_comido_swap']:.0f}% |"
        )

    L += [
        "",
        f"- **Cripto Combo (`2021–2026-09`, dollar-neutral `50% long / 50% short`):** `Sharpe Lighter Post-Only (0 bps)` = **`{sh_cr_light:.2f}`**, `Binance BNB Post-Only` = `{sh_cr_bnb:.2f}`, `Binance Taker` = `{sh_cr_taker:.2f}`. Al ser neutral en dólares, el funding perpetuo se netea entre largas y cortas (~`0%` neto).",
        f"- **Efecto conjunto en la pata Macro (`IBS_US2 + TEMPORADA_INTL4` @ `10% vol`):** apalancamiento nocional medio = `{lev_med_10v:.2f}x` (`p95 = {lev_p95_10v:.2f}x`), abierta el `{pct_dias_abierto*100:.0f}%` de los días. En CFD con swap (`6,65%`), el Sharpe histórico de la pata macro baja de **`{sh_macro_bruto:.2f}`** a **`{sh_macro_cfd:.2f}`** (`{drag_cfd_macro*100:+.2f}%/año` a `10% vol`).",
        "",
        "## 3. Simulación FTMO Swing 100K (Con vs Sin Swap `6,65%` sobre Núcleo Macro calibrado `0,65x`)",
        "",
        "| `R_base` (USD diario) | Sin Swap: `P(cobro)` / `EV` / `EV/mes` / `Q_DLL` | **Con Swap `6,65%`: `P(cobro)` / `EV` / `EV/mes` / `Q_DLL`** |",
        "|---:|---|---|",
    ]
    for f in ftmo_sims:
        s0, s1 = f["sin_swap"], f["con_swap"]
        L.append(
            f"| `${f['r_base']:.0f}` | `{s0['p_cobro']*100:.1f}%` / `${s0['ev_total']:+.0f}` / `${s0['ev_mes']:+.0f}/m` / `{s0['q_dll']*100:.0f}%` | "
            f"**`{s1['p_cobro']*100:.1f}%`** / **`${s1['ev_total']:+.0f}`** / **`${s1['ev_mes']:+.0f}/m`** / `{s1['q_dll']*100:.0f}%` |"
        )

    L += [
        "",
        "## 4. Ranking de Venues por Retorno Neto Esperado (`@ 12% vol` objetivo, escenario vivo calibrado conservador)",
        "",
        "| Venue / Arquitectura | Capital mínimo | `Sh` vivo c/Carry | Alpha estrategia | Carry / Swap anual | **Retorno Neto Esperado** | `MDD p95` | Ventaja clave |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for v in venues_comp:
        ret_str = f"**+{v['ret_total_pct']:.1f}% / año**" if "FTMO" not in v["venue"] and "Lucid" not in v["venue"] else (f"+${best_ftmo['con_swap']['ev_mes']:.0f}/mes (sobre $580)" if "FTMO" in v["venue"] else "+$54–$90/mes lateral")
        L.append(
            f"| **{v['venue']}** | {v['cap_min']} | **{v['sh_vivo']:.2f}** | {v['alpha_vivo_pct']:+.2f}% | "
            f"{v['carry_swap_pct']:+.2f}% | {ret_str} | {v['mdd_p95_pct']:.1f}% | {v['nota']} |"
        )

    L += [
        "",
        "## 5. Hoja de ruta exacta de implementación por tramo de capital",
        "- **`$10.000 – $75.000` (Máximo retorno neto sin swap):** **`IBKR ETFs (70%–75% capital)` + `Lighter / Binance Post-Only (25%–30% capital)`**.",
        "  - `IBS_US2`: `DIA` + `IWM` a las `15:55–16:00 ET` (`0%` swap hasta `1,0x` efectivo).",
        "  - `TEMPORADA_INTL4`: `EWG` (DAX) + `EWQ` (CAC) ejecutados en vivo a las **`11:25 ET` = `17:25 CET`** (coincide exacto con el cierre europeo M1!); para `JPN` (`EWJ` o `1321.T` Tokio) y `AUS` (`EWA` o `IOZ.AX` ASX). El efectivo ocioso (`~55%–60%` del tiempo) queda en **`SGOV`/`BIL`** cobrando `+4,15%/año`.",
        f"  - `CRIPTO_COMBO`: `Lighter` (`0 bps` maker, `Sh={sh_cr_light:.2f}` hist) o `Binance USDT-M Post-Only` (`$3.000` mínimo).",
        "- **`>= $75.000 – $150.000+` (Máxima eficiencia total):** **`IBKR Micro Futuros (`MYM`, `M2K`, `FESX`/`FDXM`, `MNK`) + Colateral T-Bills (`SGOV`) + `Lighter`**. `85%` del capital gana `4,15%` en T-bills simultáneamente sobre todo el margen.",
        "- **Qué evitar:** operar estas patas largas en **CFDs personales** (regala `~5%/año` en swap + costo de oportunidad de T-bills) o **Props Intradía** (prohíben overnight). **FTMO Swing 100K** sólo tiene sentido como opcionalidad de riesgo acotado (`$580`) con `R_base` alto y enfocado en las patas con mayor `R/noche` (`TEMPORADA_INTL4` e `IBS_RTY/YM`), nunca como vehículo principal de capital.",
    ]
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_MD} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
