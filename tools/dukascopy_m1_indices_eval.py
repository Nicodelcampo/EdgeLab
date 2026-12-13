#!/usr/bin/env python3
"""Consolida los CSV M1 diarios de Dukascopy (`E:\\dukascopy_desarrollo\\<INST>\\m1\\`) a parquet dev
(`E:\\dukascopy_parquet_dev\\<INST>\\<INST>_m1.parquet`, estricto < 2026-10-01) y evalúa `IBS` y
`TEMPORADA_RESULTADOS` con spread real medido (`ask - bid`) únicamente en tramos `DESC` + `REP` de A5.
"""
from __future__ import annotations

import datetime as dt
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.research import diagnostico_grilla as DG  # noqa: E402

DEV_ROOT = Path(r"E:\dukascopy_desarrollo")
PARQUET_ROOT = Path(r"E:\dukascopy_parquet_dev")
OUT_MD = ROOT / "docs" / "research" / "internacional_moderno_ibs_temporada_20261212" / "RESULTADO_DUKASCOPY_M1.md"

# (inst, tz, apertura_min, cierre_min, min_ibs, min_velas)
SPECS: list[tuple[str, str, int, int, int, int]] = [
    ("JPNIDXJPY", "Asia/Tokyo", 9 * 60, 15 * 60, 14 * 60 + 55, 220),
    ("AUSIDXAUD", "Australia/Sydney", 10 * 60, 16 * 60, 15 * 60 + 55, 220),
    ("HKGIDXHKD", "Asia/Hong_Kong", 9 * 60 + 30, 16 * 60, 15 * 60 + 55, 220),
    ("FRAIDXEUR", "Europe/Paris", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
    ("GBRIDXGBP", "Europe/London", 8 * 60, 16 * 60 + 30, 16 * 60 + 25, 320),
]
IBS_TOPE = 10
SEED = 20261212


def _boot_p(m: np.ndarray, reps: int = 10000) -> float:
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


def _consolidar_parquet(inst: str) -> Path | None:
    m1_dir = DEV_ROOT / inst / "m1"
    if not m1_dir.exists():
        return None
    # Excluir cualquier archivo >= 2026-10-01 y temporales .part
    csvs = sorted(
        p for p in m1_dir.glob("*.csv")
        if len(p.stem) == 10 and p.stem < "2026-10-01"
    )
    if not csvs:
        return None

    out_dir = PARQUET_ROOT / inst
    out_dir.mkdir(parents=True, exist_ok=True)
    out_pq = out_dir / f"{inst}_m1.parquet"

    tables = []
    for p in csvs:
        try:
            tbl = pacsv.read_csv(p)
            if tbl.num_rows > 0:
                tables.append(tbl)
        except Exception:
            continue
    if not tables:
        return None

    full = pa.concat_tables(tables)
    df = full.to_pandas()
    df["time_utc_ns"] = df["t"].astype(np.int64) * 1_000_000_000
    df = df[df["time_utc_ns"] < holdout.HOLDOUT_APERTURA_UTC_NS].copy()
    df = df.drop_duplicates(subset=["time_utc_ns"], keep="last").sort_values("time_utc_ns").reset_index(drop=True)
    rename_map = {"bo": "bid_open", "bh": "bid_high", "bl": "bid_low", "bc": "bid_close",
                  "ao": "ask_open", "ah": "ask_high", "al": "ask_low", "ac": "ask_close", "v": "bid_vol"}
    df = df.rename(columns=rename_map)
    cols = ["time_utc_ns", "bid_open", "bid_high", "bid_low", "bid_close",
            "ask_open", "ask_high", "ask_low", "ask_close", "bid_vol"]
    pq.write_table(pa.Table.from_pandas(df[cols], preserve_index=False), out_pq, compression="snappy")
    return out_pq


def _bloques_contiguos(fe: np.ndarray, blq: np.ndarray) -> np.ndarray:
    dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
    bid = np.zeros(len(fe), dtype=np.int64)
    for i in range(1, len(fe)):
        bid[i] = bid[i - 1] + (1 if (blq[i] != blq[i - 1] or (dts[i] - dts[i - 1]).days > 5) else 0)
    return bid


def _stats(ops: list[dict], meses: list[int]) -> dict[str, Any]:
    if len(ops) < 8:
        return {"n": len(ops), "meses": len(meses), "R_bruto": float("nan"), "R": float("nan"),
                "R_adverso": float("nan"), "R_mes": 0.0, "sharpe": 0.0, "ic90": [0.0, 0.0], "p_boot": 1.0}
    d = pd.DataFrame(ops)
    ms = d.groupby(d["entrada"] // 100)["R"].sum().reindex(meses).fillna(0.0).to_numpy(float)
    sh, ic90 = _sharpe_ic90(ms)
    return {
        "n": int(len(d)),
        "meses": int(len(meses)),
        "R_bruto": float(d["R_bruto"].mean()),
        "R": float(d["R"].mean()),
        "R_adverso": float(d["R_adverso"].mean()),
        "R_mes": float(ms.mean()),
        "sharpe": sh,
        "ic90": ic90,
        "p_boot": _boot_p(ms),
    }


def _evaluar_parquet(pq_path: Path, inst: str, tz: str, ap_m: int, ci_m: int, min_ibs: int, min_velas: int) -> dict[str, Any]:
    D = pd.read_parquet(pq_path)
    D = D[D["time_utc_ns"] < holdout.HOLDOUT_APERTURA_UTC_NS].copy()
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
    blq = np.array([bmap[int(f)] for f in fe], dtype=str)
    bid = _bloques_contiguos(fe, blq)
    sp = S["spread"].to_numpy(float)

    # 1) IBS al cierre (min_ibs)
    p, rh, rl = S["p_ibs"].to_numpy(float), S["rh_ibs"].to_numpy(float), S["rl_ibs"].to_numpy(float)
    v = np.where((rh - rl) > 0, (p - rl) / np.where((rh - rl) > 0, rh - rl, 1.0), np.nan)
    ops_ibs, d = [], 0
    while d < len(fe):
        if not (np.isfinite(v[d]) and v[d] < 0.10 and np.isfinite(atr[d]) and atr[d] > 0):
            d += 1
            continue
        e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), d + IBS_TOPE)
        if e < len(fe) and bid[e] == bid[d] and blq[e] == blq[d]:
            br = (p[e] - p[d]) / atr[d]
            fb, fa = sp[d] / atr[d], 2.0 * sp[d] / atr[d]
            ops_ibs.append({"blq": str(blq[d]), "entrada": int(fe[d]), "R_bruto": br, "R": br - fb, "R_adverso": br - fa})
            d = e + 1
        else:
            d += 1

    # 2) TEMPORADA_RESULTADOS semanal
    o_s = S["o"].to_numpy(float)
    grupos: dict[dt.date, list[int]] = {}
    for i, f in enumerate(fe):
        dt_i = dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100)
        grupos.setdefault(dt_i - dt.timedelta(days=dt_i.weekday()), []).append(i)
    ops_tmp = []
    for lunes, ii in sorted(grupos.items()):
        a, b = ii[0], ii[-1]
        if a >= b or bid[b] != bid[a] or blq[b] != blq[a] or not (np.isfinite(atr[a]) and atr[a] > 0):
            continue
        fa, fb_dt = int(fe[a]), int(fe[b])
        da = dt.date(fa // 10000, fa // 100 % 100, fa % 100)
        db = dt.date(fb_dt // 10000, fb_dt // 100 % 100, fb_dt % 100)
        if da.weekday() > 1 or db.weekday() < 3:
            continue
        qm = (lunes.month - 1) // 3 * 3
        fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
        if 10 <= (lunes - fin).days <= 45:
            br = (c[b] - o_s[a]) / atr[a]
            fb, fa_c = sp[a] / atr[a], 2.0 * sp[a] / atr[a]
            ops_tmp.append({"blq": str(blq[a]), "entrada": fa, "R_bruto": br, "R": br - fb, "R_adverso": br - fa_c})

    meses_dr = sorted({int(fe[i] // 100) for i in range(len(fe)) if np.isfinite(atr[i])})
    meses_d = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "DESC" and np.isfinite(atr[i])})
    meses_r = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "REP" and np.isfinite(atr[i])})
    sp_bps = (sp / p) * 1e4
    return {
        "inst": inst,
        "sesiones_dr": int(len(S)),
        "rango_fechas": f"{int(fe[0])}..{int(fe[-1])}" if len(fe) else "n/a",
        "sp_pts_med": float(np.median(sp)),
        "sp_bps_med": float(np.median(sp_bps)),
        "ibs_DESC": _stats([x for x in ops_ibs if x["blq"] == "DESC"], meses_d),
        "ibs_REP": _stats([x for x in ops_ibs if x["blq"] == "REP"], meses_r),
        "ibs_DR": _stats(ops_ibs, meses_dr),
        "tmp_DESC": _stats([x for x in ops_tmp if x["blq"] == "DESC"], meses_d),
        "tmp_REP": _stats([x for x in ops_tmp if x["blq"] == "REP"], meses_r),
        "tmp_DR": _stats(ops_tmp, meses_dr),
    }


def main() -> None:
    t0 = time.perf_counter()
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    res_list = []
    pendientes = []
    for inst, tz, ap_m, ci_m, min_ibs, min_velas in SPECS:
        pq_path = _consolidar_parquet(inst)
        if pq_path is None:
            pendientes.append(inst)
            continue
        res_list.append(_evaluar_parquet(pq_path, inst, tz, ap_m, ci_m, min_ibs, min_velas))

    elapsed = time.perf_counter() - t0
    lines = [
        "# Evaluación M1 Real Dukascopy (spread `ask - bid`, sólo `DESC + REP` de A5)",
        "",
        f"Estado: RESULTADO PARCIAL EF3 (`< 2026-10-01`, `HOLDOUT` y `TERMINAL` sellados). Tiempo: `{elapsed:.1f}s`. Pendientes de descarga: `{pendientes}`.",
        "",
        "| Instrumento | Sesiones `DR` (`rango`) | Spread med (`pts` / `bps`) | Regla | `DESC R` (`n`) | `REP R` (`n`) | `DR n` (`m`) | Neto `R` | Adv 2x `R` | `Sharpe` (`IC90`) | `p_boot` |",
        "|---|---:|---:|---|---:|---:|---:|---:|---:|---|---:|",
    ]
    tot_ops, tot_m = 0, 0
    for r in res_list:
        for reg_lbl, pref in [("IBS", "ibs"), ("TEMPORADA", "tmp")]:
            d, rp, dr = r[f"{pref}_DESC"], r[f"{pref}_REP"], r[f"{pref}_DR"]
            tot_ops += dr["n"]
            tot_m = max(tot_m, dr["meses"])
            lines.append(
                f"| **{r['inst']}** | {r['sesiones_dr']} (`{r['rango_fechas']}`) | {r['sp_pts_med']:.2f} (`{r['sp_bps_med']:.2f} bps`) | "
                f"**{reg_lbl}** | {d['R']:+.3f} ({d['n']}) | {rp['R']:+.3f} ({rp['n']}) | {dr['n']} ({dr['meses']}) | "
                f"**{dr['R']:+.3f}** | {dr['R_adverso']:+.3f} | {dr['sharpe']:.2f} (`[{dr['ic90'][0]:+.2f}, {dr['ic90'][1]:+.2f}]`) | {dr['p_boot']:.4f} |"
            )

    lines += [
        "",
        f"Frecuencia: {tot_ops} operaciones acumuladas en `{len(res_list)}` índices Dukascopy M1 disponibles ({tot_ops / max(tot_m, 1):.1f} ops/mes).",
        f"Lectura en dos preguntas: ver tabla de arriba para `IBS` (cierre local `ask - bid` real) y `TEMPORADA_RESULTADOS`; re-correr `python tools/dukascopy_m1_indices_eval.py` al completar `AUS`/`HKG`/`FRA`/`GBR`.",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_MD} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
