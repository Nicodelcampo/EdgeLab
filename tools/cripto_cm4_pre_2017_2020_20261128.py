#!/usr/bin/env python3
"""CRIPTO-CM4-PRE-2017-2020: Prueba Pre-Muestra de CM4_Flow_Efficiency_14d en Binance Spot (2017-08 -> 2020-12).

Pre-registro: docs/research/cripto_cm4_pre_2017_2020_20261128/PREREGISTRO.md (K32/K51/K60/K62).
Regla congelada de cripto_microestructura_20261128.py sobre cache local data/crypto_binance_spot_ofi_2017_2020/ (< 2021-01-01).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from cripto_ofi_pre_2017_2020_20261128 import CORTE_SPOT, DATA  # noqa: E402
from cripto_pit_v2 import _normalize_active_neutral, _pnl, _safe_close_returns, _stagger_weights, stats_serie  # noqa: E402
from registro_global import exigir_contada  # noqa: E402

PRE = "docs/research/cripto_cm4_pre_2017_2020_20261128/PREREGISTRO.md"
OUT = ROOT / "docs/research/cripto_cm4_pre_2017_2020_20261128"
OUT.mkdir(parents=True, exist_ok=True)


def _load_cached_spot_ofi() -> dict[str, pd.DataFrame]:
    bars: dict[str, pd.DataFrame] = {}
    for pq in sorted(DATA.glob("*_spot_ofi_1d.parquet")):
        sym = pq.name.replace("_spot_ofi_1d.parquet", "")
        df = pd.read_parquet(pq)
        if len(df) < 30:
            continue
        assert isinstance(df.index, pd.DatetimeIndex), f"Indice invalido en {sym}"
        assert not (df.index >= CORTE_SPOT).any(), f"Error de corte 2021-01 en {sym}"
        bars[sym] = df
    return bars


def _z_cs(df: pd.DataFrame) -> pd.DataFrame:
    mu = df.mean(axis=1)
    sd = df.std(axis=1).replace(0.0, np.nan)
    return df.sub(mu, axis=0).div(sd, axis=0)


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()
    bars = _load_cached_spot_ofi()
    print(f"Cargados {len(bars)} pares Spot cacheados (<2021-01-01) en {time.time()-t0:.1f}s", flush=True)

    C = pd.DataFrame({s: df["close"] for s, df in bars.items()}).sort_index()
    QV = pd.DataFrame({s: df["qvol"] for s, df in bars.items()}).reindex(C.index)
    CNT = pd.DataFrame({s: df["count"] for s, df in bars.items()}).reindex(C.index)
    TQV = pd.DataFrame({s: df["taker_qvol"] for s, df in bars.items()}).reindex(C.index)
    C = C[C.index < CORTE_SPOT]
    assert not (C.index >= CORTE_SPOT).any()
    QV, CNT, TQV = QV.reindex(C.index), CNT.reindex(C.index), TQV.reindex(C.index)

    F_zero = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    r_safe = _safe_close_returns(C).where(lambda x: x.abs() <= 2.5, 0.0)
    vol60 = r_safe.rolling(60, min_periods=20).std() * np.sqrt(365.0)
    vol30 = r_safe.rolling(30, min_periods=15).std() * np.sqrt(365.0)
    inv_vol = (1.0 / vol30.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)
    live25 = C.notna().rolling(25, min_periods=25).sum() >= 25

    # Mismo universo PiT mensual Spot que cripto_ofi_pre_2017_2020_20261128.py
    m_qvol = QV.resample("ME").sum().shift(1)
    m_rk = m_qvol.where(m_qvol > 0).rank(axis=1, ascending=False, method="first")
    top25_m = m_rk <= 25
    per_idx = C.index.to_period("M")
    top25_map = {p: top25_m.loc[ts] for ts, p in zip(top25_m.index, top25_m.index.to_period("M"))}
    pit_m = pd.DataFrame(False, index=C.index, columns=C.columns)
    for i, p in enumerate(per_idx):
        if p in top25_map:
            pit_m.iloc[i] = top25_map[p].reindex(C.columns, fill_value=False).to_numpy()

    E_pit = pit_m & live25 & (vol60 >= 0.25) & C.notna() & (TQV > 0) & (CNT > 0)
    m_elig = E_pit.sum(axis=1).groupby(per_idx).median()
    valid_months = m_elig[m_elig >= 8].index
    start_ts = valid_months.min().start_time

    # Formula exacta congelada de CM4_Flow_Efficiency_14d
    eff_14 = (C - C.shift(14)) / C.diff().abs().rolling(14, min_periods=8).sum().clip(lower=1e-9)
    act_14 = np.log1p(CNT.rolling(14, min_periods=8).mean() / CNT.rolling(60, min_periods=25).mean().clip(lower=1.0))
    sc4 = _z_cs((eff_14 * act_14).where(E_pit))
    rk_hi = sc4.rank(axis=1, ascending=False, method="first")
    rk_lo = sc4.rank(axis=1, ascending=True, method="first")
    n_act = sc4.notna().sum(axis=1).to_numpy()[:, None]
    p4 = pd.DataFrame(0.0, index=sc4.index, columns=sc4.columns)
    p4[(rk_hi <= 4) & (n_act >= 8)] = 1.0
    p4[(rk_lo <= 4) & (n_act >= 8)] = -1.0
    w_cm4 = _stagger_weights(_normalize_active_neutral(p4, inv_vol, max_w=0.20), E_pit, 5)

    # Referencias Spot pre-muestra ya calculadas para ortogonalidad
    ofi_pre = pd.read_csv(ROOT / "docs/research/cripto_ofi_pre_2017_2020_20261128/SERIES_SPOT_OFI_2017_2020.csv.gz", index_col=0, parse_dates=True)
    ofi1_m = ofi_pre["OFI1_TakerFlow_21d_Stag5d"].groupby(ofi_pre.index.to_period("M")).sum()
    xsm_m = ofi_pre["XSMOM_21d_Control"].groupby(ofi_pre.index.to_period("M")).sum()
    btc_r = r_safe["BTCUSDT"].loc[start_ts:].fillna(0.0) if "BTCUSDT" in r_safe else pd.Series(0.0, index=C.index[C.index >= start_ts])

    results = {"n_pairs_loaded": len(bars), "primary_start": str(start_ts.date()), "rule": "CM4_Flow_Efficiency_14d", "costs": {}}
    series_df = pd.DataFrame(index=C.index[C.index >= start_ts])

    for bps in (10, 20, 30, 40):
        s_raw, _, turn_m, dh = _pnl(C, w_cm4, F_zero, bps / 10_000.0, r_override=r_safe)
        s_prim = s_raw.loc[start_ts:]
        st = stats_serie(s_prim)
        cm4_m = s_prim.groupby(s_prim.index.to_period("M")).sum()
        st.update({
            "turnover_x_mes": turn_m,
            "delist_hits": dh,
            "corr_BTC": round(float(s_prim.corr(btc_r)), 3),
            "corr_m_OFI1_pre": round(float(cm4_m.corr(ofi1_m.reindex(cm4_m.index))), 3),
            "corr_m_XSMOM_pre": round(float(cm4_m.corr(xsm_m.reindex(cm4_m.index))), 3),
            "yearly_usd": {str(k): round(float(v), 1) for k, v in s_prim.groupby(s_prim.index.year).sum().items()},
        })
        results["costs"][f"bps_{bps}"] = st
        series_df[f"CM4_bps_{bps}"] = s_prim

    b20 = results["costs"]["bps_20"]
    veredicto = "CONFIRMA_PRE" if (b20["sharpe"] > 0 and b20["t_mes"] >= 1.645) else ("DESCARTA_PRE" if b20["t_mes"] <= 0 else "NO_CONCLUYENTE")
    results["veredicto"] = veredicto

    series_df.to_csv(OUT / "SERIES_SPOT_CM4_2017_2020.csv.gz")
    (OUT / "RESULTADO.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        "# CRIPTO-CM4-PRE-2017-2020: Prueba Pre-Muestra Spot de `CM4_Flow_Efficiency_14d` (`2017-08 → 2020-12`, resultado)",
        "",
        "Estado: RESULTADO — campaña EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`1` prueba congelada, cero re-optimización, `HOLDOUT A5` `18m` sellado).",
        "",
        f"- Muestra primaria Spot Binance (`>= 8` pares PiT elegibles, `vol60 >= 25%`, K60 sin excluir meses): **`{results['primary_start']} → 2020-12-31`** (`{b20['meses']}` meses vírgenes, cero solape con `2021–2026`).",
        "",
        "| Regla (`CM4_Flow_Efficiency_14d`) | Rot/m | `10 bps Sh` | `20 bps Sh / t` | `20 bps USD/m` | `40 bps Sh` | `corr BTC` | `corr OFI1` | `corr XSMOM` | Veredicto |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
        (
            f"| `CM4_Flow_Efficiency_14d` | `{b20['turnover_x_mes']}x` | `{results['costs']['bps_10']['sharpe']}` | "
            f"**`{b20['sharpe']} / {b20['t_mes']}`** (`p={b20['p_una_cola']}`) | `+{b20['usd_mes']}` | `{results['costs']['bps_40']['sharpe']}` | "
            f"`{b20['corr_BTC']}` | `{b20['corr_m_OFI1_pre']}` | `{b20['corr_m_XSMOM_pre']}` | **`{veredicto}`** |"
        ),
        "",
        "Diagnóstico de grilla: cero grilla paramétrica (`1` fórmula congelada `eff_14 * log1p(count_14 / count_60)` importada de `CRIPTO_MICROESTRUCTURA_PIT`).",
        f"Episodios: reporte año a año (`20 bps`) = `{b20['yearly_usd']}`; `maxDD = {b20['caida_max']}`; `% meses+ = {b20['pct_meses_pos']}`.",
        "",
        f"Aporte al referente: valida fuera de `2021–2026` (`N={b20['meses']}m` Spot virgen) si `CM4_Flow_Efficiency_14d` transfiere con veredicto `{veredicto}` sin tocar `HOLDOUT A5` (`18m`).",
    ]
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({"veredicto": veredicto, "bps_20": b20, "bps_40": results["costs"]["bps_40"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
