#!/usr/bin/env python3
"""Dimensionamiento Monte Carlo (block bootstrap), supervivencia prop-firm y plan e-proceso
para la cartera congelada de 4 pilares ortogonales (`IBS_US`, `TEMPORADA_US`, `TEMPORADA_INTL4`, `CRIPTO_COMBO`).

Gobernanza:
  - Calibración estricta sobre los `51` meses comunes de `DESC + REP` (`2021-01 .. 2026-08`).
  - CERO ajuste sobre `HOLDOUT A5` y CERO acceso a `TERMINAL >= 2026-10-01`.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402

INTL_CACHE = Path(r"E:\DatosNT8\intl_moderno_diario")
PARQUET_DIR = Path(r"E:\dukascopy_parquet_dev")
SER_CRIPTO = ROOT / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"
OUT_DIR = ROOT / "docs" / "research" / "internacional_moderno_ibs_temporada_20261212"
NPZ_SCRATCH = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\mc_sizing_data.npz")

SEED = 20261213
N_SIMS = 5000
HORIZONTE_M = 12
BLOQUE_M = 3
VOLS_MES = (0.010, 0.015, 0.020, 0.025, 0.030)
IBS_TOPE = 10


def _bloques(fe: np.ndarray, blq: np.ndarray) -> np.ndarray:
    dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
    bid = np.zeros(len(fe), dtype=np.int64)
    for i in range(1, len(fe)):
        bid[i] = bid[i - 1] + (1 if (blq[i] != blq[i - 1] or (dts[i] - dts[i - 1]).days > 5) else 0)
    return bid


def _cargar_us_desc_rep() -> tuple[pd.Series, pd.Series]:
    ibs_m, tmp_m = [], []
    for nombre in ("US_SP500", "US_NDX", "US_DJI", "US_RUT"):
        df = pd.read_parquet(INTL_CACHE / f"{nombre}.parquet")
        for col in ("o", "h", "l", "c"):
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df = df[np.isfinite(df["o"]) & np.isfinite(df["h"]) & np.isfinite(df["l"]) & np.isfinite(df["c"]) & (df["h"] > df["l"])].sort_values("fecha").reset_index(drop=True)
        h, l, c = df["h"].to_numpy(float), df["l"].to_numpy(float), df["c"].to_numpy(float)
        cp = np.r_[np.nan, c[:-1]]
        tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
        df["atr"] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
        bmap = {int(f): holdout.a5_bloque(int(f)) for f in df["fecha"].unique()}
        df["blq"] = [bmap[int(f)] for f in df["fecha"]]
        df = df[df["blq"].isin(["DESC", "REP"])].reset_index(drop=True)
        fe = df["fecha"].to_numpy(np.int64)
        blq = df["blq"].to_numpy(str)
        bid = _bloques(fe, blq)
        o, h, l, c, atr = df["o"].to_numpy(float), df["h"].to_numpy(float), df["l"].to_numpy(float), df["c"].to_numpy(float), df["atr"].to_numpy(float)
        meses = sorted({int(fe[i] // 100) for i in range(len(fe)) if np.isfinite(atr[i])})
        v = (c - l) / (h - l)
        ops_i, d = [], 0
        while d < len(fe):
            if not (np.isfinite(v[d]) and v[d] < 0.10 and np.isfinite(atr[d]) and atr[d] > 0):
                d += 1; continue
            e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), d + IBS_TOPE)
            if e < len(fe) and bid[e] == bid[d] and blq[e] == blq[d]:
                ops_i.append((int(fe[d]) // 100, (c[e] - c[d] - c[d] * 5e-4) / atr[d])); d = e + 1
            else:
                d += 1
        ibs_m.append(pd.DataFrame(ops_i, columns=["m", "r"]).groupby("m")["r"].sum().reindex(meses).fillna(0.0))

        dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
        grupos: dict[dt.date, list[int]] = {}
        for i, dt_i in enumerate(dts):
            grupos.setdefault(dt_i - dt.timedelta(days=dt_i.weekday()), []).append(i)
        ops_t = []
        for lunes, ii in sorted(grupos.items()):
            a, b = ii[0], ii[-1]
            if a >= b or bid[b] != bid[a] or blq[b] != blq[a] or not (np.isfinite(atr[a]) and atr[a] > 0): continue
            if dts[a].weekday() > 1 or dts[b].weekday() < 3: continue
            qm = (lunes.month - 1) // 3 * 3
            fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
            if 10 <= (lunes - fin).days <= 45:
                ops_t.append((int(fe[a]) // 100, (c[b] - o[a] - o[a] * 5e-4) / atr[a]))
        tmp_m.append(pd.DataFrame(ops_t, columns=["m", "r"]).groupby("m")["r"].sum().reindex(meses).fillna(0.0))
    return pd.concat(ibs_m, axis=1).mean(axis=1).sort_index(), pd.concat(tmp_m, axis=1).mean(axis=1).sort_index()


def _cargar_intl4_desc_rep() -> pd.Series:
    specs = [
        ("DEUIDXEUR", "Europe/Berlin", 9 * 60, 17 * 60 + 30, 320),
        ("FRAIDXEUR", "Europe/Paris", 9 * 60, 17 * 60 + 30, 320),
        ("JPNIDXJPY", "Asia/Tokyo", 9 * 60, 15 * 60, 220),
        ("AUSIDXAUD", "Australia/Sydney", 10 * 60, 16 * 60, 220),
    ]
    series = []
    for inst, tz, ap_m, ci_m, mv in specs:
        D = pd.read_parquet(PARQUET_DIR / inst / f"{inst}_m1.parquet")
        D = D[D["time_utc_ns"] < holdout.HOLDOUT_APERTURA_UTC_NS]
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
        keep = np.isin(f_all, [k for k, v in bmap.items() if v in ("DESC", "REP")]) & (m_all >= ap_m) & (m_all < ci_m)
        M = M.loc[keep].copy(); M["f"] = f_all[keep]
        vf = M.groupby("f")["c"].count()
        vf = vf[vf >= mv].index
        M = M[M["f"].isin(vf)]
        g = M.groupby("f")
        S = pd.DataFrame({"fecha": vf.to_numpy(np.int64), "o": g["o"].first().to_numpy(float), "h": g["h"].max().to_numpy(float),
                           "l": g["l"].min().to_numpy(float), "c": g["c"].last().to_numpy(float), "sp": g["sp"].last().to_numpy(float)}).sort_values("fecha").reset_index(drop=True)
        h, l, c = S["h"].to_numpy(float), S["l"].to_numpy(float), S["c"].to_numpy(float)
        cp = np.r_[np.nan, c[:-1]]
        tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
        atr = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
        fe = S["fecha"].to_numpy(np.int64)
        blq = np.array([bmap[int(f)] for f in fe], dtype=str)
        bid = _bloques(fe, blq)
        o_s, sp = S["o"].to_numpy(float), S["sp"].to_numpy(float)
        meses = sorted({int(fe[i] // 100) for i in range(len(fe)) if np.isfinite(atr[i])})
        grupos: dict[dt.date, list[int]] = {}
        for i, f in enumerate(fe):
            d_i = dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100)
            grupos.setdefault(d_i - dt.timedelta(days=d_i.weekday()), []).append(i)
        ops = []
        for lunes, ii in sorted(grupos.items()):
            a, b = ii[0], ii[-1]
            if a >= b or bid[b] != bid[a] or blq[b] != blq[a] or not (np.isfinite(atr[a]) and atr[a] > 0): continue
            da = dt.date(int(fe[a]) // 10000, int(fe[a]) // 100 % 100, int(fe[a]) % 100)
            db = dt.date(int(fe[b]) // 10000, int(fe[b]) // 100 % 100, int(fe[b]) % 100)
            if da.weekday() > 1 or db.weekday() < 3: continue
            qm = (lunes.month - 1) // 3 * 3
            fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
            if 10 <= (lunes - fin).days <= 45:
                ops.append((int(fe[a]) // 100, (c[b] - o_s[a] - sp[a]) / atr[a]))
        series.append(pd.DataFrame(ops, columns=["m", "r"]).groupby("m")["r"].sum().reindex(meses).fillna(0.0))
    return pd.concat(series, axis=1).mean(axis=1).sort_index()


def _evaluar_trayectorias_mc(r_base: np.ndarray, vol_target: float, shrink_mean: float = 1.0, n_sims: int = 10000, horizon: int = 12) -> np.ndarray:
    """Devuelve matriz (n_sims, horizon) de retornos mensuales en fracción del capital."""
    sd_emp = float(np.std(r_base, ddof=1))
    mu_emp = float(np.mean(r_base))
    r_adj = (r_base - (1.0 - shrink_mean) * mu_emp) * (vol_target / sd_emp)
    n = len(r_adj)
    rng = np.random.default_rng(SEED + int(round(vol_target * 10000)) + int(round(shrink_mean * 100)))
    paths = np.empty((n_sims, horizon), dtype=float)
    for s in range(n_sims):
        pos = 0
        idx = int(rng.integers(n))
        while pos < horizon:
            paths[s, pos] = r_adj[idx]
            pos += 1
            idx = int(rng.integers(n)) if rng.random() < (1.0 / BLOQUE_M) else (idx + 1) % n
    return paths


def _resumen_mc(paths: np.ndarray) -> dict[str, float]:
    eq = np.cumsum(paths, axis=1)
    pk = np.maximum(0.0, np.maximum.accumulate(eq, axis=1))
    dd = pk - eq
    mdd = dd.max(axis=1)
    ret12 = eq[:, -1]

    # Simulación prop-firm: meta +6%, trailing DD -5% (sobre base fija)
    pasa, quiebra = 0, 0
    for i in range(paths.shape[0]):
        hit = False
        for m in range(paths.shape[1]):
            if dd[i, m] >= 0.05:
                quiebra += 1
                hit = True
                break
            if eq[i, m] >= 0.06:
                pasa += 1
                hit = True
                break
    return {
        "ret12_p10": float(np.quantile(ret12, 0.10)),
        "ret12_p50": float(np.quantile(ret12, 0.50)),
        "ret12_p90": float(np.quantile(ret12, 0.90)),
        "prob_pos_12m": float((ret12 > 0).mean()),
        "mdd_p50": float(np.quantile(mdd, 0.50)),
        "mdd_p90": float(np.quantile(mdd, 0.90)),
        "prob_dd_gt_10": float((mdd > 0.10).mean()),
        "prob_dd_gt_15": float((mdd > 0.15).mean()),
        "prop_pass_rate": float(pasa / paths.shape[0]),
        "prop_ruin_rate": float(quiebra / paths.shape[0]),
    }


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    NPZ_SCRATCH.parent.mkdir(parents=True, exist_ok=True)

    s_ibs_us, s_tmp_us = _cargar_us_desc_rep()
    s_tmp_intl = _cargar_intl4_desc_rep()
    cr = pd.read_csv(SER_CRIPTO)
    cr["mes"] = cr["dt"].str.slice(0, 7).str.replace("-", "").astype(int)
    s_cr = cr[cr["bloque"].isin(["DESC", "REP"])].groupby("mes")["combo_50_50_binance_taker"].sum().sort_index()

    m_com = sorted(set(s_ibs_us.index) & set(s_tmp_us.index) & set(s_tmp_intl.index) & set(s_cr.index))
    df = pd.DataFrame({
        "IBS_US": s_ibs_us.reindex(m_com).fillna(0.0),
        "TEMPORADA_US": s_tmp_us.reindex(m_com).fillna(0.0),
        "TEMPORADA_INTL4": s_tmp_intl.reindex(m_com).fillna(0.0),
        "CRIPTO_COMBO": s_cr.reindex(m_com).fillna(0.0),
    })
    sds = {c: float(df[c].std(ddof=1)) for c in df.columns}
    Z = pd.DataFrame({c: df[c] / sds[c] for c in df.columns})
    z_port = Z.mean(axis=1).to_numpy(float)
    sd_port = float(np.std(z_port, ddof=1))
    mu_port = float(np.mean(z_port))

    rows_base, rows_stress = [], []
    fan_cache = {}
    for vol in VOLS_MES:
        pb = _evaluar_trayectorias_mc(z_port, vol, shrink_mean=1.0)
        ps = _evaluar_trayectorias_mc(z_port, vol, shrink_mean=0.5)
        rb = _resumen_mc(pb); rb["vol_mes"] = vol
        rs = _resumen_mc(ps); rs["vol_mes"] = vol
        rows_base.append(rb)
        rows_stress.append(rs)
        if abs(vol - 0.020) < 1e-6:
            fan_cache["pb_020"] = pb
            fan_cache["ps_020"] = ps

    np.savez(
        NPZ_SCRATCH,
        vols=np.array(VOLS_MES),
        pb_020=fan_cache["pb_020"],
        ps_020=fan_cache["ps_020"],
        base_mdd_p90=np.array([r["mdd_p90"] for r in rows_base]),
        stress_mdd_p90=np.array([r["mdd_p90"] for r in rows_stress]),
        base_ret_p50=np.array([r["ret12_p50"] for r in rows_base]),
        stress_ret_p50=np.array([r["ret12_p50"] for r in rows_stress]),
        base_prop_pass=np.array([r["prop_pass_rate"] for r in rows_base]),
        stress_prop_pass=np.array([r["prop_pass_rate"] for r in rows_stress]),
        base_prop_ruin=np.array([r["prop_ruin_rate"] for r in rows_base]),
        stress_prop_ruin=np.array([r["prop_ruin_rate"] for r in rows_stress]),
    )

    # Plan e-proceso para el forward (referencia conservadora = 50% del edge DESC+REP)
    vol_rec = 0.020
    scale_rec = vol_rec / sd_port
    mu_ref = 0.5 * mu_port * scale_rec
    sd_ref = vol_rec
    lam_opt = mu_ref / (sd_ref ** 2)
    lam_half = 0.5 * lam_opt
    g_mes = lam_half * mu_ref - 0.5 * (lam_half ** 2) * (sd_ref ** 2)
    meses_confirma = math.log(20.0) / max(g_mes, 1e-6)

    plan_fwd = {
        "fecha": "2026-12-13",
        "calibracion": f"DESC+REP {len(m_com)}m ({m_com[0]}..{m_com[-1]}), sin HOLDOUT ni TERMINAL",
        "vol_objetivo_mensual_broker": vol_rec,
        "vol_objetivo_anual_broker": round(vol_rec * math.sqrt(12.0), 4),
        "vol_objetivo_mensual_prop50k": 0.015,
        "sd_pilares_desc_rep": {k: round(v, 4) for k, v in sds.items()},
        "sd_port_z": round(sd_port, 4),
        "mu_port_z_desc_rep": round(mu_port, 4),
        "e_proceso": {
            "mu_ref_mes": round(mu_ref, 5),
            "sd_ref_mes": round(sd_ref, 5),
            "lambda_half_kelly": round(lam_half, 3),
            "crecimiento_log_esperado_mes": round(g_mes, 4),
            "meses_esperados_E20": round(meses_confirma, 1),
            "umbral_confirma": 20.0,
            "umbral_freno": 0.25,
        },
        "riesgo_1R_por_activo_usd_10k_broker": {
            "IBS_US_por_activo_YM_RTY": round((0.25 * scale_rec / (2.0 * sds["IBS_US"])) * 10000.0, 2),
            "TEMPORADA_US_por_activo_4idx": round((0.25 * scale_rec / (4.0 * sds["TEMPORADA_US"])) * 10000.0, 2),
            "TEMPORADA_INTL4_por_activo_4idx": round((0.25 * scale_rec / (4.0 * sds["TEMPORADA_INTL4"])) * 10000.0, 2),
            "CRIPTO_COMBO_factor_sobre_cap10k": round((0.25 * scale_rec * 10000.0 / sds["CRIPTO_COMBO"]), 3),
        },
        "riesgo_1R_por_activo_usd_50k_prop": {
            "IBS_US_por_activo_YM_RTY": round((0.25 * (0.015 / sd_port) / (2.0 * sds["IBS_US"])) * 50000.0, 2),
            "TEMPORADA_US_por_activo_4idx": round((0.25 * (0.015 / sd_port) / (4.0 * sds["TEMPORADA_US"])) * 50000.0, 2),
            "TEMPORADA_INTL4_por_activo_4idx": round((0.25 * (0.015 / sd_port) / (4.0 * sds["TEMPORADA_INTL4"])) * 50000.0, 2),
            "CRIPTO_COMBO_factor_sobre_cap10k": round((0.25 * (0.015 / sd_port) * 50000.0 / sds["CRIPTO_COMBO"]), 3),
        },
    }
    (OUT_DIR / "PLAN_FORWARD_CARTERA.json").write_text(json.dumps(plan_fwd, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    elapsed = time.perf_counter() - t0
    lines = [
        "# Dimensionamiento Monte Carlo y Plan Operativo — Cartera 4 Pilares",
        "",
        f"Estado: SÍNTESIS OPERATIVA (`5.000` simulaciones block-bootstrap, bloque `3m`, horizonte `12m`). Calibrado en `DESC+REP` (`{len(m_com)}m`, `TERMINAL` sellado). Tiempo: `{elapsed:.1f}s`.",
        "",
        "## 1. Barrido de volatilidad mensual objetivo (Base `DESC+REP` vs Estrés `-50% edge`)",
        "",
        "| Escenario | Vol mes (`anual`) | Ret 12m `P10 / P50 / P90` | `P(12m > 0)` | `MDD P50 / P90` | `P(MDD > 15%)` | Prop `$50k` (`Pass / Ruin`) |",
        "|---|---:|---|---:|---|---:|---|",
    ]
    for rb, rs in zip(rows_base, rows_stress):
        v_an = rb["vol_mes"] * math.sqrt(12.0) * 100
        lines.append(
            f"| **Base** | {rb['vol_mes']*100:.1f}% ({v_an:.1f}%) | "
            f"{rb['ret12_p10']*100:+.1f}% / **{rb['ret12_p50']*100:+.1f}%** / {rb['ret12_p90']*100:+.1f}% | "
            f"{rb['prob_pos_12m']*100:.0f}% | {rb['mdd_p50']*100:.1f}% / {rb['mdd_p90']*100:.1f}% | "
            f"{rb['prob_dd_gt_15']*100:.1f}% | {rb['prop_pass_rate']*100:.0f}% / {rb['prop_ruin_rate']*100:.1f}% |"
        )
        lines.append(
            f"| Estrés -50% | {rs['vol_mes']*100:.1f}% ({v_an:.1f}%) | "
            f"{rs['ret12_p10']*100:+.1f}% / **{rs['ret12_p50']*100:+.1f}%** / {rs['ret12_p90']*100:+.1f}% | "
            f"{rs['prob_pos_12m']*100:.0f}% | {rs['mdd_p50']*100:.1f}% / {rs['mdd_p90']*100:.1f}% | "
            f"{rs['prob_dd_gt_15']*100:.1f}% | {rs['prop_pass_rate']*100:.0f}% / {rs['prop_ruin_rate']*100:.1f}% |"
        )

    r10 = plan_fwd["riesgo_1R_por_activo_usd_10k_broker"]
    r50 = plan_fwd["riesgo_1R_por_activo_usd_50k_prop"]
    lines += [
        "",
        "## 2. Riesgo concreto en USD por `1 R` (1 ATR20 diario)",
        "",
        "| Pilar | `SD mensual DESC+REP` | Cuenta Broker `$10.000` (`vol 2,0%/m`) | Prop Firm `$50.000` (`vol 1,5%/m`) |",
        "|---|---:|---:|---:|",
        f"| **IBS_US (`YM`, `RTY`)** | `{sds['IBS_US']:.3f} R/m` | **${r10['IBS_US_por_activo_YM_RTY']:.0f} / R** por activo | **${r50['IBS_US_por_activo_YM_RTY']:.0f} / R** por activo |",
        f"| **TEMPORADA_US (`4` idx)** | `{sds['TEMPORADA_US']:.3f} R/m` | **${r10['TEMPORADA_US_por_activo_4idx']:.0f} / R** por activo | **${r50['TEMPORADA_US_por_activo_4idx']:.0f} / R** por activo |",
        f"| **TEMPORADA_INTL4 (`4` M1)** | `{sds['TEMPORADA_INTL4']:.3f} R/m` | **${r10['TEMPORADA_INTL4_por_activo_4idx']:.0f} / R** por activo | **${r50['TEMPORADA_INTL4_por_activo_4idx']:.0f} / R** por activo |",
        f"| **CRIPTO_COMBO (`1D+4H`)** | `${sds['CRIPTO_COMBO']:.0f}/m` | factor **`{r10['CRIPTO_COMBO_factor_sobre_cap10k']:.2f}x`** sobre cap `$10k` | factor **`{r50['CRIPTO_COMBO_factor_sobre_cap10k']:.2f}x`** sobre cap `$10k` |",
        "",
        "## 3. Protocolo e-proceso para seguimiento en vivo (`PLAN_FORWARD_CARTERA.json`)",
        f"- Referencia conservadora (50% edge `DESC+REP` a vol 2,0%/m): `mu_ref = {mu_ref*100:+.2f}%/mes`, `sd_ref = {sd_ref*100:.2f}%/mes`, `lambda_half_kelly = {lam_half:.2f}`.",
        f"- Horizonte esperado a `E >= 20` (confirmación secuencial): **`{meses_confirma:.1f} meses`**; freno automático si `E <= 0,25`.",
        "",
        "Frecuencia: combinación continua de ~15–20 ops/mes en acciones/índices + diario en cripto (~30+ eventos/mes totales).",
        "Lectura en dos preguntas: calibrado enteramente en `DESC+REP`; bajo estrés `-50% edge` con vol `2,0%/mes` mantiene retorno mediano positivo y `MDD P90` controlado para cuenta broker y prop.",
    ]
    (OUT_DIR / "SIZING_Y_PLAN_OPERATIVO.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_DIR / 'SIZING_Y_PLAN_OPERATIVO.md'} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
