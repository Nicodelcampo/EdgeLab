#!/usr/bin/env python3
"""CRIPTO-OFI-PRE-2017-2020: Confirmacion Pre-Muestra de Flujo Taker (OFI1 y OFI_Canasta) en Binance Spot (2017-08 -> 2020-12).

Pre-registro: docs/research/cripto_ofi_pre_2017_2020_20261128/PREREGISTRO.md (K32/K51/K60/K62).
Reglas congeladas identicas a cripto_ofi_20261127.py sobre ~40 meses virgenes previos a 2021-01-01.
"""
from __future__ import annotations

import concurrent.futures
import io
import json
import sys
import time
import zipfile
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from cripto_pit_v2 import _get, _normalize_active_neutral, _pnl, _safe_close_returns, _stagger_weights, stats_serie  # noqa: E402
from registro_global import exigir_contada  # noqa: E402

PRE = "docs/research/cripto_ofi_pre_2017_2020_20261128/PREREGISTRO.md"
DATA = ROOT / "data/crypto_binance_spot_ofi_2017_2020"
DATA.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "docs/research/cripto_ofi_pre_2017_2020_20261128"
OUT.mkdir(parents=True, exist_ok=True)

VIS = "https://data.binance.vision"
MESES = pd.period_range("2017-08", "2020-12", freq="M").strftime("%Y-%m").tolist()
CORTE_SPOT = pd.Timestamp("2021-01-01")
STABLES = {"TUSDUSDT", "PAXUSDT", "USDCUSDT", "USDSUSDT", "BUSDUSDT", "SUSDUSDT", "USDSBUSDT", "DAIUSDT", "EURUSDT", "GBPUSDT"}

CANDIDATOS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "BCCUSDT", "NEOUSDT", "LTCUSDT", "QTUMUSDT", "ADAUSDT", "XRPUSDT", "EOSUSDT",
    "IOTAUSDT", "XLMUSDT", "ONTUSDT", "TRXUSDT", "ETCUSDT", "ICXUSDT", "VENUSDT", "NULSUSDT", "VETUSDT", "BCHABCUSDT",
    "BCHSVUSDT", "LINKUSDT", "WAVESUSDT", "BTTUSDT", "ONGUSDT", "HOTUSDT", "ZILUSDT", "ZRXUSDT", "FETUSDT", "BATUSDT",
    "XMRUSDT", "ZECUSDT", "IOSTUSDT", "CELRUSDT", "DASHUSDT", "NANOUSDT", "OMGUSDT", "THETAUSDT", "ENJUSDT", "MITHUSDT",
    "MATICUSDT", "ATOMUSDT", "TFUELUSDT", "ONEUSDT", "FTMUSDT", "ALGOUSDT", "DOGEUSDT", "GTOUSDT", "MFTUSDT", "DOCKUSDT",
    "WANUSDT", "FUNUSDT", "CVCUSDT", "KEYUSDT", "DENTUSDT", "ANKRUSDT", "WINUSDT", "COSUSDT", "COCOSUSDT", "PERLUSDT",
    "ERDUSDT", "TOMOUSDT", "PHBUSDT", "NPXSUSDT", "STORMUSDT",
    # Listados 2019-2020 Spot
    "SOLUSDT", "DOTUSDT", "AVAXUSDT", "UNIUSDT", "AAVEUSDT", "SXPUSDT", "KAVAUSDT", "BANDUSDT", "RUNEUSDT", "COMPUSDT",
    "SNXUSDT", "MKRUSDT", "CRVUSDT", "SUSHIUSDT", "YFIUSDT", "NEARUSDT", "FILUSDT", "XTZUSDT", "HBARUSDT", "CHZUSDT",
    "BCHUSDT", "KNCUSDT", "RLCUSDT", "SRMUSDT", "BALUSDT",
]

# Pesos DESC congelados de docs/research/cripto_ofi_20261127/RESULTADO.json
W_OFI1_FROZEN = 0.5317
W_OFI3_FROZEN = 0.4683


def _dl_spot_ofi(args: tuple[str, str]) -> tuple[str, pd.DataFrame | None]:
    sym, ym = args
    b = _get(f"{VIS}/data/spot/monthly/klines/{sym}/1d/{sym}-1d-{ym}.zip", timeout=12)
    if b is None:
        return sym, None
    try:
        z = zipfile.ZipFile(io.BytesIO(b))
        raw = pd.read_csv(z.open(z.namelist()[0]), header=None)
        if not str(raw.iloc[0, 0]).isdigit():
            raw = raw.iloc[1:].reset_index(drop=True)
        # 0=open_time, 1..4=ohlc, 7=qvol, 8=count, 10=taker_buy_qvol
        df = pd.DataFrame({
            "t": pd.to_numeric(raw.iloc[:, 0], errors="coerce"),
            "open": pd.to_numeric(raw.iloc[:, 1], errors="coerce"),
            "high": pd.to_numeric(raw.iloc[:, 2], errors="coerce"),
            "low": pd.to_numeric(raw.iloc[:, 3], errors="coerce"),
            "close": pd.to_numeric(raw.iloc[:, 4], errors="coerce"),
            "qvol": pd.to_numeric(raw.iloc[:, 7], errors="coerce"),
            "count": pd.to_numeric(raw.iloc[:, 8], errors="coerce"),
            "taker_qvol": pd.to_numeric(raw.iloc[:, 10], errors="coerce"),
        }).dropna()
        return sym, df
    except Exception:
        return sym, None


def load_spot_ofi_universe() -> dict[str, pd.DataFrame]:
    syms = [s for s in dict.fromkeys(CANDIDATOS) if s not in STABLES]
    bars: dict[str, pd.DataFrame] = {}
    todo = []
    for sym in syms:
        pq = DATA / f"{sym}_spot_ofi_1d.parquet"
        if pq.exists():
            df = pd.read_parquet(pq)
            assert not (df.index >= CORTE_SPOT).any(), f"Error de corte 2021-01 en {sym}"
            if len(df) >= 30:
                bars[sym] = df
            continue
        for ym in MESES:
            todo.append((sym, ym))

    if todo:
        print(f"Descargando Spot OFI 2017-08..2020-12 ({len(todo)} archivos mensuales en 32 hilos)...", flush=True)
        acc: dict[str, list[pd.DataFrame]] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=32) as ex:
            for sym, part in ex.map(_dl_spot_ofi, todo):
                if part is not None and len(part):
                    acc.setdefault(sym, []).append(part)
        for sym in syms:
            pq = DATA / f"{sym}_spot_ofi_1d.parquet"
            if pq.exists():
                continue
            parts = acc.get(sym, [])
            if not parts:
                pd.DataFrame(columns=["open", "high", "low", "close", "qvol", "count", "taker_qvol"]).to_parquet(pq)
                continue
            df = pd.concat(parts, ignore_index=True).drop_duplicates("t").sort_values("t")
            df["dt"] = pd.to_datetime(df["t"].astype("int64"), unit="ms", utc=True).dt.tz_localize(None).dt.normalize()
            df = df[df["dt"] < CORTE_SPOT].drop_duplicates("dt").set_index("dt")[["open", "high", "low", "close", "qvol", "count", "taker_qvol"]]
            assert not (df.index >= CORTE_SPOT).any()
            df.to_parquet(pq)
            if len(df) >= 30:
                bars[sym] = df
    return bars


def _phi(z: float) -> float:
    return 0.5 * (1.0 + erf(z / sqrt(2.0)))


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()
    bars = load_spot_ofi_universe()
    print(f"Cargados {len(bars)} pares Spot OFI 2017-2020 ({time.time()-t0:.1f}s)", flush=True)

    C = pd.DataFrame({s: df["close"] for s, df in bars.items()}).sort_index()
    QV = pd.DataFrame({s: df["qvol"] for s, df in bars.items()}).reindex(C.index)
    CNT = pd.DataFrame({s: df["count"] for s, df in bars.items()}).reindex(C.index)
    TQV = pd.DataFrame({s: df["taker_qvol"] for s, df in bars.items()}).reindex(C.index)
    C = C[C.index < CORTE_SPOT]
    QV, CNT, TQV = QV.reindex(C.index), CNT.reindex(C.index), TQV.reindex(C.index)

    F_zero = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    r_safe = _safe_close_returns(C).where(lambda x: x.abs() <= 2.5, 0.0)
    vol60 = r_safe.rolling(60, min_periods=20).std() * np.sqrt(365.0)
    vol30 = r_safe.rolling(30, min_periods=15).std() * np.sqrt(365.0)
    inv_vol = (1.0 / vol30.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)
    live25 = C.notna().rolling(25, min_periods=25).sum() >= 25

    # Universo PiT causal mensual: top-25 quote_volume del mes calendario PREVIO (shift(1))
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
    n_elig_dia = E_pit.sum(axis=1)
    m_elig = n_elig_dia.groupby(per_idx).median()
    valid_months = m_elig[m_elig >= 8].index
    start_ts = valid_months.min().start_time
    print(f"Primer mes primario con >=8 pares elegibles: {valid_months.min()} ({len(valid_months)} meses hasta 2020-12)", flush=True)

    ofi = ((2.0 * TQV - QV) / QV.clip(lower=1e-6)).clip(-1.0, 1.0)
    avg_sz = np.log((QV / CNT.clip(lower=1.0)).clip(lower=1.0))

    ofi21 = (ofi.rolling(21, min_periods=10).mean() / ofi.rolling(21, min_periods=10).std().clip(lower=1e-4)).where(E_pit)
    rk1 = ofi21.rank(axis=1, ascending=False, method="first")
    n1 = ofi21.notna().sum(axis=1).to_numpy()[:, None]
    p1 = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    p1[(rk1 <= 4) & (n1 >= 8)] = 1.0
    p1[(rk1 >= n1 - 3) & (n1 >= 8)] = -1.0
    w_ofi1 = _stagger_weights(_normalize_active_neutral(p1, inv_vol, max_w=0.20), E_pit, 5)

    sz_rk = avg_sz.where(E_pit).rank(axis=1, pct=True)
    wf14 = ((ofi * sz_rk).rolling(14, min_periods=8).mean() / ofi.rolling(14, min_periods=8).std().clip(lower=1e-4)).where(E_pit)
    rk3 = wf14.rank(axis=1, ascending=False, method="first")
    n3 = wf14.notna().sum(axis=1).to_numpy()[:, None]
    p3 = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    p3[(rk3 <= 4) & (n3 >= 8)] = 1.0
    p3[(rk3 >= n3 - 3) & (n3 >= 8)] = -1.0
    w_ofi3 = _stagger_weights(_normalize_active_neutral(p3, inv_vol, max_w=0.20), E_pit, 5)

    # Control XSMOM 21d
    r21 = (C / C.shift(21) - 1.0).where(E_pit)
    rkx = r21.rank(axis=1, ascending=False, method="first")
    nx = r21.notna().sum(axis=1).to_numpy()[:, None]
    px = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    px[(rkx <= 4) & (nx >= 8)] = 1.0
    px[(rkx >= nx - 3) & (nx >= 8)] = -1.0
    w_xsmom = _stagger_weights(_normalize_active_neutral(px, inv_vol, max_w=0.20), E_pit, 5)

    # Lectura de HOLDOUT A5 18m (ya abierto) para Stouffer pre + HO
    hm = pd.read_csv(ROOT / "docs/research/holdout_a5_nocme_20261127/SERIES_HOLDOUT_A5_NOCME_MENSUAL.csv.gz", index_col=0)
    ho = hm[hm["bloque"] == "HOLDOUT"]
    t_ho = {}
    for k_ho in ("OFI1_TakerFlow_21d_Stag5d", "Cripto_OFI_Canasta"):
        s_ho = ho[k_ho].dropna()
        t_ho[k_ho] = float(s_ho.mean() / (s_ho.std(ddof=1) / np.sqrt(len(s_ho))))

    btc_r = r_safe["BTCUSDT"].loc[start_ts:].fillna(0.0) if "BTCUSDT" in r_safe else pd.Series(0.0, index=C.index[C.index >= start_ts])

    results = {"n_pairs_loaded": len(bars), "primary_start": str(start_ts.date()), "rules": {}, "stouffer": {}}
    series_df = pd.DataFrame(index=C.index[C.index >= start_ts])

    pnl_by_bps = {bps: {} for bps in (10, 20, 30, 40)}
    for name, W in (("OFI1_TakerFlow_21d_Stag5d", w_ofi1), ("OFI3_WhaleFlow_14d_Stag5d", w_ofi3), ("XSMOM_21d_Control", w_xsmom)):
        results["rules"][name] = {}
        for bps in (10, 20, 30, 40):
            s_raw, _, turn_m, dh = _pnl(C, W, F_zero, bps / 10_000.0, r_override=r_safe)
            s_prim = s_raw.loc[start_ts:]
            pnl_by_bps[bps][name] = s_prim
            st = stats_serie(s_prim)
            st_18_20 = stats_serie(s_prim.loc[s_prim.index >= "2018-01-01"])
            st.update({
                "turnover_x_mes": turn_m,
                "delist_hits": dh,
                "corr_BTC": round(float(s_prim.corr(btc_r)), 3),
                "sub_2018_2020": st_18_20,
                "yearly_usd": {str(k): round(float(v), 1) for k, v in s_prim.groupby(s_prim.index.year).sum().items()},
            })
            results["rules"][name][f"bps_{bps}"] = st
        series_df[name] = pnl_by_bps[20][name]

    # Canasta OFI congelada con pesos DESC 0.5317 / 0.4683
    results["rules"]["OFI_Canasta_InvVol"] = {}
    for bps in (10, 20, 30, 40):
        s_can = W_OFI1_FROZEN * pnl_by_bps[bps]["OFI1_TakerFlow_21d_Stag5d"] + W_OFI3_FROZEN * pnl_by_bps[bps]["OFI3_WhaleFlow_14d_Stag5d"]
        pnl_by_bps[bps]["OFI_Canasta_InvVol"] = s_can
        st = stats_serie(s_can)
        st.update({
            "corr_BTC": round(float(s_can.corr(btc_r)), 3),
            "sub_2018_2020": stats_serie(s_can.loc[s_can.index >= "2018-01-01"]),
            "yearly_usd": {str(k): round(float(v), 1) for k, v in s_can.groupby(s_can.index.year).sum().items()},
        })
        results["rules"]["OFI_Canasta_InvVol"][f"bps_{bps}"] = st
    series_df["OFI_Canasta_InvVol"] = pnl_by_bps[20]["OFI_Canasta_InvVol"]

    # Correlacion mensual con XSMOM en 2017-2020
    xm_m = series_df["XSMOM_21d_Control"].groupby(series_df.index.to_period("M")).sum()
    for name in ("OFI1_TakerFlow_21d_Stag5d", "OFI3_WhaleFlow_14d_Stag5d", "OFI_Canasta_InvVol"):
        nm = series_df[name].groupby(series_df.index.to_period("M")).sum()
        results["rules"][name]["bps_20"]["corr_m_XSMOM_pre"] = round(float(nm.corr(xm_m)), 3)

    # Stouffer pre-muestra + HOLDOUT A5 18m (sobre las 2 pruebas primarias)
    for k_pre, k_ho in (("OFI1_TakerFlow_21d_Stag5d", "OFI1_TakerFlow_21d_Stag5d"), ("OFI_Canasta_InvVol", "Cripto_OFI_Canasta")):
        st20 = results["rules"][k_pre]["bps_20"]
        n_pre = int(st20["meses"])
        z_pre = float(st20["t_mes"])
        z_ho = t_ho[k_ho]
        z_comb = (sqrt(n_pre) * z_pre + sqrt(18) * z_ho) / sqrt(n_pre + 18)
        p_comb = 1.0 - _phi(z_comb)
        pos_18_20 = st20["sub_2018_2020"]["t_mes"] > 0
        ver = "CONFIRMA" if (z_pre > 0 and z_comb >= 1.96 and pos_18_20) else ("DESCARTA" if (z_pre <= 0 or z_comb < 1.0) else "NO_CONCLUYENTE")
        results["stouffer"][k_pre] = {
            "n_pre": n_pre,
            "z_pre": round(z_pre, 3),
            "n_ho": 18,
            "z_ho": round(z_ho, 3),
            "n_total_limpio": n_pre + 18,
            "z_stouffer_comb": round(z_comb, 3),
            "p_una_cola": round(p_comb, 5),
            "pos_2018_2020": bool(pos_18_20),
            "veredicto": ver,
        }

    series_df.to_csv(OUT / "SERIES_SPOT_OFI_2017_2020.csv.gz")
    (OUT / "RESULTADO.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        "# CRIPTO-OFI-PRE-2017-2020: Confirmación Pre-Muestra Spot (`2017-08 → 2020-12`, resultado)",
        "",
        "Estado: RESULTADO — campaña EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas primarias, cero re-optimización).",
        "",
        f"- Muestra primaria Spot Binance (`>= 8` pares PiT elegibles, `vol60 >= 25%`, K60 sin excluir meses): **`{results['primary_start']} → 2020-12-31`** (`{results['stouffer']['OFI_Canasta_InvVol']['n_pre']}` meses vírgenes, cero solape con `2021–2026`).",
        "",
        "| Regla (20 bps RT Spot) | `Pre Sh / t` | `Sub 2018–2020 Sh / t` | `40 bps Sh` | `corr XSMOM` | `z HO (18m)` | `z Stouffer (N={n_tot})` | `p` 1-cola | Veredicto |".format(
            n_tot=results["stouffer"]["OFI_Canasta_InvVol"]["n_total_limpio"]
        ),
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for k_pre in ("OFI1_TakerFlow_21d_Stag5d", "OFI_Canasta_InvVol"):
        r20 = results["rules"][k_pre]["bps_20"]
        r40 = results["rules"][k_pre]["bps_40"]
        s18 = r20["sub_2018_2020"]
        sf = results["stouffer"][k_pre]
        md.append(
            f"| `{k_pre}` | `{r20['sharpe']} / {r20['t_mes']}` | `{s18['sharpe']} / {s18['t_mes']}` | `{r40['sharpe']}` | "
            f"`{r20['corr_m_XSMOM_pre']}` | `{sf['z_ho']}` | **`{sf['z_stouffer_comb']}`** | `{sf['p_una_cola']}` | **`{sf['veredicto']}`** |"
        )
    o3 = results["rules"]["OFI3_WhaleFlow_14d_Stag5d"]["bps_20"]
    xm = results["rules"]["XSMOM_21d_Control"]["bps_20"]
    md.extend([
        "",
        f"- Controles descriptivos `2017–2020` (`20 bps`): `OFI3_WhaleFlow_14d_Stag5d` `Sh={o3['sharpe']} (t={o3['t_mes']})`; `XSMOM_21d_Control` `Sh={xm['sharpe']} (t={xm['t_mes']})`.",
        "",
        "Diagnóstico de grilla: cero grilla paramétrica (`2` series congeladas de `CRIPTO_ORDERFLOW_PIT` evaluadas en Binance Spot `2017–2020`).",
        f"Episodios: reporte año a año `OFI1` = `{results['rules']['OFI1_TakerFlow_21d_Stag5d']['bps_20']['yearly_usd']}`; `OFI_Canasta` = `{results['rules']['OFI_Canasta_InvVol']['bps_20']['yearly_usd']}`.",
        "",
        "Aporte al referente: multiplica `N` limpio de `CRIPTO_OFI` de `18m` a `{n}` meses combinando Spot `2017–2020` + `HOLDOUT A5` `18m` sin esperar forward.".format(
            n=results["stouffer"]["OFI_Canasta_InvVol"]["n_total_limpio"]
        ),
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({"stouffer": results["stouffer"], "OFI1_20": results["rules"]["OFI1_TakerFlow_21d_Stag5d"]["bps_20"], "Can_20": results["rules"]["OFI_Canasta_InvVol"]["bps_20"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
