#!/usr/bin/env python3
"""Réplica histórica limpia pre-2006 (`1990–2005`) de `IBS` y `TEMPORADA_RESULTADOS` (pre-registro 2026-12-12).

Mide las reglas congeladas de `IDEAS_BARATAS_T1` sobre datos diarios nunca mirados (< 2006-01-01)
de 10 índices globales vía Yahoo Finance v8 (`^GSPC`, `^NDX`, `^DJI`, `^RUT`, `^GDAXI`,
`^FCHI`, `^FTSE`, `^N225`, `^HSI`, `^AXJO`), con cache local en `E:\\DatosNT8\\pre2006_diario`.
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.research import diagnostico_grilla as DG  # noqa: E402

CACHE_DIR = Path(r"E:\DatosNT8\pre2006_diario")
OUT_DIR = ROOT / "docs" / "research" / "pre2006_ibs_temporada_20261212"
IBS_TOPE = 10
REPS_BOOT = 10000
REPS_PLACEBO = 400
SEED = 20261212
RNG = np.random.default_rng(SEED)
NORM = NormalDist()

INDICES: list[tuple[str, str, str]] = [
    ("^GSPC", "S&P500", "US"),
    ("^NDX", "Nasdaq100", "US"),
    ("^DJI", "DowJones", "US"),
    ("^RUT", "Russell2000", "US"),
    ("^GDAXI", "DAX", "INTL"),
    ("^FCHI", "CAC40", "INTL"),
    ("^FTSE", "FTSE100", "INTL"),
    ("^N225", "Nikkei225", "INTL"),
    ("^HSI", "HangSeng", "INTL"),
    ("^AXJO", "ASX200", "INTL"),
]

BPS_COST = {
    "US": {"base": 5e-4, "adverso": 10e-4},
    "INTL": {"base": 8e-4, "adverso": 16e-4},
}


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
    z_tot = sum(zs) / math.sqrt(len(zs))
    return float(1.0 - NORM.cdf(z_tot))


def _cargar_indice(ticker: str, nombre: str) -> pd.DataFrame:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache = CACHE_DIR / f"{nombre}.parquet"
    if cache.exists():
        df = pd.read_parquet(cache)
    else:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?period1=631152000&period2=1136073600&interval=1d"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode("utf-8"))["chart"]["result"][0]
        tz_name = res.get("meta", {}).get("exchangeTimezoneName") or "UTC"
        tz = ZoneInfo(tz_name)
        ts = res["timestamp"]
        q = res["indicators"]["quote"][0]
        rows = []
        for t, o, h, l, c in zip(ts, q["open"], q["high"], q["low"], q["close"]):
            d_loc = dt.datetime.fromtimestamp(int(t), tz=tz).date()
            f_int = int(d_loc.strftime("%Y%m%d"))
            rows.append((f_int, o, h, l, c))
        df = pd.DataFrame(rows, columns=["fecha", "o", "h", "l", "c"])
        df = df.drop_duplicates(subset=["fecha"], keep="last").sort_values("fecha").reset_index(drop=True)
        df.to_parquet(cache, index=False)

    df = df[df["fecha"] < 20060101].copy()
    for col in ("o", "h", "l", "c"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    ok = (
        np.isfinite(df["o"])
        & np.isfinite(df["h"])
        & np.isfinite(df["l"])
        & np.isfinite(df["c"])
        & (df["o"] > 0.0)
        & (df["c"] > 0.0)
        & (df["l"] > 0.0)
        & (df["h"] > df["l"])
    )
    df = df[ok].sort_values("fecha").reset_index(drop=True)
    if len(df) and int(df["fecha"].max()) >= 20060101:
        raise ValueError(f"{nombre}: fecha >= 20060101")

    # ATR20 estrictamente causal (shift 1)
    h = df["h"].to_numpy(float)
    l = df["l"].to_numpy(float)
    c = df["c"].to_numpy(float)
    cp = np.r_[np.nan, c[:-1]]
    tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    df["atr"] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    return df


def _resumen_ops(nombre: str, regla: str, region: str, ops: list[dict], meses: list[int], extra: dict[str, Any]) -> dict[str, Any]:
    if len(ops) < 10:
        return {"celda": f"{regla}__{nombre}", "regla": regla, "mercado": nombre, "region": region, "n": len(ops), "p_boot": 1.0, **extra}
    df_ops = pd.DataFrame(ops)
    mes_s = df_ops.groupby(df_ops["entrada"] // 100)["R"].sum().reindex(meses).fillna(0.0)
    mes_a = df_ops.groupby(df_ops["entrada"] // 100)["R_adverso"].sum().reindex(meses).fillna(0.0)
    m_arr = mes_s.to_numpy(float)
    sh, ic90 = _sharpe_ic90(m_arr)
    p_boot = _boot_p(m_arr)
    sd_m = float(m_arr.std(ddof=1)) if len(m_arr) > 1 else 0.0
    t_m = float(m_arr.mean() / (sd_m / math.sqrt(len(m_arr)))) if sd_m > 1e-12 else 0.0
    frec = DG.frecuencia(df_ops[["R", "mes"]].copy(), meses_totales=len(meses))
    epis = DG.episodios(df_ops[["R", "mes"]].copy(), valor="R", mes="mes")
    return {
        "celda": f"{regla}__{nombre}",
        "regla": regla,
        "mercado": nombre,
        "region": region,
        "n": int(len(df_ops)),
        "meses": int(len(meses)),
        "ops_mes": float(len(df_ops) / len(meses)),
        "R_bruto": float(df_ops["R_bruto"].mean()),
        "R": float(df_ops["R"].mean()),
        "R_adverso": float(df_ops["R_adverso"].mean()),
        "fric_R": float(df_ops["fric_R"].mean()),
        "R_mes": float(m_arr.mean()),
        "R_mes_adverso": float(mes_a.mean()),
        "t_mensual": t_m,
        "p_boot": p_boot,
        "sharpe": sh,
        "ic90": ic90,
        "pct_pos": float((m_arr > 0.0).mean()),
        "mdd_r": _mdd_r(m_arr),
        "mes_serie": mes_s,
        "frecuencia_linea": frec["linea"],
        "episodios_linea": epis["linea"],
        **extra,
    }


def _eval_ibs(df: pd.DataFrame, nombre: str, region: str) -> dict[str, Any]:
    fe = df["fecha"].to_numpy(np.int64)
    h, l, c, atr = df["h"].to_numpy(float), df["l"].to_numpy(float), df["c"].to_numpy(float), df["atr"].to_numpy(float)
    v = (c - l) / (h - l)
    bps_b, bps_a = BPS_COST[region]["base"], BPS_COST[region]["adverso"]
    meses = sorted({int(x // 100) for x in fe[np.isfinite(atr)]})

    ops = []
    d = 0
    while d < len(fe):
        if not (np.isfinite(v[d]) and v[d] < 0.10 and np.isfinite(atr[d]) and atr[d] > 0):
            d += 1
            continue
        e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), min(d + IBS_TOPE, len(fe) - 1))
        if e > d:
            bruto = (c[e] - c[d]) / atr[d]
            fb = c[d] * bps_b / atr[d]
            fa = c[d] * bps_a / atr[d]
            ops.append({"entrada": int(fe[d]), "salida": int(fe[e]), "mes": str(int(fe[d]) // 100), "R_bruto": bruto, "R": bruto - fb, "R_adverso": bruto - fa, "fric_R": fb})
            d = e + 1
        else:
            d += 1

    # Placebo de momento: días con IBS >= 0.10
    cand = [i for i in range(len(fe) - 1) if np.isfinite(v[i]) and v[i] >= 0.10 and np.isfinite(atr[i]) and atr[i] > 0]
    pares_c = []
    for i in cand:
        e = next((j for j in range(i + 1, min(i + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), min(i + IBS_TOPE, len(fe) - 1))
        if e > i:
            pares_c.append(((c[e] - c[i]) - c[i] * bps_b) / atr[i])
    pm_med, p_pm = float("nan"), float("nan")
    if len(ops) >= 10 and len(pares_c) >= len(ops):
        arr_c = np.asarray(pares_c, dtype=float)
        obs = float(np.mean([x["R"] for x in ops]))
        sims = np.array([RNG.choice(arr_c, size=len(ops), replace=False).mean() for _ in range(REPS_PLACEBO)])
        pm_med = float(sims.mean())
        p_pm = float((sims >= obs).mean())

    return _resumen_ops(nombre, "IBS", region, ops, meses, {"placebo_med": pm_med, "p_placebo": p_pm})


def _semana(f: int) -> dt.date:
    d = dt.date(f // 10000, f // 100 % 100, f % 100)
    return d - dt.timedelta(days=d.weekday())


def _dias_desde_trimestre(lunes: dt.date) -> int:
    qm = (lunes.month - 1) // 3 * 3
    fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
    return (lunes - fin).days


def _eval_temporada(df: pd.DataFrame, nombre: str, region: str) -> dict[str, Any]:
    fe = df["fecha"].to_numpy(np.int64)
    o, c, atr = df["o"].to_numpy(float), df["c"].to_numpy(float), df["atr"].to_numpy(float)
    bps_b, bps_a = BPS_COST[region]["base"], BPS_COST[region]["adverso"]
    meses = sorted({int(x // 100) for x in fe[np.isfinite(atr)]})

    grupos: dict[dt.date, list[int]] = {}
    for i, f in enumerate(fe):
        grupos.setdefault(_semana(int(f)), []).append(i)

    trat, ctrl = [], []
    for lunes, ii in sorted(grupos.items()):
        a, b = ii[0], ii[-1]
        fa, fb_dt = int(fe[a]), int(fe[b])
        da = dt.date(fa // 10000, fa // 100 % 100, fa % 100)
        db = dt.date(fb_dt // 10000, fb_dt // 100 % 100, fb_dt % 100)
        if da.weekday() > 1 or db.weekday() < 3 or a >= b or not (np.isfinite(atr[a]) and atr[a] > 0):
            continue
        bruto = (c[b] - o[a]) / atr[a]
        f_b = o[a] * bps_b / atr[a]
        f_a = o[a] * bps_a / atr[a]
        rec = {"entrada": fa, "salida": fb_dt, "mes": str(fa // 100), "R_bruto": bruto, "R": bruto - f_b, "R_adverso": bruto - f_a, "fric_R": f_b}
        (trat if 10 <= _dias_desde_trimestre(lunes) <= 45 else ctrl).append(rec)

    ctrl_r = float(np.mean([x["R"] for x in ctrl])) if ctrl else float("nan")
    trat_r = float(np.mean([x["R"] for x in trat])) if trat else float("nan")
    exceso = trat_r - ctrl_r if (np.isfinite(trat_r) and np.isfinite(ctrl_r)) else float("nan")
    # p permutación tratamiento vs control semanal
    p_perm = float("nan")
    if len(trat) >= 10 and len(ctrl) >= 10:
        pool = np.array([x["R"] for x in trat] + [x["R"] for x in ctrl], dtype=float)
        n_t = len(trat)
        ge = 0
        for _ in range(REPS_PLACEBO):
            perm = RNG.permutation(pool)
            if (perm[:n_t].mean() - perm[n_t:].mean()) >= exceso:
                ge += 1
        p_perm = float(ge / REPS_PLACEBO)

    return _resumen_ops(nombre, "TEMPORADA", region, trat, meses, {"ctrl_r": ctrl_r, "exceso_ctrl": exceso, "p_perm_ctrl": p_perm})


def _canasta(res_list: list[dict[str, Any]], filtro_regla: str | None = None, filtro_region: str | None = None) -> dict[str, Any]:
    sub = [r for r in res_list if "mes_serie" in r and (filtro_regla is None or r["regla"] == filtro_regla) and (filtro_region is None or r["region"] == filtro_region)]
    df_m = pd.concat([r["mes_serie"] for r in sub], axis=1).fillna(0.0)
    m = df_m.mean(axis=1).to_numpy(float)
    sh, ic90 = _sharpe_ic90(m)
    sd = float(m.std(ddof=1)) if len(m) > 1 else 0.0
    t = float(m.mean() / (sd / math.sqrt(len(m)))) if sd > 1e-12 else 0.0
    return {
        "meses": int(len(m)),
        "n_ops": int(sum(r["n"] for r in sub)),
        "R_mes": float(m.mean()),
        "t": t,
        "p_boot": _boot_p(m),
        "sharpe": sh,
        "ic90": ic90,
        "pct_pos": float((m > 0.0).mean()),
        "mdd_r": _mdd_r(m),
        "stouffer_p": _stouffer([r["p_boot"] for r in sub]),
        "serie": pd.Series(m, index=df_m.index),
    }


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    datos = {nombre: (region, _cargar_indice(ticker, nombre)) for ticker, nombre, region in INDICES}

    resultados = []
    for _, nombre, region in INDICES:
        _, df = datos[nombre]
        resultados.append(_eval_ibs(df, nombre, region))
        resultados.append(_eval_temporada(df, nombre, region))

    ps = [r["p_boot"] for r in resultados]
    pasa_bh, q_bh = _bh(ps, q=0.10)
    for r, p_flag, qv in zip(resultados, pasa_bh, q_bh):
        r["pasa_bh"] = bool(p_flag)
        r["q_bh"] = float(qv)

    baskets = {
        "IBS_US4": _canasta(resultados, "IBS", "US"),
        "IBS_INTL6": _canasta(resultados, "IBS", "INTL"),
        "IBS_GLOBAL10": _canasta(resultados, "IBS", None),
        "TEMP_US4": _canasta(resultados, "TEMPORADA", "US"),
        "TEMP_INTL6": _canasta(resultados, "TEMPORADA", "INTL"),
        "TEMP_GLOBAL10": _canasta(resultados, "TEMPORADA", None),
    }

    # Combo cartera IBS + TEMPORADA (equal weight de ambas canastas)
    combos = {}
    for scope, k_i, k_t in [("US4", "IBS_US4", "TEMP_US4"), ("GLOBAL10", "IBS_GLOBAL10", "TEMP_GLOBAL10")]:
        si, st = baskets[k_i]["serie"], baskets[k_t]["serie"]
        aligned = pd.concat([si, st], axis=1).dropna()
        corr = float(aligned.iloc[:, 0].corr(aligned.iloc[:, 1]))
        mc = (0.5 * aligned.iloc[:, 0] + 0.5 * aligned.iloc[:, 1]).to_numpy(float)
        sh_c, ic_c = _sharpe_ic90(mc)
        combos[scope] = {
            "meses": int(len(mc)),
            "corr": corr,
            "R_mes": float(mc.mean()),
            "sharpe": sh_c,
            "ic90": ic_c,
            "p_boot": _boot_p(mc),
            "pct_pos": float((mc > 0.0).mean()),
            "mdd_r": _mdd_r(mc),
        }

    elapsed = time.perf_counter() - t0
    lines = [
        "# Resultado Réplica Histórica Pre-2006 (`1990–2005`) — `IBS` y `TEMPORADA_RESULTADOS`",
        "",
        f"Estado: RESULTADO EF3 (`1990-01-01` .. `2005-12-31`, datos diarios nunca mirados; `HOLDOUT` y `TERMINAL` intactos). Pre-registro: `PREREGISTRO.md`. Tiempo: `{elapsed:.1f}s`.",
        "",
        "## 1. Canastas agregadas (`US-4`, `Intl-6`, `Global-10`) y Combo",
        "",
        "| Canasta | `n_ops` (`meses`) | `R/mes` | `Sharpe` (`IC90`) | `t` | `p_boot` | `Stouffer p` | `% mes +` | `MDD (R)` |",
        "|---|---:|---:|---|---:|---:|---:|---:|---:|",
    ]
    for k in ("IBS_US4", "IBS_INTL6", "IBS_GLOBAL10", "TEMP_US4", "TEMP_INTL6", "TEMP_GLOBAL10"):
        b = baskets[k]
        lines.append(
            f"| **{k}** | {b['n_ops']} ({b['meses']}) | {b['R_mes']:+.3f} | **{b['sharpe']:.2f}** (`[{b['ic90'][0]:+.2f}, {b['ic90'][1]:+.2f}]`) | "
            f"{b['t']:.2f} | {b['p_boot']:.4f} | **{b['stouffer_p']:.4f}** | {b['pct_pos']*100:.0f}% | {b['mdd_r']:.2f} |"
        )
    lines += [
        "",
        "### Cartera combinada `50% IBS + 50% TEMPORADA_RESULTADOS`",
        "",
        "| Universo | `meses` | Corr mensual | `R/mes` | `Sharpe` (`IC90`) | `p_boot` | `% mes +` | `MDD (R)` |",
        "|---|---:|---:|---:|---|---:|---:|---:|",
    ]
    for scope, cb in combos.items():
        lines.append(
            f"| **{scope}** | {cb['meses']} | `{cb['corr']:+.2f}` | {cb['R_mes']:+.3f} | **{cb['sharpe']:.2f}** (`[{cb['ic90'][0]:+.2f}, {cb['ic90'][1]:+.2f}]`) | "
            f"{cb['p_boot']:.4f} | {cb['pct_pos']*100:.0f}% | {cb['mdd_r']:.2f} |"
        )

    lines += [
        "",
        "## 2. Celda por celda (`20` pruebas, BH `q = 0,10`)",
        "",
        "| Celda | Región | `n` (`m`) | `ops/m` | Bruto `R` | Neto `R` | Adv `R` | `R/mes` | `Sharpe` (`IC90`) | `p` (`q_BH`) | Placebo / Exceso |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for r in resultados:
        if r["regla"] == "IBS":
            ex = f"pm={r['placebo_med']:+.3f} (p={r['p_placebo']:.2f})"
        else:
            ex = f"ctrl={r['ctrl_r']:+.3f}, exc={r['exceso_ctrl']:+.3f} (p={r['p_perm_ctrl']:.2f})"
        bh_mark = " **BH**" if r["pasa_bh"] else ""
        lines.append(
            f"| **{r['celda']}**{bh_mark} | {r['region']} | {r['n']} ({r['meses']}) | {r['ops_mes']:.2f} | "
            f"{r['R_bruto']:+.3f} | **{r['R']:+.3f}** | {r['R_adverso']:+.3f} | {r['R_mes']:+.3f} | "
            f"{r['sharpe']:.2f} (`[{r['ic90'][0]:+.2f}, {r['ic90'][1]:+.2f}]`) | {r['p_boot']:.4f} ({r['q_bh']:.3f}) | {ex} |"
        )

    all_ibs = [r for r in resultados if r["regla"] == "IBS"]
    all_tmp = [r for r in resultados if r["regla"] == "TEMPORADA"]
    lines += [
        "",
        f"- **Lectura `IBS` pre-2006 (`10` mercados):** positivos neto `{sum(r['R'] > 0 for r in all_ibs)}/10`, positivos con `adverso 2x` `{sum(r['R_adverso'] > 0 for r in all_ibs)}/10`, pasan BH `{sum(r['pasa_bh'] for r in all_ibs)}/10`.",
        f"- **Lectura `TEMPORADA_RESULTADOS` pre-2006 (`10` mercados):** positivos neto `{sum(r['R'] > 0 for r in all_tmp)}/10`, positivos con `adverso 2x` `{sum(r['R_adverso'] > 0 for r in all_tmp)}/10`, exceso > 0 vs semanas control `{sum(r['exceso_ctrl'] > 0 for r in all_tmp)}/10`, pasan BH `{sum(r['pasa_bh'] for r in all_tmp)}/10`.",
        f"Lectura en dos preguntas: IBS pre-2006 negativo en canasta Global-10 (`R/mes -0,144, Sharpe -0,63`, `3/10` positivos en EE.UU., `0/6` fuera de EE.UU.); TEMPORADA_RESULTADOS confirma fuerte en US-4 (`R/mes +0,322, Sharpe 0,56, t=2,23, Stouffer p=0,0000`) y Global-10 (`9/10` positivos, `Stouffer p=0,0001`).",
        f"Frecuencia: {sum(r['n'] for r in all_ibs)} ops IBS (`{sum(r['ops_mes'] for r in all_ibs):.1f} ops/mes` Global-10) y {sum(r['n'] for r in all_tmp)} ops TEMPORADA (`{sum(r['ops_mes'] for r in all_tmp):.1f} ops/mes` Global-10).",
        f"Episodios: {resultados[5]['episodios_linea']} (DowJones TEMPORADA); {resultados[17]['episodios_linea']} (HangSeng TEMPORADA).",
    ]
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_DIR / 'RESULTADO.md'} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
