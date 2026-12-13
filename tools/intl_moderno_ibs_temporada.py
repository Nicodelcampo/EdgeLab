#!/usr/bin/env python3
"""Transferencia internacional moderna (`2006–2026-09`, sólo `DESC + REP` de A5) de `IBS` y `TEMPORADA_RESULTADOS`.

Pre-registro: `docs/research/internacional_moderno_ibs_temporada_20261212/PREREGISTRO.md`.
Gobernanza: sólo evalúa meses `DESC` y `REP` de `edgelab.holdout.a5_bloque` (nunca `HOLDOUT`, `EMBARGO` ni `TERMINAL`).
Incluye contraste de spread real (`ask - bid`) en `E:\\dukascopy_parquet_dev\\DEUIDXEUR\\DEUIDXEUR_m1.parquet` (`DESC` + `REP`).
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
import urllib.request
from pathlib import Path
from statistics import NormalDist
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pyarrow.dataset as pds

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.research import diagnostico_grilla as DG  # noqa: E402

CACHE_DIR = Path(r"E:\DatosNT8\intl_moderno_diario")
DEUIDX_PARQUET = Path(r"E:\dukascopy_parquet_dev\DEUIDXEUR\DEUIDXEUR_m1.parquet")
OUT_DIR = ROOT / "docs" / "research" / "internacional_moderno_ibs_temporada_20261212"

IBS_TOPE = 10
BPS_BASE = 8e-4
BPS_ADV = 16e-4
REPS_BOOT = 10000
REPS_PLACEBO = 400
SEED = 20261212
RNG = np.random.default_rng(SEED)
NORM = NormalDist()

INDICES: list[tuple[str, str]] = [
    ("^GDAXI", "DAX"),
    ("^FCHI", "CAC40"),
    ("^FTSE", "FTSE100"),
    ("^N225", "Nikkei225"),
    ("^HSI", "HangSeng"),
    ("^AXJO", "ASX200"),
]


def _bh(ps: list[float], q: float = 0.10) -> tuple[list[bool], list[float]]:
    k = len(ps)
    p = np.clip(np.asarray(ps, dtype=float), 0.0, 1.0)
    ord_i = np.argsort(p, kind="mergesort")
    p_ord = p[ord_i]
    ranks = np.arange(1, k + 1, dtype=float)
    q_ord = np.minimum.accumulate(np.clip((k * p_ord) / ranks, 0.0, 1.0)[::-1])[::-1]
    q_vals = np.empty_like(q_ord)
    q_vals[ord_i] = q_ord
    return (q_vals <= q).tolist(), q_vals.tolist()


def _boot_p(m: np.ndarray, reps: int = REPS_BOOT, seed: int = SEED) -> float:
    m = np.asarray(m, dtype=float)
    if len(m) < 3 or np.std(m, ddof=1) == 0.0:
        return 1.0
    rng = np.random.default_rng(seed)
    b = rng.choice(m - m.mean(), size=(int(reps), len(m))).mean(1)
    return float((b >= m.mean()).mean())


def _sharpe_ic90(m: np.ndarray, reps: int = 2000, bloque: int = 3, seed: int = SEED) -> tuple[float, list[float]]:
    m = np.asarray(m, dtype=float)
    n = len(m)
    if n < 3 or m.std(ddof=1) == 0.0:
        return 0.0, [0.0, 0.0]
    rng = np.random.default_rng(seed)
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


def _stouffer(ps: list[float]) -> float:
    valid = [min(max(float(p), 1e-6), 1.0 - 1e-6) for p in ps if np.isfinite(p)]
    if not valid:
        return 1.0
    zs = [NORM.inv_cdf(1.0 - p) for p in valid]
    return float(1.0 - NORM.cdf(sum(zs) / math.sqrt(len(zs))))


def _cargar_yahoo(ticker: str, nombre: str) -> pd.DataFrame:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache = CACHE_DIR / f"{nombre}.parquet"
    if cache.exists():
        df = pd.read_parquet(cache)
    else:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?period1=1136073600&period2=1790812800&interval=1d"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode("utf-8"))["chart"]["result"][0]
        tz = ZoneInfo(res.get("meta", {}).get("exchangeTimezoneName") or "UTC")
        q = res["indicators"]["quote"][0]
        rows = []
        for t, o, h, l, c in zip(res["timestamp"], q["open"], q["high"], q["low"], q["close"]):
            f_int = int(dt.datetime.fromtimestamp(int(t), tz=tz).date().strftime("%Y%m%d"))
            if not holdout.es_holdout_trade_date(f_int):
                rows.append((f_int, o, h, l, c))
        df = pd.DataFrame(rows, columns=["fecha", "o", "h", "l", "c"])
        df = df.drop_duplicates(subset=["fecha"], keep="last").sort_values("fecha").reset_index(drop=True)
        df.to_parquet(cache, index=False)

    if len(df) and any(holdout.es_holdout_trade_date(int(f)) for f in df["fecha"].unique()):
        raise ValueError(f"{nombre}: contiene fechas TERMINAL >= {holdout.HOLDOUT_PRIMERA_SESION}")

    for col in ("o", "h", "l", "c"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    ok = (
        np.isfinite(df["o"]) & np.isfinite(df["h"]) & np.isfinite(df["l"]) & np.isfinite(df["c"])
        & (df["o"] > 0.0) & (df["c"] > 0.0) & (df["l"] > 0.0) & (df["h"] > df["l"])
    )
    df = df[ok].sort_values("fecha").reset_index(drop=True)
    h, l, c = df["h"].to_numpy(float), df["l"].to_numpy(float), df["c"].to_numpy(float)
    cp = np.r_[np.nan, c[:-1]]
    tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    df["atr"] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    # Asignar bloque A5 por fecha y exigir mismo bloque en entrada y salida
    u_fe = df["fecha"].unique()
    bmap = {int(f): holdout.a5_bloque(int(f)) for f in u_fe}
    df["blq"] = [bmap[int(f)] for f in df["fecha"]]
    return df[df["blq"].isin(["DESC", "REP"])].reset_index(drop=True)


def _semana(f: int) -> dt.date:
    d = dt.date(f // 10000, f // 100 % 100, f % 100)
    return d - dt.timedelta(days=d.weekday())


def _dias_desde_trimestre(lunes: dt.date) -> int:
    qm = (lunes.month - 1) // 3 * 3
    fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
    return (lunes - fin).days


def _bloques_contiguos(fe: np.ndarray, blq: np.ndarray) -> np.ndarray:
    dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
    bid = np.zeros(len(fe), dtype=np.int64)
    for i in range(1, len(fe)):
        bid[i] = bid[i - 1] + (1 if (blq[i] != blq[i - 1] or (dts[i] - dts[i - 1]).days > 5) else 0)
    return bid


def _stats_ops(ops: list[dict], meses: list[int], extra: dict[str, Any]) -> dict[str, Any]:
    if len(ops) < 8:
        return {"n": len(ops), "meses": len(meses), "ops_mes": 0.0, "R_bruto": float("nan"), "R": float("nan"),
                "R_adverso": float("nan"), "R_mes": 0.0, "t": 0.0, "p_boot": 1.0, "sharpe": 0.0, "ic90": [0.0, 0.0],
                "pct_pos": 0.0, "mdd_r": 0.0, "mes_serie": pd.Series(0.0, index=meses), **extra}
    df_ops = pd.DataFrame(ops)
    mes_s = df_ops.groupby(df_ops["entrada"] // 100)["R"].sum().reindex(meses).fillna(0.0)
    m_arr = mes_s.to_numpy(float)
    sh, ic90 = _sharpe_ic90(m_arr)
    sd_m = float(m_arr.std(ddof=1)) if len(m_arr) > 1 else 0.0
    t_m = float(m_arr.mean() / (sd_m / math.sqrt(len(m_arr)))) if sd_m > 1e-12 else 0.0
    return {
        "n": int(len(df_ops)),
        "meses": int(len(meses)),
        "ops_mes": float(len(df_ops) / max(len(meses), 1)),
        "R_bruto": float(df_ops["R_bruto"].mean()),
        "R": float(df_ops["R"].mean()),
        "R_adverso": float(df_ops["R_adverso"].mean()),
        "R_mes": float(m_arr.mean()),
        "t": t_m,
        "p_boot": _boot_p(m_arr),
        "sharpe": sh,
        "ic90": ic90,
        "pct_pos": float((m_arr > 0.0).mean()),
        "mdd_r": _mdd_r(m_arr),
        "mes_serie": mes_s,
        "episodios": DG.episodios(df_ops[["R", "mes"]].copy(), valor="R", mes="mes")["linea"],
        **extra,
    }


def _eval_ibs(df: pd.DataFrame, nombre: str, bps_b: float = BPS_BASE, bps_a: float = BPS_ADV) -> dict[str, Any]:
    fe = df["fecha"].to_numpy(np.int64)
    blq = df["blq"].to_numpy(str)
    bid = _bloques_contiguos(fe, blq)
    h, l, c, atr = df["h"].to_numpy(float), df["l"].to_numpy(float), df["c"].to_numpy(float), df["atr"].to_numpy(float)
    sp = df["spread"].to_numpy(float) if "spread" in df.columns else None
    v = (c - l) / (h - l)

    ops = []
    d = 0
    while d < len(fe):
        if not (np.isfinite(v[d]) and v[d] < 0.10 and np.isfinite(atr[d]) and atr[d] > 0):
            d += 1
            continue
        e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), d + IBS_TOPE)
        if e < len(fe) and bid[e] == bid[d] and blq[e] == blq[d]:
            bruto = (c[e] - c[d]) / atr[d]
            fb = (sp[d] / atr[d]) if sp is not None else (c[d] * bps_b / atr[d])
            fa = (2.0 * sp[d] / atr[d]) if sp is not None else (c[d] * bps_a / atr[d])
            ops.append({"blq": str(blq[d]), "entrada": int(fe[d]), "mes": str(int(fe[d]) // 100),
                        "R_bruto": bruto, "R": bruto - fb, "R_adverso": bruto - fa})
            d = e + 1
        else:
            d += 1

    # Placebo momento (IBS >= 0.10 en DESC+REP)
    vals_c = []
    for i in range(len(fe) - 1):
        if np.isfinite(v[i]) and v[i] >= 0.10 and np.isfinite(atr[i]) and atr[i] > 0:
            e = next((j for j in range(i + 1, min(i + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), i + IBS_TOPE)
            if e < len(fe) and bid[e] == bid[i]:
                fb = (sp[i] / atr[i]) if sp is not None else (c[i] * bps_b / atr[i])
                vals_c.append(((c[e] - c[i]) / atr[i]) - fb)
    pm_med, p_pm = float("nan"), float("nan")
    if len(ops) >= 10 and len(vals_c) >= len(ops):
        arr_c = np.asarray(vals_c, dtype=float)
        obs = float(np.mean([x["R"] for x in ops]))
        sims = np.array([RNG.choice(arr_c, size=len(ops), replace=False).mean() for _ in range(REPS_PLACEBO)])
        pm_med, p_pm = float(sims.mean()), float((sims >= obs).mean())

    out = {"celda": f"IBS__{nombre}", "regla": "IBS", "mercado": nombre}
    for sub_k, bset in [("DESC", {"DESC"}), ("REP", {"REP"}), ("DR", {"DESC", "REP"})]:
        meses = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] in bset and np.isfinite(atr[i])})
        sub_ops = [x for x in ops if x["blq"] in bset]
        out[sub_k] = _stats_ops(sub_ops, meses, {"placebo_med": pm_med, "p_placebo": p_pm})
    return out


def _eval_temporada(df: pd.DataFrame, nombre: str, bps_b: float = BPS_BASE, bps_a: float = BPS_ADV) -> dict[str, Any]:
    fe = df["fecha"].to_numpy(np.int64)
    blq = df["blq"].to_numpy(str)
    bid = _bloques_contiguos(fe, blq)
    o, c, atr = df["o"].to_numpy(float), df["c"].to_numpy(float), df["atr"].to_numpy(float)
    sp = df["spread"].to_numpy(float) if "spread" in df.columns else None

    grupos: dict[dt.date, list[int]] = {}
    for i, f in enumerate(fe):
        grupos.setdefault(_semana(int(f)), []).append(i)

    trat, ctrl = [], []
    for lunes, ii in sorted(grupos.items()):
        a, b = ii[0], ii[-1]
        if a >= b or bid[b] != bid[a] or blq[b] != blq[a] or not (np.isfinite(atr[a]) and atr[a] > 0):
            continue
        fa, fb_dt = int(fe[a]), int(fe[b])
        da = dt.date(fa // 10000, fa // 100 % 100, fa % 100)
        db = dt.date(fb_dt // 10000, fb_dt // 100 % 100, fb_dt % 100)
        if da.weekday() > 1 or db.weekday() < 3:
            continue
        bruto = (c[b] - o[a]) / atr[a]
        f_b = (sp[a] / atr[a]) if sp is not None else (o[a] * bps_b / atr[a])
        f_a = (2.0 * sp[a] / atr[a]) if sp is not None else (o[a] * bps_a / atr[a])
        rec = {"blq": str(blq[a]), "entrada": fa, "mes": str(fa // 100),
               "R_bruto": bruto, "R": bruto - f_b, "R_adverso": bruto - f_a}
        (trat if 10 <= _dias_desde_trimestre(lunes) <= 45 else ctrl).append(rec)

    out = {"celda": f"TEMPORADA__{nombre}", "regla": "TEMPORADA", "mercado": nombre}
    for sub_k, bset in [("DESC", {"DESC"}), ("REP", {"REP"}), ("DR", {"DESC", "REP"})]:
        meses = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] in bset and np.isfinite(atr[i])})
        st = [x for x in trat if x["blq"] in bset]
        sc = [x for x in ctrl if x["blq"] in bset]
        cr = float(np.mean([x["R"] for x in sc])) if sc else float("nan")
        tr_r = float(np.mean([x["R"] for x in st])) if st else float("nan")
        exc = tr_r - cr if (np.isfinite(tr_r) and np.isfinite(cr)) else float("nan")
        p_perm = float("nan")
        if len(st) >= 8 and len(sc) >= 8:
            pool = np.array([x["R"] for x in st] + [x["R"] for x in sc], dtype=float)
            nt = len(st)
            p_perm = float(sum(1 for _ in range(REPS_PLACEBO) if (lambda pm: pm[:nt].mean() - pm[nt:].mean())(RNG.permutation(pool)) >= exc) / REPS_PLACEBO)
        out[sub_k] = _stats_ops(st, meses, {"ctrl_r": cr, "exceso_ctrl": exc, "p_perm_ctrl": p_perm})
    return out


def _eval_deuidxeur_real() -> dict[str, Any] | None:
    if not DEUIDX_PARQUET.exists():
        return None
    # Cargar únicamente velas < HOLDOUT_APERTURA_UTC_NS y convertir a Europe/Berlin
    expr = pds.field("time_utc_ns") < holdout.HOLDOUT_APERTURA_UTC_NS
    cols = ["time_utc_ns", "bid_open", "bid_high", "bid_low", "bid_close", "ask_open", "ask_high", "ask_low", "ask_close"]
    D = pds.dataset(DEUIDX_PARQUET, format="parquet").to_table(filter=expr, columns=cols).to_pandas()
    t = pd.to_datetime(D["time_utc_ns"].to_numpy(np.int64), unit="ns", utc=True).tz_convert("Europe/Berlin").tz_localize(None)
    D["o"] = 0.5 * (D["bid_open"] + D["ask_open"])
    D["h"] = 0.5 * (D["bid_high"] + D["ask_high"])
    D["l"] = 0.5 * (D["bid_low"] + D["ask_low"])
    D["c"] = 0.5 * (D["bid_close"] + D["ask_close"])
    D["sp"] = D["ask_close"] - D["bid_close"]
    D.index = t
    D = D.sort_index()
    f_all = (D.index.year * 10000 + D.index.month * 100 + D.index.day).to_numpy(np.int64)
    m_all = (D.index.hour * 60 + D.index.minute).to_numpy(np.int64)
    u_f = np.unique(f_all)
    bmap = {int(f): holdout.a5_bloque(int(f)) for f in u_f if not holdout.es_holdout_trade_date(int(f))}
    keep = np.isin(f_all, [k for k, v in bmap.items() if v in ("DESC", "REP")]) & (m_all >= 9 * 60) & (m_all < 17 * 60 + 30)
    M = D.loc[keep, ["o", "h", "l", "c", "sp"]].copy()
    M["f"] = f_all[keep]
    M["m"] = m_all[keep]

    # Resumen por sesión Xetra (excluyendo días con < 350 velas)
    g = M.groupby("f")
    cnt = g["c"].count()
    valid_f = cnt[cnt >= 350].index
    M = M[M["f"].isin(valid_f)]
    g = M.groupby("f")
    S = pd.DataFrame({"fecha": valid_f.to_numpy(np.int64), "o": g["o"].first().to_numpy(float), "h": g["h"].max().to_numpy(float),
                       "l": g["l"].min().to_numpy(float), "c": g["c"].last().to_numpy(float)})
    M1725 = M[M["m"] <= 17 * 60 + 25].groupby("f")
    c1725 = M1725["c"].last().reindex(valid_f)
    sp1725 = M1725["sp"].last().reindex(valid_f)
    S["c"] = c1725.to_numpy(float)
    S["spread"] = sp1725.to_numpy(float)
    S = S.dropna().sort_values("fecha").reset_index(drop=True)
    h, l, c = S["h"].to_numpy(float), S["l"].to_numpy(float), S["c"].to_numpy(float)
    cp = np.r_[np.nan, c[:-1]]
    tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    S["atr"] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    S["blq"] = [bmap[int(f)] for f in S["fecha"]]

    ibs_dax = _eval_ibs(S, "DEUIDXEUR_M1_REAL")
    tmp_dax = _eval_temporada(S, "DEUIDXEUR_M1_REAL")
    sp_pts = S["spread"].to_numpy(float)
    sp_bps = (sp_pts / S["c"].to_numpy(float)) * 1e4
    return {
        "sp_pts_mediana": float(np.median(sp_pts)),
        "sp_pts_media": float(np.mean(sp_pts)),
        "sp_bps_mediana": float(np.median(sp_bps)),
        "sp_bps_media": float(np.mean(sp_bps)),
        "ibs": ibs_dax,
        "temporada": tmp_dax,
    }


def _canasta(res_list: list[dict[str, Any]], regla: str, sub_k: str) -> dict[str, Any]:
    sub = [r[sub_k] for r in res_list if r["regla"] == regla]
    df_m = pd.concat([x["mes_serie"] for x in sub], axis=1).fillna(0.0)
    m = df_m.mean(axis=1).to_numpy(float)
    sh, ic90 = _sharpe_ic90(m)
    sd = float(m.std(ddof=1)) if len(m) > 1 else 0.0
    t = float(m.mean() / (sd / math.sqrt(len(m)))) if sd > 1e-12 else 0.0
    return {
        "meses": int(len(m)),
        "n_ops": int(sum(x["n"] for x in sub)),
        "R_mes": float(m.mean()),
        "t": t,
        "p_boot": _boot_p(m),
        "sharpe": sh,
        "ic90": ic90,
        "pct_pos": float((m > 0.0).mean()),
        "mdd_r": _mdd_r(m),
        "stouffer_p": _stouffer([x["p_boot"] for x in sub]),
        "serie": pd.Series(m, index=df_m.index),
    }


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    datos = {nombre: _cargar_yahoo(ticker, nombre) for ticker, nombre in INDICES}

    resultados = []
    for _, nombre in INDICES:
        df = datos[nombre]
        resultados.append(_eval_ibs(df, nombre))
        resultados.append(_eval_temporada(df, nombre))

    pasa_bh, q_bh = _bh([r["DR"]["p_boot"] for r in resultados], q=0.10)
    for r, p_flag, qv in zip(resultados, pasa_bh, q_bh):
        r["DR"]["pasa_bh"] = bool(p_flag)
        r["DR"]["q_bh"] = float(qv)

    baskets = {}
    for regla in ("IBS", "TEMPORADA"):
        for sub_k in ("DESC", "REP", "DR"):
            baskets[f"{regla}_{sub_k}"] = _canasta(resultados, regla, sub_k)

    # Combo cartera Intl-6 en DESC, REP, DESC+REP
    combos = {}
    for sub_k in ("DESC", "REP", "DR"):
        al = pd.concat([baskets[f"IBS_{sub_k}"]["serie"], baskets[f"TEMPORADA_{sub_k}"]["serie"]], axis=1).dropna()
        mc = (0.5 * al.iloc[:, 0] + 0.5 * al.iloc[:, 1]).to_numpy(float)
        sh_c, ic_c = _sharpe_ic90(mc)
        combos[sub_k] = {
            "meses": int(len(mc)),
            "corr": float(al.iloc[:, 0].corr(al.iloc[:, 1])),
            "R_mes": float(mc.mean()),
            "sharpe": sh_c,
            "ic90": ic_c,
            "p_boot": _boot_p(mc),
            "pct_pos": float((mc > 0.0).mean()),
            "mdd_r": _mdd_r(mc),
        }

    dax_real = _eval_deuidxeur_real()
    elapsed = time.perf_counter() - t0

    lines = [
        "# Resultado Transferencia Internacional Moderna (`2006–2026-09`, `DESC + REP` de A5)",
        "",
        f"Estado: RESULTADO EF3 (`DESC` + `REP`, nunca `HOLDOUT` ni `TERMINAL >= 2026-10-01`). Pre-registro: `PREREGISTRO.md`. Tiempo: `{elapsed:.1f}s`.",
        "",
        "## 1. Canastas `Intl-6` (`^GDAXI`, `^FCHI`, `^FTSE`, `^N225`, `^HSI`, `^AXJO`)",
        "",
        "| Canasta | Tramo | `n_ops` (`meses`) | `R/mes` | `Sharpe` (`IC90`) | `t` | `p_boot` | `Stouffer p` | `% mes +` | `MDD (R)` |",
        "|---|---|---:|---:|---|---:|---:|---:|---:|---:|",
    ]
    for regla in ("IBS", "TEMPORADA"):
        for sub_k in ("DESC", "REP", "DR"):
            b = baskets[f"{regla}_{sub_k}"]
            lines.append(
                f"| **{regla}_Intl6** | {sub_k} | {b['n_ops']} ({b['meses']}) | {b['R_mes']:+.3f} | "
                f"**{b['sharpe']:.2f}** (`[{b['ic90'][0]:+.2f}, {b['ic90'][1]:+.2f}]`) | {b['t']:.2f} | "
                f"{b['p_boot']:.4f} | **{b['stouffer_p']:.4f}** | {b['pct_pos']*100:.0f}% | {b['mdd_r']:.2f} |"
            )

    lines += [
        "",
        "### Cartera `50% IBS + 50% TEMPORADA` en `Intl-6`",
        "",
        "| Tramo | `meses` | Corr mensual | `R/mes` | `Sharpe` (`IC90`) | `p_boot` | `% mes +` | `MDD (R)` |",
        "|---|---:|---:|---:|---|---:|---:|---:|",
    ]
    for sub_k, cb in combos.items():
        lines.append(
            f"| **{sub_k}** | {cb['meses']} | `{cb['corr']:+.2f}` | {cb['R_mes']:+.3f} | "
            f"**{cb['sharpe']:.2f}** (`[{cb['ic90'][0]:+.2f}, {cb['ic90'][1]:+.2f}]`) | {cb['p_boot']:.4f} | {cb['pct_pos']*100:.0f}% | {cb['mdd_r']:.2f} |"
        )

    lines += [
        "",
        "## 2. Celda por celda (`DESC`, `REP`, `DESC+REP` y BH `q = 0,10` sobre `12` pruebas)",
        "",
        "| Celda | `DESC R/op` (`n`) | `REP R/op` (`n`) | `DR n` (`m`) | Bruto `R` | Neto `R` | Adv `R` | `R/mes` | `Sharpe` (`IC90`) | `p` (`q_BH`) | Placebo / Exceso |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for r in resultados:
        d, rp, dr = r["DESC"], r["REP"], r["DR"]
        ex = (f"pm={dr['placebo_med']:+.3f} (p={dr['p_placebo']:.2f})"
              if r["regla"] == "IBS" else f"ctrl={dr['ctrl_r']:+.3f}, exc={dr['exceso_ctrl']:+.3f} (p={dr['p_perm_ctrl']:.2f})")
        bh_mark = " **BH**" if dr["pasa_bh"] else ""
        lines.append(
            f"| **{r['celda']}**{bh_mark} | {d['R']:+.3f} ({d['n']}) | {rp['R']:+.3f} ({rp['n']}) | {dr['n']} ({dr['meses']}) | "
            f"{dr['R_bruto']:+.3f} | **{dr['R']:+.3f}** | {dr['R_adverso']:+.3f} | {dr['R_mes']:+.3f} | "
            f"{dr['sharpe']:.2f} (`[{dr['ic90'][0]:+.2f}, {dr['ic90'][1]:+.2f}]`) | {dr['p_boot']:.4f} ({dr['q_bh']:.3f}) | {ex} |"
        )

    if dax_real is not None:
        lines += [
            "",
            "## 3. Contraste M1 real (`DEUIDXEUR_m1.parquet`, spread medido `ask - bid`, sólo `DESC + REP`)",
            "",
            f"- Spread medido al cierre Xetra (`17:25 Europe/Berlin`): mediana **{dax_real['sp_pts_mediana']:.2f} pts** (`{dax_real['sp_bps_mediana']:.2f} bps`), media **{dax_real['sp_pts_media']:.2f} pts** (`{dax_real['sp_bps_media']:.2f} bps`).",
        ]
        for label, obj in [("`IBS__DEUIDXEUR_M1`", dax_real["ibs"]), ("`TEMPORADA__DEUIDXEUR_M1`", dax_real["temporada"])]:
            dr = obj["DR"]
            lines.append(
                f"- {label}: `DESC` `{obj['DESC']['R']:+.3f} R (n={obj['DESC']['n']})`, `REP` `{obj['REP']['R']:+.3f} R (n={obj['REP']['n']})`, "
                f"`DESC+REP` `n={dr['n']}`, Neto **`{dr['R']:+.3f} R`**, Adv 2x `{dr['R_adverso']:+.3f} R`, `Sharpe={dr['sharpe']:.2f}` (`p={dr['p_boot']:.4f}`)."
            )

    all_ibs = [r["DR"] for r in resultados if r["regla"] == "IBS"]
    all_tmp = [r["DR"] for r in resultados if r["regla"] == "TEMPORADA"]
    lines += [
        "",
        f"Lectura en dos preguntas: En `Intl-6` (`2006–2026-09`), IBS da `{sum(x['R'] > 0 for x in all_ibs)}/6` positivos (`{sum(x['pasa_bh'] for x in all_ibs)}/6` BH, `Stouffer p={baskets['IBS_DR']['stouffer_p']:.4f}`); TEMPORADA_RESULTADOS da `{sum(x['R'] > 0 for x in all_tmp)}/6` positivos (`{sum(x['pasa_bh'] for x in all_tmp)}/6` BH, `Stouffer p={baskets['TEMPORADA_DR']['stouffer_p']:.4f}`).",
        f"Frecuencia: {sum(x['n'] for x in all_ibs)} ops IBS (`{sum(x['ops_mes'] for x in all_ibs):.1f} ops/mes` en Intl-6) y {sum(x['n'] for x in all_tmp)} ops TEMPORADA (`{sum(x['ops_mes'] for x in all_tmp):.1f} ops/mes` en Intl-6).",
        f"Episodios: {resultados[0]['DR'].get('episodios', 'n/a')} (DAX IBS).",
    ]
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_DIR / 'RESULTADO.md'} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
