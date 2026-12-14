#!/usr/bin/env python3
"""Auditoría forense multi-método (EdgeLab `lectura_dos_preguntas`, `vida_ventaja`,
`diagnostico_grilla`, nulo circular, cola izquierda 15% y N_eff) sobre los pilares
validados (`IBS_US`, `TEMPORADA_US`, `TEMPORADA_INTL4`, `CRIPTO_COMBO`, `PRIMAS_CANASTA`).

Gobernanza:
  - En `DESC+REP`, analiza 1990–2026-08 sin tocar `HOLDOUT` ni `TERMINAL`.
  - En `HOLDOUT A5`, lee exclusivamente las series ya publicadas de las aperturas previas.
  - `TERMINAL >= 2026-10-01` 100% sellado.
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
sys.path.insert(0, str(ROOT / "tools"))

import primas_holdout_a6 as PHA6  # noqa: E402
from edgelab import holdout  # noqa: E402
from edgelab.research import lectura_dos_preguntas as LDP, vida_ventaja as VV  # noqa: E402

PRE2006_DIR = Path(r"E:\DatosNT8\pre2006_diario")
INTL_CACHE = Path(r"E:\DatosNT8\intl_moderno_diario")
PARQUET_DIR = Path(r"E:\dukascopy_parquet_dev")
SER_CRIPTO = ROOT / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"
OPS_IBS_HO = ROOT / "docs" / "research" / "holdout_a6_ibs_donch_20261212" / "OPS_HOLDOUT_A5_IBS_YM_RTY_EMD.csv.gz"
OPS_INTL_HO = ROOT / "docs" / "research" / "holdout_a6_intl_m1_20261213" / "OPS_HOLDOUT_A5_INTL_M1.csv.gz"
SER_PRIMAS_HO = ROOT / "docs" / "research" / "primas_holdout_a6_20261209" / "SERIES_HOLDOUT_MENSUALES.csv"
OUT_MD = ROOT / "docs" / "research" / "auditoria_y_diversificacion_20261213" / "AUDITORIA_FORENSE_PILARES.md"
SCRATCH_JSON = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\auditoria_forense.json")

SEED = 20261213
IBS_TOPE = 10


def _bloques(fe: np.ndarray, blq: np.ndarray) -> np.ndarray:
    dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
    bid = np.zeros(len(fe), dtype=np.int64)
    for i in range(1, len(fe)):
        bid[i] = bid[i - 1] + (1 if (blq[i] != blq[i - 1] or (dts[i] - dts[i - 1]).days > 5) else 0)
    return bid


def _sharpe(m: np.ndarray) -> float:
    m = np.asarray(m, dtype=float)
    sd = float(m.std(ddof=1)) if len(m) > 1 else 0.0
    return float(m.mean() / sd * math.sqrt(12.0)) if sd > 1e-12 else 0.0


def _stress_episodios(s: pd.Series) -> dict[str, Any]:
    s = s.dropna().sort_index()
    vals = s.to_numpy(float)
    idx_top3 = np.argsort(vals)[-3:] if len(vals) > 6 else np.array([], dtype=int)
    idx_bot3 = np.argsort(vals)[:3] if len(vals) > 6 else np.array([], dtype=int)
    mask_ex_top3 = np.ones(len(vals), dtype=bool); mask_ex_top3[idx_top3] = False
    mask_ex_bot3 = np.ones(len(vals), dtype=bool); mask_ex_bot3[idx_bot3] = False
    yrs = s.index.to_numpy(int) // 100
    mask_ex_yrs = ~np.isin(yrs, [2020, 2025, 2026])
    return {
        "n_meses": int(len(vals)),
        "sh_base": round(_sharpe(vals), 3),
        "sh_ex_top3": round(_sharpe(vals[mask_ex_top3]), 3),
        "sh_ex_bot3": round(_sharpe(vals[mask_ex_bot3]), 3),
        "sh_ex_20_25_26": round(_sharpe(vals[mask_ex_yrs]), 3) if mask_ex_yrs.sum() >= 6 else float("nan"),
        "n_ex_20_25_26": int(mask_ex_yrs.sum()),
        "top3": {str(s.index[i]): round(float(vals[i]), 4) for i in idx_top3},
        "bot3": {str(s.index[i]): round(float(vals[i]), 4) for i in idx_bot3},
    }


def _datos_us4(pre2006: bool, bloques_ok: tuple[str, ...]) -> dict[str, Any]:
    """Calcula operaciones activas vs control pasivo semanal/diario para US4."""
    specs = [("S&P500", "US_SP500"), ("Nasdaq100", "US_NDX"), ("DowJones", "US_DJI"), ("Russell2000", "US_RUT")]
    tmp_ops, tmp_ctrl, ibs_ops, ibs_ctrl = [], [], [], []
    tmp_m_act, tmp_m_ctl, ibs_m_act = [], [], []
    for p_name, m_name in specs:
        path = (PRE2006_DIR / f"{p_name}.parquet") if pre2006 else (INTL_CACHE / f"{m_name}.parquet")
        df = pd.read_parquet(path)
        for col in ("o", "h", "l", "c"):
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df = df[np.isfinite(df["o"]) & np.isfinite(df["h"]) & np.isfinite(df["l"]) & np.isfinite(df["c"]) & (df["h"] > df["l"])].sort_values("fecha").reset_index(drop=True)
        h, l, c = df["h"].to_numpy(float), df["l"].to_numpy(float), df["c"].to_numpy(float)
        cp = np.r_[np.nan, c[:-1]]
        tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
        df["atr"] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
        if pre2006:
            df["blq"] = "PRE2006"
        else:
            bmap = {int(f): holdout.a5_bloque(int(f)) for f in df["fecha"].unique()}
            df["blq"] = [bmap[int(f)] for f in df["fecha"]]
            df = df[df["blq"].isin(bloques_ok)].reset_index(drop=True)
        fe = df["fecha"].to_numpy(np.int64)
        blq = df["blq"].to_numpy(str)
        bid = _bloques(fe, blq)
        o, h, l, c, atr = df["o"].to_numpy(float), df["h"].to_numpy(float), df["l"].to_numpy(float), df["c"].to_numpy(float), df["atr"].to_numpy(float)
        meses = sorted({int(fe[i] // 100) for i in range(len(fe)) if np.isfinite(atr[i])})

        # TEMPORADA activo vs fuera de temporada
        dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
        grupos: dict[dt.date, list[int]] = {}
        for i, dt_i in enumerate(dts):
            grupos.setdefault(dt_i - dt.timedelta(days=dt_i.weekday()), []).append(i)
        act_list, ctl_list = [], []
        for lunes, ii in sorted(grupos.items()):
            a, b = ii[0], ii[-1]
            if a >= b or bid[b] != bid[a] or blq[b] != blq[a] or not (np.isfinite(atr[a]) and atr[a] > 0): continue
            if dts[a].weekday() > 1 or dts[b].weekday() < 3: continue
            r_b = (c[b] - o[a]) / atr[a]
            f_b = (o[a] * 5e-4) / atr[a]
            qm = (lunes.month - 1) // 3 * 3
            fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
            rec = (int(fe[a]) // 100, r_b - f_b, r_b - 2 * f_b, r_b - 3 * f_b)
            if 10 <= (lunes - fin).days <= 45:
                act_list.append(rec); tmp_ops.append(rec)
            else:
                ctl_list.append(rec); tmp_ctrl.append(rec)
        tmp_m_act.append(pd.DataFrame(act_list, columns=["m", "r1", "r2", "r3"]).groupby("m")["r1"].sum().reindex(meses).fillna(0.0))
        tmp_m_ctl.append(pd.DataFrame(ctl_list, columns=["m", "r1", "r2", "r3"]).groupby("m")["r1"].sum().reindex(meses).fillna(0.0))

        # IBS activo vs no-IBS
        v = (c - l) / (h - l)
        i_act, d = [], 0
        while d < len(fe):
            if not (np.isfinite(v[d]) and v[d] < 0.10 and np.isfinite(atr[d]) and atr[d] > 0):
                if np.isfinite(v[d]) and v[d] >= 0.10 and np.isfinite(atr[d]) and atr[d] > 0:
                    e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), d + IBS_TOPE)
                    if e < len(fe) and bid[e] == bid[d] and blq[e] == blq[d]:
                        r_b = (c[e] - c[d]) / atr[d]; f_b = (c[d] * 5e-4) / atr[d]
                        ibs_ctrl.append(r_b - f_b)
                d += 1; continue
            e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), d + IBS_TOPE)
            if e < len(fe) and bid[e] == bid[d] and blq[e] == blq[d]:
                r_b = (c[e] - c[d]) / atr[d]; f_b = (c[d] * 5e-4) / atr[d]
                rec = (int(fe[d]) // 100, r_b - f_b, r_b - 2 * f_b, r_b - 3 * f_b)
                i_act.append(rec); ibs_ops.append(rec); d = e + 1
            else:
                d += 1
        ibs_m_act.append(pd.DataFrame(i_act, columns=["m", "r1", "r2", "r3"]).groupby("m")["r1"].sum().reindex(meses).fillna(0.0))

    return {
        "tmp_ops": tmp_ops, "tmp_ctrl": tmp_ctrl,
        "tmp_m_act": pd.concat(tmp_m_act, axis=1).mean(axis=1).sort_index(),
        "tmp_m_ctl": pd.concat(tmp_m_ctl, axis=1).mean(axis=1).sort_index(),
        "ibs_ops": ibs_ops, "ibs_ctrl": ibs_ctrl,
        "ibs_m_act": pd.concat(ibs_m_act, axis=1).mean(axis=1).sort_index(),
    }


def _datos_intl4_desc_rep() -> dict[str, Any]:
    specs = [
        ("DEUIDXEUR", "Europe/Berlin", 9 * 60, 17 * 60 + 30, 320),
        ("FRAIDXEUR", "Europe/Paris", 9 * 60, 17 * 60 + 30, 320),
        ("JPNIDXJPY", "Asia/Tokyo", 9 * 60, 15 * 60, 220),
        ("AUSIDXAUD", "Australia/Sydney", 10 * 60, 16 * 60, 220),
    ]
    tmp_ops, tmp_ctrl, m_act, m_ctl, m_act_2x, m_act_3x = [], [], [], [], [], []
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
        vf = M.groupby("f")["c"].count(); vf = vf[vf >= mv].index; M = M[M["f"].isin(vf)]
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
        dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
        grupos: dict[dt.date, list[int]] = {}
        for i, d_i in enumerate(dts):
            grupos.setdefault(d_i - dt.timedelta(days=d_i.weekday()), []).append(i)
        al, cl = [], []
        for lunes, ii in sorted(grupos.items()):
            a, b = ii[0], ii[-1]
            if a >= b or bid[b] != bid[a] or blq[b] != blq[a] or not (np.isfinite(atr[a]) and atr[a] > 0): continue
            if dts[a].weekday() > 1 or dts[b].weekday() < 3: continue
            rb = (c[b] - o_s[a]) / atr[a]; fb = sp[a] / atr[a]
            qm = (lunes.month - 1) // 3 * 3
            fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
            rec = (int(fe[a]) // 100, rb - fb, rb - 2 * fb, rb - 3 * fb)
            if 10 <= (lunes - fin).days <= 45:
                al.append(rec); tmp_ops.append(rec)
            else:
                cl.append(rec); tmp_ctrl.append(rec)
        df_al = pd.DataFrame(al, columns=["m", "r1", "r2", "r3"])
        m_act.append(df_al.groupby("m")["r1"].sum().reindex(meses).fillna(0.0))
        m_act_2x.append(df_al.groupby("m")["r2"].sum().reindex(meses).fillna(0.0))
        m_act_3x.append(df_al.groupby("m")["r3"].sum().reindex(meses).fillna(0.0))
        m_ctl.append(pd.DataFrame(cl, columns=["m", "r1", "r2", "r3"]).groupby("m")["r1"].sum().reindex(meses).fillna(0.0))

    return {
        "ops": tmp_ops, "ctrl": tmp_ctrl,
        "m_act": pd.concat(m_act, axis=1).mean(axis=1).sort_index(),
        "m_act_2x": pd.concat(m_act_2x, axis=1).mean(axis=1).sort_index(),
        "m_act_3x": pd.concat(m_act_3x, axis=1).mean(axis=1).sort_index(),
        "m_ctl": pd.concat(m_ctl, axis=1).mean(axis=1).sort_index(),
    }


def _vida_ventaja_de_ops(ops: list[tuple[int, float, float, float]]) -> dict[str, Any]:
    df = pd.DataFrame(ops, columns=["m", "r1", "r2", "r3"])
    meses = sorted(df["m"].unique())
    idx_map = {m: i for i, m in enumerate(meses)}
    m_idx = np.array([idx_map[m] for m in df["m"]], dtype=np.int64)
    suma, n = VV.mensual(df["r1"].to_numpy(float), m_idx, len(meses))
    fit = VV.ajustar([(suma, n)])
    return {
        "n_ops": int(fit["n_ops"]),
        "n_meses_ops": int(fit["n_meses_con_ops"]),
        "rho": fit["rho"],
        "tau": fit["tau"],
        "lr_tau0": round(fit["lr_tau0"], 2),
        "vida_media_m": round(fit["vida_media_meses"], 1) if fit["vida_media_meses"] else None,
        "ic_tau": fit["ic_tau"],
    }


def _nulo_circular_p(m: np.ndarray, reps: int = 2000, bloque: int = 3) -> float:
    n = len(m)
    obs = float(m.mean() / m.std(ddof=1) * math.sqrt(12.0))
    rng = np.random.default_rng(SEED)
    cnt = 0
    centered = m - m.mean()
    for _ in range(reps):
        idx = []
        i = int(rng.integers(n))
        while len(idx) < n:
            idx.append(i)
            i = int(rng.integers(n)) if rng.random() < 1.0 / bloque else (i + 1) % n
        x = centered[idx]
        sd = float(x.std(ddof=1))
        sh = float(x.mean() / sd * math.sqrt(12.0)) if sd > 1e-12 else 0.0
        if sh >= obs:
            cnt += 1
    return float(cnt / reps)


def _neff(corr: np.ndarray) -> float:
    vals = np.linalg.eigvalsh(corr)
    vals = np.maximum(vals, 0.0)
    return float((vals.sum() ** 2) / (vals ** 2).sum()) if (vals ** 2).sum() > 0 else 1.0


def main() -> None:
    t0 = time.perf_counter()
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    SCRATCH_JSON.parent.mkdir(parents=True, exist_ok=True)

    us_pre = _datos_us4(True, ())
    us_dr = _datos_us4(False, ("DESC", "REP"))
    intl_dr = _datos_intl4_desc_rep()

    # Series PRIMAS_CANASTA (DESC+REP y HOLDOUT A5)
    df_pr = PHA6.series_diarias("razon")
    blq_pr = PHA6.bloques(df_pr.index)
    pr_dr_m = PHA6.mensual(df_pr, np.isin(blq_pr, ("DESC", "REP")))
    pr_dr_s = PHA6.canasta(pr_dr_m)
    pr_dr_s.index = pd.Index([int(str(x).replace("-", "")) for x in pr_dr_s.index])

    pr_ho_df = pd.read_csv(SER_PRIMAS_HO, index_col=0)
    pr_ho_s = pr_ho_df.mean(axis=1)
    pr_ho_s.index = pd.Index([int(str(x).replace("-", "")) for x in pr_ho_s.index])

    # Cripto + IBS HO + INTL HO
    cr = pd.read_csv(SER_CRIPTO)
    cr["mes"] = cr["dt"].str.slice(0, 7).str.replace("-", "").astype(int)
    cr_dr = cr[cr["bloque"].isin(["DESC", "REP"])].groupby("mes")["combo_50_50_binance_taker"].sum().sort_index()
    cr_ho = cr[cr["bloque"] == "HOLDOUT"].groupby("mes")["combo_50_50_binance_taker"].sum().sort_index()

    ho_ibs = pd.read_csv(OPS_IBS_HO)
    ibs_ho_s = ho_ibs[ho_ibs["mercado"].isin(["YM", "RTY"])].groupby("mes")["R"].sum()
    ho_intl = pd.read_csv(OPS_INTL_HO)
    tmp_ho_intl = ho_intl[ho_intl["regla"] == "TEMPORADA"]
    intl_ho_s = pd.concat([
        tmp_ho_intl[tmp_ho_intl["mercado"] == m].groupby(tmp_ho_intl["entrada"] // 100)["R"].sum()
        for m in ("DEUIDXEUR", "FRAIDXEUR", "JPNIDXJPY", "AUSIDXAUD")
    ], axis=1).fillna(0.0).mean(axis=1).sort_index()

    # 1. Alfa vs Beta pasivo (LECTURA-A1)
    alpha_rows = []
    for lbl, ops, ctl, m_act, m_ctl in [
        ("TEMPORADA_US4 (1990-2005)", us_pre["tmp_ops"], us_pre["tmp_ctrl"], us_pre["tmp_m_act"], us_pre["tmp_m_ctl"]),
        ("TEMPORADA_US4 (DESC+REP)", us_dr["tmp_ops"], us_dr["tmp_ctrl"], us_dr["tmp_m_act"], us_dr["tmp_m_ctl"]),
        ("TEMPORADA_INTL4 (M1 DR)", intl_dr["ops"], intl_dr["ctrl"], intl_dr["m_act"], intl_dr["m_ctl"]),
    ]:
        r_a = np.mean([x[1] for x in ops])
        r_c = np.mean([x[1] for x in ctl])
        r_2x = np.mean([x[2] for x in ops])
        r_3x = np.mean([x[3] for x in ops])
        n_a, n_c = len(ops), len(ctl)
        share = n_a / (n_a + n_c)
        # Misma exposicion por mes (pasivo escalado por share en meses)
        sh_a = _sharpe(m_act.to_numpy())
        sh_c = _sharpe(m_ctl.to_numpy())
        sh_ls = _sharpe((m_act - (share / (1.0 - share)) * m_ctl).to_numpy())
        # Placebo circular vs nulo
        p_null = _nulo_circular_p(m_act.to_numpy())
        alpha_rows.append({
            "estrategia": lbl, "share_pct": round(share * 100, 1),
            "r_act": round(r_a, 3), "r_ctl": round(r_c, 3), "spread_ls_op": round(r_a - r_c, 3),
            "r_2x": round(r_2x, 3), "r_3x": round(r_3x, 3),
            "sh_act": round(sh_a, 2), "sh_ctl": round(sh_c, 2), "sh_ls": round(sh_ls, 2), "p_null": p_null,
        })

    # IBS US4 (DESC+REP) vs placebo momento
    ibs_r = np.mean([x[1] for x in us_dr["ibs_ops"]])
    ibs_c = np.mean(us_dr["ibs_ctrl"])
    alpha_rows.append({
        "estrategia": "IBS_US4 (DESC+REP)", "share_pct": round(len(us_dr["ibs_ops"]) / (len(us_dr["ibs_ops"]) + len(us_dr["ibs_ctrl"])) * 100, 1),
        "r_act": round(ibs_r, 3), "r_ctl": round(ibs_c, 3), "spread_ls_op": round(ibs_r - ibs_c, 3),
        "r_2x": round(np.mean([x[2] for x in us_dr["ibs_ops"]]), 3),
        "r_3x": round(np.mean([x[3] for x in us_dr["ibs_ops"]]), 3),
        "sh_act": round(_sharpe(us_dr["ibs_m_act"].to_numpy()), 2), "sh_ctl": float("nan"),
        "sh_ls": float("nan"), "p_null": _nulo_circular_p(us_dr["ibs_m_act"].to_numpy()),
    })

    # 2. Concentracion / Episodios
    episodios_rows = {
        "TEMPORADA_US4 (DR)": _stress_episodios(us_dr["tmp_m_act"]),
        "TEMPORADA_INTL4 (DR)": _stress_episodios(intl_dr["m_act"]),
        "TEMPORADA_INTL4 (HO 33m)": _stress_episodios(intl_ho_s),
        "IBS_US4 (DR)": _stress_episodios(us_dr["ibs_m_act"]),
        "IBS_YM+RTY (HO 63m)": _stress_episodios(ibs_ho_s.reindex(sorted(ibs_ho_s.index)).fillna(0.0)),
        "PRIMAS_CANASTA (DR)": _stress_episodios(pr_dr_s),
        "PRIMAS_CANASTA (HO 48m)": _stress_episodios(pr_ho_s),
        "CRIPTO_COMBO (DR 51m)": _stress_episodios(cr_dr),
        "CRIPTO_COMBO (HO 18m)": _stress_episodios(cr_ho),
    }

    # 3. Vida de ventaja (Kalman AR1)
    vida_rows = {
        "TEMPORADA_US4 (1990-2026)": _vida_ventaja_de_ops(us_pre["tmp_ops"] + us_dr["tmp_ops"]),
        "TEMPORADA_INTL4 (M1 DR)": _vida_ventaja_de_ops(intl_dr["ops"]),
        "IBS_US4 (1990-2026)": _vida_ventaja_de_ops(us_pre["ibs_ops"] + us_dr["ibs_ops"]),
        "IBS_US4 (2006-2026 DR)": _vida_ventaja_de_ops(us_dr["ibs_ops"]),
    }

    # 4. Matriz correlacion normal y cola izquierda (15% peores meses de renta variable US) en DESC+REP comun (51m)
    m_51 = sorted(set(us_dr["ibs_m_act"].index) & set(us_dr["tmp_m_act"].index) & set(intl_dr["m_act"].index) & set(cr_dr.index) & set(pr_dr_s.index))
    df_5p = pd.DataFrame({
        "IBS_US": us_dr["ibs_m_act"].reindex(m_51).fillna(0.0),
        "TEMP_US": us_dr["tmp_m_act"].reindex(m_51).fillna(0.0),
        "TEMP_INTL4": intl_dr["m_act"].reindex(m_51).fillna(0.0),
        "CRIPTO": cr_dr.reindex(m_51).fillna(0.0),
        "PRIMAS_5": pr_dr_s.reindex(m_51).fillna(0.0),
    })
    corr_norm = df_5p.corr()
    # Peor 15% de meses de benchmark equity US pasivo (= mezcla semanas TEMP_US + CTL_US)
    eq_us = (us_dr["tmp_m_act"] + us_dr["tmp_m_ctl"]).reindex(m_51).fillna(0.0)
    q15 = float(np.quantile(eq_us, 0.20))   # ~10 peores meses en 51m
    tail_mask = eq_us <= q15
    corr_tail = df_5p.loc[tail_mask].corr()
    neff_5 = _neff(corr_norm.to_numpy())
    neff_4 = _neff(corr_norm.iloc[:4, :4].to_numpy())

    # Estandarizada 5 pilares
    Z5 = pd.DataFrame({c: df_5p[c] / df_5p[c].std(ddof=1) for c in df_5p.columns})
    sh_5p = _sharpe(Z5.mean(axis=1).to_numpy())
    sh_4p = _sharpe(Z5.iloc[:, :4].mean(axis=1).to_numpy())

    # Exportar JSON para graficos
    SCRATCH_JSON.write_text(json.dumps({
        "alpha": alpha_rows,
        "episodios": episodios_rows,
        "vida": vida_rows,
        "corr_norm": corr_norm.round(3).to_dict(),
        "corr_tail": corr_tail.round(3).to_dict(),
        "neff_4": round(neff_4, 2), "neff_5": round(neff_5, 2),
        "sh_4p_dr51": round(sh_4p, 3), "sh_5p_dr51": round(sh_5p, 3),
    }, indent=2), encoding="utf-8")

    # Escribir informe
    elapsed = time.perf_counter() - t0
    L = [
        "# Auditoría Forense de EdgeLab sobre los Pilares Validados",
        "",
        f"Estado: AUDITORÍA METODOLÓGICA (herramientas `lectura_dos_preguntas`, `vida_ventaja`, `diagnostico_grilla`, nulo circular, cola izquierda 20% y `N_eff`; `TERMINAL >= 2026-10-01` sellado). Tiempo: `{elapsed:.1f}s`.",
        "",
        "## 1. Descomposición Alfa de Timing vs Beta Pasivo y Stress de Costos (`2x / 3x`)",
        "",
        "| Estrategia | % tiempo activo | `R/op` activo | `R/op` fuera regla | **Spread Timing (`act - ctl`)** | `R 2x` | `R 3x` | `Sh act` | `Sh ctl` | `Sh Long-Short` | `p_nulo` |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for a in alpha_rows:
        shc = f"{a['sh_ctl']:.2f}" if np.isfinite(a["sh_ctl"]) else "—"
        shl = f"{a['sh_ls']:.2f}" if np.isfinite(a["sh_ls"]) else "—"
        L.append(
            f"| **{a['estrategia']}** | {a['share_pct']:.1f}% | {a['r_act']:+.3f} | {a['r_ctl']:+.3f} | **{a['spread_ls_op']:+.3f}** | "
            f"{a['r_2x']:+.3f} | {a['r_3x']:+.3f} | {a['sh_act']:.2f} | {shc} | {shl} | {a['p_null']:.4f} |"
        )

    L += [
        "",
        "## 2. Stress de Episodios y Dependencia de Regímenes (`ex Top-3` y `ex 2020/2025/2026`)",
        "",
        "| Pilar / Ventana | `meses` | `Sharpe Base` | `ex Top-3 meses` | `ex Bot-3 meses` | `ex 2020/25/26` (`m`) |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for k, ep in episodios_rows.items():
        exy = f"{ep['sh_ex_20_25_26']:.2f} ({ep['n_ex_20_25_26']})" if np.isfinite(ep["sh_ex_20_25_26"]) else "n/a (<6m)"
        L.append(f"| **{k}** | {ep['n_meses']} | **{ep['sh_base']:.2f}** | {ep['sh_ex_top3']:.2f} | {ep['sh_ex_bot3']:.2f} | {exy} |")

    L += [
        "",
        "## 3. Modelo de Espacio de Estados (`vida_ventaja` Kalman AR(1))",
        "",
        "| Serie analizada | `n_ops` (`meses con ops`) | `rho` | `tau` | `LR (tau=0)` | Vida media (`meses`) | `IC 95% tau` |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for k, v in vida_rows.items():
        L.append(f"| **{k}** | {v['n_ops']} ({v['n_meses_ops']}) | {v['rho']:.2f} | {v['tau']:.2f} | {v['lr_tau0']:.2f} | {v['vida_media_m'] or 'estática (τ=0)'} | `{v['ic_tau']}` |")

    L += [
        "",
        f"## 4. Correlación Normal vs Cola Izquierda (peor 20% equity US) y `N_eff` (`51m DESC+REP` común)",
        f"- **Diversificación efectiva:** 4 pilares `N_eff = {neff_4:.2f}` (`Sh = {sh_4p:.2f}`); al sumar **`PRIMAS_CANASTA` (`5` pilares)** pasa a **`N_eff = {neff_5:.2f}` (`Sh = {sh_5p:.2f}`)**.",
        "",
        "| Pilar | `IBS_US` | `TEMP_US` | `TEMP_INTL4` | `CRIPTO` | `PRIMAS_5` |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for c in df_5p.columns:
        vals_str = " | ".join(f"{corr_norm.loc[c, c2]:+.2f} / {corr_tail.loc[c, c2]:+.2f}" for c2 in df_5p.columns)
        L.append(f"| **{c}** (`norm / cola20%`) | {vals_str} |")

    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_MD} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
