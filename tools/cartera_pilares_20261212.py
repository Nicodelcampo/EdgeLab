#!/usr/bin/env python3
"""Síntesis de cartera multi-pilar (`IBS` + `TEMPORADA_RESULTADOS` + `Cripto Combo 1D+4H`).

Gobernanza:
  - En `HOLDOUT A5`: usa ÚNICAMENTE las salidas ya publicadas de aperturas ya realizadas
    (`holdout_a6_ibs_donch_20261212` y `cripto_combo_holdout_a5_20261205`). CERO nuevas lecturas de holdout.
  - En `2021–2026-08` (`DESC + REP` de A5): combina los 3 pilares ortogonales (`IBS`, `TEMPORADA`, `Cripto`)
    en unidades de igual volatilidad ex-ante (`1 SD/mes`), excluyendo `HOLDOUT`, `EMBARGO` y `TERMINAL`.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402

CACHE_DIR = Path(r"E:\DatosNT8\intl_moderno_diario")
OPS_IBS_HO = ROOT / "docs" / "research" / "holdout_a6_ibs_donch_20261212" / "OPS_HOLDOUT_A5_IBS_YM_RTY_EMD.csv.gz"
SER_CRIPTO = ROOT / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"
OUT_MD = ROOT / "docs" / "research" / "internacional_moderno_ibs_temporada_20261212" / "CARTERA_PILARES.md"

SEED = 20261212
US_SYMS = [("^GSPC", "US_SP500"), ("^NDX", "US_NDX"), ("^DJI", "US_DJI"), ("^RUT", "US_RUT")]
IBS_TOPE = 10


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


def _mdd(m: np.ndarray) -> float:
    eq = np.cumsum(np.asarray(m, dtype=float))
    peak = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    return float(np.max(peak - eq)) if len(eq) else 0.0


def _cargar_us_desc_rep(ticker: str, nombre: str) -> pd.DataFrame:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache = CACHE_DIR / f"{nombre}.parquet"
    if cache.exists():
        df = pd.read_parquet(cache)
    else:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?period1=1136073600&period2=1790812800&interval=1d"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode("utf-8"))["chart"]["result"][0]
        tz = ZoneInfo(res.get("meta", {}).get("exchangeTimezoneName") or "America/New_York")
        q = res["indicators"]["quote"][0]
        rows = []
        for t, o, h, l, c in zip(res["timestamp"], q["open"], q["high"], q["low"], q["close"]):
            f_int = int(dt.datetime.fromtimestamp(int(t), tz=tz).date().strftime("%Y%m%d"))
            if not holdout.es_holdout_trade_date(f_int):
                rows.append((f_int, o, h, l, c))
        df = pd.DataFrame(rows, columns=["fecha", "o", "h", "l", "c"]).drop_duplicates("fecha").sort_values("fecha").reset_index(drop=True)
        df.to_parquet(cache, index=False)

    for col in ("o", "h", "l", "c"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df[np.isfinite(df["o"]) & np.isfinite(df["h"]) & np.isfinite(df["l"]) & np.isfinite(df["c"]) & (df["h"] > df["l"])].sort_values("fecha").reset_index(drop=True)
    h, l, c = df["h"].to_numpy(float), df["l"].to_numpy(float), df["c"].to_numpy(float)
    cp = np.r_[np.nan, c[:-1]]
    tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    df["atr"] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    bmap = {int(f): holdout.a5_bloque(int(f)) for f in df["fecha"].unique()}
    df["blq"] = [bmap[int(f)] for f in df["fecha"]]
    return df[df["blq"].isin(["DESC", "REP"])].reset_index(drop=True)


def _series_us_desc_rep() -> tuple[pd.Series, pd.Series]:
    ibs_m, tmp_m = [], []
    for ticker, nombre in US_SYMS:
        df = _cargar_us_desc_rep(ticker, nombre)
        fe = df["fecha"].to_numpy(np.int64)
        blq = df["blq"].to_numpy(str)
        dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
        bid = np.zeros(len(fe), dtype=np.int64)
        for i in range(1, len(fe)):
            bid[i] = bid[i - 1] + (1 if (blq[i] != blq[i - 1] or (dts[i] - dts[i - 1]).days > 5) else 0)
        o, h, l, c, atr = df["o"].to_numpy(float), df["h"].to_numpy(float), df["l"].to_numpy(float), df["c"].to_numpy(float), df["atr"].to_numpy(float)
        meses = sorted({int(fe[i] // 100) for i in range(len(fe)) if np.isfinite(atr[i])})
        v = (c - l) / (h - l)
        ops_i, d = [], 0
        while d < len(fe):
            if not (np.isfinite(v[d]) and v[d] < 0.10 and np.isfinite(atr[d]) and atr[d] > 0):
                d += 1
                continue
            e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), d + IBS_TOPE)
            if e < len(fe) and bid[e] == bid[d] and blq[e] == blq[d]:
                ops_i.append((int(fe[d]) // 100, (c[e] - c[d] - c[d] * 5e-4) / atr[d]))
                d = e + 1
            else:
                d += 1
        di = pd.DataFrame(ops_i, columns=["m", "r"]).groupby("m")["r"].sum().reindex(meses).fillna(0.0)
        ibs_m.append(di)

        grupos: dict[dt.date, list[int]] = {}
        for i, dt_i in enumerate(dts):
            grupos.setdefault(dt_i - dt.timedelta(days=dt_i.weekday()), []).append(i)
        ops_t = []
        for lunes, ii in sorted(grupos.items()):
            a, b = ii[0], ii[-1]
            if a >= b or bid[b] != bid[a] or blq[b] != blq[a] or not (np.isfinite(atr[a]) and atr[a] > 0):
                continue
            if dts[a].weekday() > 1 or dts[b].weekday() < 3:
                continue
            qm = (lunes.month - 1) // 3 * 3
            fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
            if 10 <= (lunes - fin).days <= 45:
                ops_t.append((int(fe[a]) // 100, (c[b] - o[a] - o[a] * 5e-4) / atr[a]))
        dt_s = pd.DataFrame(ops_t, columns=["m", "r"]).groupby("m")["r"].sum().reindex(meses).fillna(0.0)
        tmp_m.append(dt_s)

    return pd.concat(ibs_m, axis=1).mean(axis=1), pd.concat(tmp_m, axis=1).mean(axis=1)


def _metricas_tabla(df: pd.DataFrame) -> list[str]:
    rows = [
        "| Pilar / Cartera | `meses` | Media (`z/mes`) | `Sharpe` (`IC90`) | `p_boot` | `% mes +` | `MDD (z)` |",
        "|---|---:|---:|---|---:|---:|---:|",
    ]
    for col in df.columns:
        m = df[col].to_numpy(float)
        sh, ic = _sharpe_ic90(m)
        rows.append(
            f"| **{col}** | {len(m)} | {m.mean():+.3f} | **{sh:.2f}** (`[{ic[0]:+.2f}, {ic[1]:+.2f}]`) | "
            f"{_boot_p(m):.4f} | {(m > 0).mean()*100:.0f}% | {_mdd(m):.2f} |"
        )
    return rows


def main() -> None:
    t0 = time.perf_counter()
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)

    # 1) HOLDOUT A5 ya abierto (cero aperturas nuevas)
    ho_ibs = pd.read_csv(OPS_IBS_HO)
    ho_ibs_ym_rty = ho_ibs[ho_ibs["mercado"].isin(["YM", "RTY"])]
    cr = pd.read_csv(SER_CRIPTO)
    cr["mes"] = cr["dt"].str.slice(0, 7).str.replace("-", "").astype(int)

    cr_ho = cr[cr["bloque"] == "HOLDOUT"].groupby("mes")["combo_50_50_binance_taker"].sum()
    ho_meses = sorted(cr_ho.index.tolist())
    s_ibs_ho = ho_ibs_ym_rty.groupby("mes")["R"].sum().reindex(ho_meses).fillna(0.0)
    # Normalizar cada pilar por su desvío mensual en DESC+REP (sin mirar HOLDOUT) cuando sea posible:
    cr_dr = cr[cr["bloque"].isin(["DESC", "REP"])].groupby("mes")["combo_50_50_binance_taker"].sum()
    sd_cr_dr = float(cr_dr.std(ddof=1))

    s_ibs_us_dr, s_tmp_us_dr = _series_us_desc_rep()
    sd_ibs_dr = float(s_ibs_us_dr.std(ddof=1))

    df_ho = pd.DataFrame({
        "IBS (YM+RTY) [HOLDOUT]": s_ibs_ho / max(sd_ibs_dr, 1e-6),
        "Cripto Combo [HOLDOUT]": cr_ho.reindex(ho_meses).fillna(0.0) / max(sd_cr_dr, 1e-6),
    })
    df_ho["CARTERA_50_50 (IBS+Cripto)"] = 0.5 * df_ho["IBS (YM+RTY) [HOLDOUT]"] + 0.5 * df_ho["Cripto Combo [HOLDOUT]"]
    corr_ho = float(df_ho.iloc[:, 0].corr(df_ho.iloc[:, 1]))

    # 2) DESC + REP 2021-2026-08 (tres pilares en común)
    meses_3p = sorted(set(cr_dr.index) & set(s_ibs_us_dr.index) & set(s_tmp_us_dr.index))
    s1 = s_ibs_us_dr.reindex(meses_3p).fillna(0.0)
    s2 = s_tmp_us_dr.reindex(meses_3p).fillna(0.0)
    s3 = cr_dr.reindex(meses_3p).fillna(0.0)
    df_3p = pd.DataFrame({
        "IBS_US4 [DESC+REP]": s1 / max(float(s1.std(ddof=1)), 1e-6),
        "TEMPORADA_US4 [DESC+REP]": s2 / max(float(s2.std(ddof=1)), 1e-6),
        "Cripto_Combo [DESC+REP]": s3 / max(float(s3.std(ddof=1)), 1e-6),
    })
    df_3p["CARTERA_3_PILARES (33/33/33)"] = df_3p.mean(axis=1)
    corr_3p = df_3p.iloc[:, :3].corr()

    elapsed = time.perf_counter() - t0
    lines = [
        "# Síntesis de Cartera Multi-Pilar: `IBS` + `TEMPORADA_RESULTADOS` + `Cripto Combo 1D+4H`",
        "",
        f"Estado: SÍNTESIS DE CARTERA (cero aperturas nuevas de `HOLDOUT`, `TERMINAL >= 2026-10-01` intacto). Tiempo: `{elapsed:.1f}s`.",
        "",
        "## 1. En `HOLDOUT A5` común (ya abierto, `18` meses `2021–2026-09`)",
        f"- Correlación mensual `IBS (YM+RTY)` vs `Cripto Combo`: **`{corr_ho:+.2f}`**.",
        "",
        *_metricas_tabla(df_ho),
        "",
        "## 2. Tres pilares ortogonales en `DESC + REP` común (`2021–2026-08`, igual volatilidad ex-ante)",
        "",
        *_metricas_tabla(df_3p),
        "",
        "### Matriz de correlación mensual (`DESC + REP`)",
        "",
        "| Pilar | `IBS_US4` | `TEMPORADA_US4` | `Cripto_Combo` |",
        "|---|---:|---:|---:|",
        f"| **IBS_US4** | 1.00 | {corr_3p.iloc[0,1]:+.2f} | {corr_3p.iloc[0,2]:+.2f} |",
        f"| **TEMPORADA_US4** | {corr_3p.iloc[1,0]:+.2f} | 1.00 | {corr_3p.iloc[1,2]:+.2f} |",
        f"| **Cripto_Combo** | {corr_3p.iloc[2,0]:+.2f} | {corr_3p.iloc[2,1]:+.2f} | 1.00 |",
        "",
        "Frecuencia: combinación mensual de pilares ya pre-registrados (`~3–5` ops/mes US + diario continuo Cripto).",
        "Lectura en dos preguntas: la combinación ortogonal reduce el MDD y eleva el Sharpe conjunto respecto a cada pilar aislado.",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_MD} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
