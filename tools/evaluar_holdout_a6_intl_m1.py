#!/usr/bin/env python3
"""Lectura única HOLDOUT A5 bajo A6-2 para `INTL_MODERNO_IBS_TEMP` (5 celdas M1 reales Dukascopy).

Celdas:
  1. `IBS__DEUIDXEUR` (DAX, 17:25 CET)
  2. `TEMPORADA__DEUIDXEUR` (DAX)
  3. `TEMPORADA__FRAIDXEUR` (CAC 40)
  4. `TEMPORADA__JPNIDXJPY` (Nikkei 225)
  5. `TEMPORADA__AUSIDXAUD` (ASX 200)

Gobernanza:
  - `TERMINAL >= 2026-10-01` permanece 100% SELLADO (`< HOLDOUT_APERTURA_UTC_NS`).
  - Prepara entradas target-free primero, registra `HOLDOUT_VENTANAS.jsonl` vía
    `registrar_apertura_a6(..., informativa=True)` ANTES de calcular P&L de `HOLDOUT A5`.
  - Pre-registro: `docs/research/holdout_a6_intl_m1_20261213/PREREGISTRO.md`.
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

from edgelab import holdout  # noqa: E402
from edgelab.research import diagnostico_grilla as DG, holdout_ventanas as HV  # noqa: E402

PARQUET_ROOT = Path(r"E:\dukascopy_parquet_dev")
OUT_DIR = ROOT / "docs" / "research" / "holdout_a6_intl_m1_20261213"
FAMILIA = "INTL_MODERNO_IBS_TEMP"
CID = "INTL_MODERNO_IBS_TEMP::holdout_a5_m1_20261213"
IBS_TOPE = 10
REPS_BOOT = 10000
REPS_PLACEBO = 400
SEED = 20261213
RNG = np.random.default_rng(SEED)

# (inst, tz, ap_m, ci_m, min_ibs, min_velas, evaluar_ibs, evaluar_tmp)
SPECS = [
    ("DEUIDXEUR", "Europe/Berlin", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320, True, True),
    ("FRAIDXEUR", "Europe/Paris", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320, False, True),
    ("JPNIDXJPY", "Asia/Tokyo", 9 * 60, 15 * 60, 14 * 60 + 55, 220, False, True),
    ("AUSIDXAUD", "Australia/Sydney", 10 * 60, 16 * 60, 15 * 60 + 55, 220, False, True),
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


def _bloques_contiguos(fe: np.ndarray, blq: np.ndarray) -> np.ndarray:
    dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
    bid = np.zeros(len(fe), dtype=np.int64)
    for i in range(1, len(fe)):
        bid[i] = bid[i - 1] + (1 if (blq[i] != blq[i - 1] or (dts[i] - dts[i - 1]).days > 5) else 0)
    return bid


def _preparar_inst(inst: str, tz: str, ap_m: int, ci_m: int, min_ibs: int, min_velas: int, ev_ibs: bool, ev_tmp: bool) -> dict[str, Any]:
    """Construye sesiones HOLDOUT A5 y pares entrada/salida target-free antes de registrar apertura."""
    D = pd.read_parquet(PARQUET_ROOT / inst / f"{inst}_m1.parquet")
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
    # En zonas UTC+9/+10 (Tokio/Sídney), la tarde UTC del 2026-09-30 cae en madrugada local 2026-10-01:
    # excluir cualquier barra cuya fecha local sea >= 2026-10-01 (y verificar que no queden filas en sesion).
    bmap = {int(f): holdout.a5_bloque(int(f)) for f in u_f if not holdout.es_holdout_trade_date(int(f))}
    keep = np.isin(f_all, [k for k, v in bmap.items() if v == "HOLDOUT"]) & (m_all >= ap_m) & (m_all < ci_m)
    M = M.loc[keep].copy()
    M["f"] = f_all[keep]
    M["m"] = m_all[keep]

    cnt = M.groupby("f")["c"].count()
    valid_f = cnt[cnt >= min_velas].index
    M = M[M["f"].isin(valid_f)]
    g = M.groupby("f")
    S = pd.DataFrame({
        "fecha": valid_f.to_numpy(np.int64),
        "o": g["o"].first().to_numpy(float),
        "h": g["h"].max().to_numpy(float),
        "l": g["l"].min().to_numpy(float),
        "c": g["c"].last().to_numpy(float),
    })
    Mibs = M[M["m"] <= min_ibs].groupby("f")
    S["p_ibs"] = Mibs["c"].last().reindex(valid_f).to_numpy(float)
    S["spread"] = Mibs["sp"].last().reindex(valid_f).to_numpy(float)
    S["rh_ibs"] = Mibs["h"].max().reindex(valid_f).to_numpy(float)
    S["rl_ibs"] = Mibs["l"].min().reindex(valid_f).to_numpy(float)
    S = S.dropna().sort_values("fecha").reset_index(drop=True)

    h, l, c = S["h"].to_numpy(float), S["l"].to_numpy(float), S["c"].to_numpy(float)
    cp = np.r_[np.nan, c[:-1]]
    tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    atr = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    fe = S["fecha"].to_numpy(np.int64)
    blq = np.full(len(fe), "HOLDOUT", dtype=object)
    bid = _bloques_contiguos(fe, blq)

    p, rh, rl = S["p_ibs"].to_numpy(float), S["rh_ibs"].to_numpy(float), S["rl_ibs"].to_numpy(float)
    v = np.where((rh - rl) > 0, (p - rl) / np.where((rh - rl) > 0, rh - rl, 1.0), np.nan)
    pares_ibs = []
    if ev_ibs:
        d = 0
        while d < len(fe):
            if not (np.isfinite(v[d]) and v[d] < 0.10 and np.isfinite(atr[d]) and atr[d] > 0):
                d += 1
                continue
            e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), d + IBS_TOPE)
            if e < len(fe) and bid[e] == bid[d]:
                pares_ibs.append((d, e))
                d = e + 1
            else:
                d += 1

    pares_tmp, pares_ctrl = [], []
    if ev_tmp:
        grupos: dict[dt.date, list[int]] = {}
        for i, f in enumerate(fe):
            dt_i = dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100)
            grupos.setdefault(dt_i - dt.timedelta(days=dt_i.weekday()), []).append(i)
        for lunes, ii in sorted(grupos.items()):
            a, b = ii[0], ii[-1]
            if a >= b or bid[b] != bid[a] or not (np.isfinite(atr[a]) and atr[a] > 0):
                continue
            fa, fb_dt = int(fe[a]), int(fe[b])
            da = dt.date(fa // 10000, fa // 100 % 100, fa % 100)
            db = dt.date(fb_dt // 10000, fb_dt // 100 % 100, fb_dt % 100)
            if da.weekday() > 1 or db.weekday() < 3:
                continue
            qm = (lunes.month - 1) // 3 * 3
            fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
            (pares_tmp if 10 <= (lunes - fin).days <= 45 else pares_ctrl).append((a, b))

    meses = sorted({int(fe[i] // 100) for i in range(len(fe)) if np.isfinite(atr[i])})
    return dict(inst=inst, S=S, atr=atr, fe=fe, bid=bid, v=v, meses=meses, pares_ibs=pares_ibs, pares_tmp=pares_tmp, pares_ctrl=pares_ctrl)


def _evaluar_celda_ibs(prep: dict[str, Any]) -> tuple[dict[str, Any], list[dict]]:
    S, atr, fe, v, bid, meses = prep["S"], prep["atr"], prep["fe"], prep["v"], prep["bid"], prep["meses"]
    p, sp = S["p_ibs"].to_numpy(float), S["spread"].to_numpy(float)
    ops = []
    for d, e in prep["pares_ibs"]:
        br = (p[e] - p[d]) / atr[d]
        fb, fa = sp[d] / atr[d], 2.0 * sp[d] / atr[d]
        ops.append({"celda": f"IBS__{prep['inst']}", "mercado": prep["inst"], "regla": "IBS",
                    "entrada": int(fe[d]), "salida": int(fe[e]), "mes": str(int(fe[d]) // 100),
                    "R_bruto": float(br), "R": float(br - fb), "R_adverso": float(br - fa), "fric_R": float(fb)})
    # Placebo momento
    vals_c = []
    for i in range(len(fe) - 1):
        if np.isfinite(v[i]) and v[i] >= 0.10 and np.isfinite(atr[i]) and atr[i] > 0:
            e = next((j for j in range(i + 1, min(i + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), i + IBS_TOPE)
            if e < len(fe) and bid[e] == bid[i]:
                vals_c.append(((p[e] - p[i]) / atr[i]) - (sp[i] / atr[i]))
    pm_med, p_pm = float("nan"), float("nan")
    if len(ops) >= 8 and len(vals_c) >= len(ops):
        obs = float(np.mean([x["R"] for x in ops]))
        arr_c = np.asarray(vals_c, dtype=float)
        sims = np.array([RNG.choice(arr_c, size=len(ops), replace=False).mean() for _ in range(REPS_PLACEBO)])
        pm_med, p_pm = float(sims.mean()), float((sims >= obs).mean())
    df_ops = pd.DataFrame(ops)
    ms = df_ops.groupby(df_ops["entrada"] // 100)["R"].sum().reindex(meses).fillna(0.0)
    m_arr = ms.to_numpy(float)
    sh, ic90 = _sharpe_ic90(m_arr)
    return {
        "celda": f"IBS__{prep['inst']}", "regla": "IBS", "mercado": prep["inst"],
        "n": len(df_ops), "meses": len(meses), "ops_mes": len(df_ops) / max(len(meses), 1),
        "R_bruto": float(df_ops["R_bruto"].mean()), "R": float(df_ops["R"].mean()),
        "R_adverso": float(df_ops["R_adverso"].mean()), "R_mes": float(m_arr.mean()),
        "sharpe": sh, "ic90": ic90, "p_boot": _boot_p(m_arr), "pct_pos": float((m_arr > 0).mean()),
        "extra": f"pm={pm_med:+.3f} (p={p_pm:.2f})", "mes_serie": ms,
    }, ops


def _evaluar_celda_tmp(prep: dict[str, Any]) -> tuple[dict[str, Any], list[dict]]:
    S, atr, fe, meses = prep["S"], prep["atr"], prep["fe"], prep["meses"]
    o, c, sp = S["o"].to_numpy(float), S["c"].to_numpy(float), S["spread"].to_numpy(float)
    ops = []
    for a, b in prep["pares_tmp"]:
        br = (c[b] - o[a]) / atr[a]
        fb, fa = sp[a] / atr[a], 2.0 * sp[a] / atr[a]
        ops.append({"celda": f"TEMPORADA__{prep['inst']}", "mercado": prep["inst"], "regla": "TEMPORADA",
                    "entrada": int(fe[a]), "salida": int(fe[b]), "mes": str(int(fe[a]) // 100),
                    "R_bruto": float(br), "R": float(br - fb), "R_adverso": float(br - fa), "fric_R": float(fb)})
    ctrl = [((c[b] - o[a]) - sp[a]) / atr[a] for a, b in prep["pares_ctrl"]]
    ctrl_r = float(np.mean(ctrl)) if ctrl else float("nan")
    trat_r = float(np.mean([x["R"] for x in ops])) if ops else float("nan")
    exc = trat_r - ctrl_r if (np.isfinite(trat_r) and np.isfinite(ctrl_r)) else float("nan")
    p_perm = float("nan")
    if len(ops) >= 8 and len(ctrl) >= 8:
        pool = np.array([x["R"] for x in ops] + ctrl, dtype=float)
        nt = len(ops)
        p_perm = float(sum(1 for _ in range(REPS_PLACEBO) if (lambda pm: pm[:nt].mean() - pm[nt:].mean())(RNG.permutation(pool)) >= exc) / REPS_PLACEBO)
    df_ops = pd.DataFrame(ops)
    ms = df_ops.groupby(df_ops["entrada"] // 100)["R"].sum().reindex(meses).fillna(0.0)
    m_arr = ms.to_numpy(float)
    sh, ic90 = _sharpe_ic90(m_arr)
    return {
        "celda": f"TEMPORADA__{prep['inst']}", "regla": "TEMPORADA", "mercado": prep["inst"],
        "n": len(df_ops), "meses": len(meses), "ops_mes": len(df_ops) / max(len(meses), 1),
        "R_bruto": float(df_ops["R_bruto"].mean()), "R": float(df_ops["R"].mean()),
        "R_adverso": float(df_ops["R_adverso"].mean()), "R_mes": float(m_arr.mean()),
        "sharpe": sh, "ic90": ic90, "p_boot": _boot_p(m_arr), "pct_pos": float((m_arr > 0).mean()),
        "extra": f"ctrl={ctrl_r:+.3f}, exc={exc:+.3f} (p={p_perm:.2f})", "mes_serie": ms,
        "episodios": DG.episodios(df_ops[["R", "mes"]].copy(), valor="R", mes="mes")["linea"],
    }, ops


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if HV.aperturas_vigentes(FAMILIA):
        raise RuntimeError(f"{FAMILIA} ya tiene apertura vigente: {HV.aperturas_vigentes(FAMILIA)}")

    print("[1/3] Preparando conteo target-free M1 HOLDOUT A5...", flush=True)
    preps = {spec[0]: _preparar_inst(*spec) for spec in SPECS}
    n_fijo = sum(len(p["pares_ibs"]) + len(p["pares_tmp"]) for p in preps.values())
    plan = HV.plan_potencia(
        "fijo",
        efecto=0.075,   # mitad de ~+0.15 R/op DESC+REP en DEUIDX/JPN/FRA/AUS M1
        sd_op=1.00,
        n=n_fijo,
        fuente_efecto="mitad DESC+REP M1 Dukascopy (DEUIDX IBS+TMP, FRA/JPN/AUS TMP) A6-2",
        alfa=0.05,
    )

    print(f"[2/3] Registrando apertura única A6-2 (n_fijo={n_fijo})...", flush=True)
    HV.registrar_apertura_a6(FAMILIA, CID, 20160101, n_fijo, plan=plan, informativa=True)

    print("[3/3] Evaluando 5 celdas M1 en HOLDOUT A5...", flush=True)
    res_list, all_ops = [], []
    r_ibs_dax, ops_ibs_dax = _evaluar_celda_ibs(preps["DEUIDXEUR"])
    res_list.append(r_ibs_dax); all_ops.extend(ops_ibs_dax)
    for inst in ("DEUIDXEUR", "FRAIDXEUR", "JPNIDXJPY", "AUSIDXAUD"):
        r_tmp, ops_tmp = _evaluar_celda_tmp(preps[inst])
        res_list.append(r_tmp); all_ops.extend(ops_tmp)

    pasa_bh, q_bh = _bh([r["p_boot"] for r in res_list], q=0.10)
    for r, pb, qb in zip(res_list, pasa_bh, q_bh):
        r["pasa_bh"], r["q_bh"] = bool(pb), float(qb)

    # Canasta TEMPORADA_INTL4
    tmp_cells = [r for r in res_list if r["regla"] == "TEMPORADA"]
    df_tmp_m = pd.concat([r["mes_serie"] for r in tmp_cells], axis=1).fillna(0.0)
    m_tmp = df_tmp_m.mean(axis=1).to_numpy(float)
    sh_t, ic_t = _sharpe_ic90(m_tmp)
    p_t = _boot_p(m_tmp)
    mdd_t = _mdd_r(m_tmp)

    pd.DataFrame(all_ops).to_csv(OUT_DIR / "OPS_HOLDOUT_A5_INTL_M1.csv.gz", index=False, compression="gzip")

    elapsed = time.perf_counter() - t0
    lines = [
        "# Resultado Lectura Única A6-2 `HOLDOUT A5` — `INTL_MODERNO_IBS_TEMP` (M1 Dukascopy `ask - bid`)",
        "",
        f"Estado: RESULTADO HOLDOUT A5 (primera lectura informativa A6-2). Pre-registro: `PREREGISTRO.md`. Tiempo: `{elapsed:.1f}s`.",
        "Gobernanza: `TERMINAL >= 2026-10-01` 100% SELLADO; apertura registrada en `HOLDOUT_VENTANAS.jsonl` antes de calcular P&L.",
        "",
        "| Celda | `n` (`m`) | `ops/m` | Bruto `R` | Neto `R` | Adv 2x `R` | `R/mes` | `Sharpe` (`IC90`) | `p_boot` (`q_BH`) | Placebo / Control |",
        "|---|---:|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for r in res_list:
        mark = " **BH**" if r["pasa_bh"] else ""
        lines.append(
            f"| **{r['celda']}**{mark} | {r['n']} ({r['meses']}) | {r['ops_mes']:.2f} | {r['R_bruto']:+.3f} | "
            f"**{r['R']:+.3f}** | {r['R_adverso']:+.3f} | {r['R_mes']:+.3f} | "
            f"**{r['sharpe']:.2f}** (`[{r['ic90'][0]:+.2f}, {r['ic90'][1]:+.2f}]`) | {r['p_boot']:.4f} (`{r['q_bh']:.3f}`) | {r['extra']} |"
        )

    lines += [
        "",
        f"- **Canasta `TEMPORADA_INTL4` (`DAX + CAC + Nikkei + ASX`, `{len(m_tmp)}` meses `HOLDOUT A5`):** "
        f"`R/mes = {m_tmp.mean():+.3f}`, **`Sharpe = {sh_t:.2f}`** (`IC90 [{ic_t[0]:+.2f}, {ic_t[1]:+.2f}]`), "
        f"`p_boot = {p_t:.4f}`, `{(m_tmp > 0).mean()*100:.0f}%` meses positivos, `MDD = {mdd_t:.2f} R`.",
        "",
        f"Lectura en dos preguntas: `TEMPORADA_INTL4` (`Sh={sh_t:.2f}, p={p_t:.4f}`) y `IBS__DEUIDXEUR` (`Neto={r_ibs_dax['R']:+.3f} R, Sh={r_ibs_dax['sharpe']:.2f}`).",
        f"Frecuencia: {sum(r['n'] for r in res_list)} ops en {len(m_tmp)} meses HOLDOUT ({sum(r['n'] for r in res_list)/max(len(m_tmp),1):.2f} ops/mes).",
        f"Episodios: {tmp_cells[0].get('episodios', 'n/a')} (TEMPORADA__DEUIDXEUR).",
    ]
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_DIR / 'RESULTADO.md'} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
