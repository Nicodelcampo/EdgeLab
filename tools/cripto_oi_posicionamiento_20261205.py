#!/usr/bin/env python3
"""CRIPTO_OI_POSICIONAMIENTO: Open Interest + Top-Trader L/S + Retail Crowding en Perpetuos USDT-M PIT (no-OHLC).

Pre-registro: docs/research/cripto_oi_posicionamiento_20261205/PREREGISTRO.md (K51).
Evalúa ESTRICTAMENTE sobre DESC (39m) y REP (12m) entre 2021-12 y 2026-09.
HOLDOUT A5 (18m) y sesiones >= 2026-10-01 permanecen SELLADOS (`NaN` / excluidos).

Uso:
  python -u tools/cripto_oi_posicionamiento_20261205.py
"""
from __future__ import annotations

import io
import json
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from edgelab.holdout import a5_bloque  # noqa: E402
from cripto_pit_v2 import (  # noqa: E402
    CORTE,
    CORTE_TS,
    TRADFI_EXCLUDE,
    VIS,
    _normalize_active_neutral,
    _pnl,
    _safe_close_returns,
    fetch_all_pit_fast,
    stats_serie,
)
from registro_global import exigir_contada  # noqa: E402

METRICS_DIR = ROOT / "data/crypto_binance_pit_metrics_w1"
METRICS_DIR.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "docs/research/cripto_oi_posicionamiento_20261205"
OUT.mkdir(parents=True, exist_ok=True)

METRIC_COLS = [
    "sum_open_interest",
    "sum_open_interest_value",
    "count_toptrader_long_short_ratio",
    "sum_toptrader_long_short_ratio",
    "count_long_short_ratio",
    "sum_taker_long_short_vol_ratio",
]
METRICS_START = pd.Timestamp("2021-12-01")


def _z_cs(df: pd.DataFrame) -> pd.DataFrame:
    mu = df.mean(axis=1)
    sd = df.std(axis=1).replace(0.0, np.nan)
    return df.sub(mu, axis=0).div(sd, axis=0)


def _top_bot_pos(score: pd.DataFrame, E: pd.DataFrame, n_leg: int = 4, min_n: int = 8) -> pd.DataFrame:
    sc = score.where(E)
    rk_hi = sc.rank(axis=1, ascending=False, method="first")
    n_ok = sc.notna().sum(axis=1).to_numpy()[:, None]
    pos = pd.DataFrame(0.0, index=sc.index, columns=sc.columns)
    valid_row = n_ok >= int(min_n)
    pos[(rk_hi <= n_leg) & valid_row] = 1.0
    pos[(rk_hi >= n_ok - n_leg + 1) & valid_row] = -1.0
    return pos


def fechas_lunes_metricas(u_top: pd.DataFrame, bars: dict[str, pd.DataFrame]) -> dict[str, list[str]]:
    """Calcula fechas lunes (< CORTE_TS, >= 2021-12-01) sólo en meses DESC/REP + 1 mes de warm-up por símbolo activo."""
    meses_objetivo: set[str] = set()
    for ym in sorted(u_top["mes"].unique()):
        if ym < "2021-12" or ym >= "2026-10":
            continue
        y, m = map(int, ym.split("-"))
        if a5_bloque(y * 10000 + m * 100 + 15) in ("DESC", "REP"):
            meses_objetivo.add(ym)
            p_prev = pd.Period(ym, "M") - 1
            if p_prev.strftime("%Y-%m") >= "2021-12":
                meses_objetivo.add(p_prev.strftime("%Y-%m"))

    sym_dates: dict[str, list[str]] = {}
    for sym, grp in u_top.groupby("simbolo"):
        if not str(sym).isascii() or sym in TRADFI_EXCLUDE:
            continue
        ms_sym = set()
        for ym in grp["mes"].unique():
            p0 = max(pd.Period(ym, "M") - 1, pd.Period("2021-12", "M"))
            p1 = min(pd.Period(ym, "M") + 1, pd.Period("2026-09", "M"))
            for p in pd.period_range(p0, p1, freq="M"):
                s_ym = p.strftime("%Y-%m")
                if s_ym in meses_objetivo:
                    ms_sym.add(s_ym)
        if not ms_sym:
            continue
        fechas = []
        bar_min = bars[sym].index.min().tz_localize(None) if (sym in bars and len(bars[sym])) else METRICS_START
        bar_max = bars[sym].index.max().tz_localize(None) if (sym in bars and len(bars[sym])) else pd.Timestamp("2026-09-30")
        for s_ym in sorted(ms_sym):
            p = pd.Period(s_ym, "M")
            d0 = max(p.to_timestamp(how="start"), METRICS_START, bar_min)
            d1 = min(p.to_timestamp(how="end").normalize(), pd.Timestamp("2026-09-30"), bar_max)
            if d0 > d1:
                continue
            mons = pd.date_range(d0, d1, freq="W-MON")
            for d in mons:
                assert pd.Timestamp(d.tz_localize("UTC")) < CORTE_TS, f"Fecha holdout/terminal detectada: {d}"
                fechas.append(d.strftime("%Y-%m-%d"))
        if fechas:
            sym_dates[sym] = sorted(set(fechas))
    return sym_dates


def _get(url: str, timeout: float = 12) -> tuple[int, bytes]:
    """GET con la biblioteca estándar (sin `requests`, que no está en los locks)."""
    import urllib.error
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "edgelab-research"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""


def _dl_one_metric(session, sym: str, d_str: str) -> tuple[str, str, dict[str, float] | None]:
    url = f"{VIS}/data/futures/um/daily/metrics/{sym}/{sym}-metrics-{d_str}.zip"
    for _ in range(2):
        try:
            code, content = _get(url)
            if code == 404:
                return sym, d_str, None
            if code == 200:
                with zipfile.ZipFile(io.BytesIO(content)) as zf:
                    raw = pd.read_csv(zf.open(zf.namelist()[0]))
                if raw.empty:
                    return sym, d_str, None
                raw = raw.dropna(subset=["sum_open_interest_value"])
                if raw.empty:
                    return sym, d_str, None
                last = raw.iloc[-1]
                row = {c: float(pd.to_numeric(last.get(c), errors="coerce")) for c in METRIC_COLS}
                return sym, d_str, row
        except Exception:
            time.sleep(0.15)
    return sym, d_str, None


def fetch_all_metrics_weekly(sym_dates: dict[str, list[str]]) -> dict[str, pd.DataFrame]:
    """Descarga y cachea snapshots semanales de Binance Vision `daily/metrics` (< 2026-10-01)."""
    out: dict[str, pd.DataFrame] = {}
    todo: list[tuple[str, str]] = []
    for sym, dates in sorted(sym_dates.items()):
        pq = METRICS_DIR / f"{sym}_metrics_w1.parquet"
        if pq.exists():
            df = pd.read_parquet(pq)
            assert not (df.index >= CORTE_TS).any(), f"Holdout breach in {pq}!"
            if len(df):
                out[sym] = df
            continue
        for d in dates:
            todo.append((sym, d))

    if todo:
        print(f"  Descargando {len(todo)} snapshots semanales daily/metrics ({len(sym_dates)} monedas, 48 hilos)...", flush=True)
        sess = None                                      # urllib: una conexión por pedido
        by_sym: dict[str, dict[str, dict[str, float]]] = {}
        hechos = 0
        with ThreadPoolExecutor(max_workers=48) as ex:
            futs = [ex.submit(_dl_one_metric, sess, s, d) for s, d in todo]
            for f in as_completed(futs):
                hechos += 1
                s, d_str, row = f.result()
                if row is not None:
                    by_sym.setdefault(s, {})[d_str] = row
                if hechos % 500 == 0 or hechos == len(todo):
                    print(f"    metrics: {hechos}/{len(todo)} zips", flush=True)

        for sym in sorted(sym_dates):
            pq = METRICS_DIR / f"{sym}_metrics_w1.parquet"
            if pq.exists():
                continue
            rows_dict = by_sym.get(sym, {})
            if not rows_dict:
                pd.DataFrame(columns=METRIC_COLS).to_parquet(pq)
                continue
            df = pd.DataFrame.from_dict(rows_dict, orient="index")
            df.index = pd.to_datetime(df.index, utc=True)
            df = df.sort_index()[METRIC_COLS]
            df = df[df.index < CORTE_TS]
            assert not (df.index >= CORTE_TS).any(), f"Holdout breach in metrics {sym}!"
            df.to_parquet(pq)
            if len(df):
                out[sym] = df
    return out


def construir_pesos_oi(
    C: pd.DataFrame,
    QV: pd.DataFrame,
    OI_VAL: pd.DataFrame,
    TOP_SUM: pd.DataFrame,
    RETAIL_CNT: pd.DataFrame,
    E_hyst: pd.DataFrame,
    inv_vol: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Construye los 4 mecanismos causales OI/TopTrader con rebalanceo semanal cada lunes (0 look-ahead)."""
    oi_ff = OI_VAL.ffill(limit=7)
    top_ff = TOP_SUM.ffill(limit=7)
    ret_ff = RETAIL_CNT.ffill(limit=7)

    log_top = np.log(top_ff.clip(lower=1e-6))
    log_ret = np.log(ret_ff.clip(lower=1e-6))

    # 1) OI1_SmartVsRetail_Div: Top-Traders largos vs Retail crowded corto, suavizado 14d
    raw_div = _z_cs(log_top.where(E_hyst)) - _z_cs(log_ret.where(E_hyst))
    sc1 = raw_div.rolling(14, min_periods=7).mean()

    # 2) OI2_CrowdedRetail_Fade: contrarian de saturación minorista global
    sc2 = -_z_cs(log_ret.where(E_hyst))

    # 3) OI3_OI_Trend_Confirm: expansión OI USD en 14d confirmando dirección del retorno 14d
    ret14 = C / C.shift(14) - 1.0
    doi14 = np.log(oi_ff.clip(lower=1.0)) - np.log(oi_ff.shift(14).clip(lower=1.0))
    sc3 = _z_cs((doi14 * np.sign(ret14)).where(E_hyst))

    # 4) OI4_Leverage_Unwind: alto apalancamiento (OI / volumen 30d) contra retorno 14d
    qv30 = QV.rolling(30, min_periods=10).mean().clip(lower=1e3)
    lev_ratio = np.log((oi_ff / qv30).clip(lower=1e-6))
    sc4 = -_z_cs((lev_ratio * ret14).where(E_hyst))

    scores = {
        "OI1_SmartVsRetail_Div": sc1,
        "OI2_CrowdedRetail_Fade": sc2,
        "OI3_OI_Trend_Confirm": sc3,
        "OI4_Leverage_Unwind": sc4,
    }
    mon_mask = pd.Series(C.index.dayofweek == 0, index=C.index)
    w_map: dict[str, pd.DataFrame] = {}
    for nombre, sc in scores.items():
        pos_mon = _top_bot_pos(sc.loc[mon_mask], E_hyst.loc[mon_mask], n_leg=4, min_n=8)
        w_mon = _normalize_active_neutral(pos_mon, inv_vol.loc[mon_mask], max_w=0.20)
        w_daily = w_mon.reindex(C.index).ffill().fillna(0.0)
        w_map[nombre] = w_daily
    return w_map


def _bh_q(pvals: list[float]) -> list[float]:
    """q de BH: la misma implementación que `tools/run_mini_builder_stop_v4.py::_bh_q` (importada, no copiada)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from run_mini_builder_stop_v4 import _bh_q as bh
    return bh(pvals)


def compute_cripto_oi_daily() -> dict:
    """Descarga métricas semanales PIT y evalúa OI1..OI4 estrictamente en DESC+REP (< 2026-10-01)."""
    u_all = pd.read_csv(ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv")
    u_top = u_all[(u_all["rango"] <= 20) & (u_all["mes"] >= "2020-12")].copy()
    ascii_syms = {s for s in u_top["simbolo"].unique() if str(s).isascii() and s not in TRADFI_EXCLUDE} | {"BTCUSDT"}
    u_dl = u_all[u_all["simbolo"].isin(ascii_syms)].copy()
    bars = {s: df for s, df in fetch_all_pit_fast(u_dl).items() if s in ascii_syms}

    sym_dates = fechas_lunes_metricas(u_top, bars)
    metrics_map = fetch_all_metrics_weekly(sym_dates)

    C = pd.DataFrame({s: df["close"] for s, df in bars.items()}).sort_index()
    F = pd.DataFrame({s: df["funding"] for s, df in bars.items()}).reindex(C.index).fillna(0.0)
    QV = pd.DataFrame({s: df["quote_volume"] for s, df in bars.items()}).reindex(C.index)

    OI_VAL = pd.DataFrame({s: df["sum_open_interest_value"] for s, df in metrics_map.items()}).reindex(C.index)
    TOP_SUM = pd.DataFrame({s: df["sum_toptrader_long_short_ratio"] for s, df in metrics_map.items()}).reindex(C.index)
    RETAIL_CNT = pd.DataFrame({s: df["count_long_short_ratio"] for s, df in metrics_map.items()}).reindex(C.index)

    for df in (C, F, QV, OI_VAL, TOP_SUM, RETAIL_CNT):
        if df.index.tz is not None:
            df.index = df.index.tz_localize(None)
    C = C[C.index < CORTE]
    F = F.reindex(C.index)
    QV = QV.reindex(C.index)
    OI_VAL = OI_VAL.reindex(C.index)
    TOP_SUM = TOP_SUM.reindex(C.index)
    RETAIL_CNT = RETAIL_CNT.reindex(C.index)

    r_safe = _safe_close_returns(C).where(lambda x: x.abs() <= 2.5, 0.0)
    vol60 = r_safe.rolling(60, min_periods=30).std() * np.sqrt(365.0)
    vol30 = r_safe.rolling(30, min_periods=15).std() * np.sqrt(365.0)
    inv_vol = (1.0 / vol30.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)

    mkey = C.index.to_period("M").astype(str)
    top_map = {m: set(g["simbolo"]) for m, g in u_top.groupby("mes")}
    pit_m = pd.DataFrame(False, index=C.index, columns=C.columns)
    for i, m in enumerate(mkey):
        if m in top_map:
            cols_ok = [c for c in top_map[m] if c in pit_m.columns]
            pit_m.iloc[i, pit_m.columns.get_indexer(cols_ok)] = True
    E_hyst = pit_m & (vol60 >= 0.25) & C.notna()

    w_map = construir_pesos_oi(C, QV, OI_VAL, TOP_SUM, RETAIL_CNT, E_hyst, inv_vol)

    idx_eval = C.index[(C.index >= "2022-01-01") & (C.index < CORTE)]
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_eval], index=idx_eval)
    assert not blq.isin(["TERMINAL"]).any(), "TERMINAL breach!"
    btc_eval = r_safe["BTCUSDT"].reindex(idx_eval).fillna(0.0) if "BTCUSDT" in r_safe else pd.Series(0.0, index=idx_eval)

    daily_by_bps = {bps: pd.DataFrame(index=idx_eval) for bps in (10, 20, 30, 40)}
    meta_rules = {}
    for name, W in w_map.items():
        for bps in (10, 20, 30, 40):
            s_raw, _, turn_m, dh = _pnl(C, W, F, bps / 10_000.0, r_override=r_safe)
            daily_by_bps[bps][name] = s_raw.reindex(idx_eval).fillna(0.0)
            if bps == 20:
                meta_rules[name] = {"turnover_x_mes": turn_m, "delist_hits": dh}

    return {
        "n_coins_loaded": len(bars),
        "n_metrics_loaded": len(metrics_map),
        "idx_eval": idx_eval,
        "blq": blq,
        "btc_eval": btc_eval,
        "daily_by_bps": daily_by_bps,
        "meta_rules": meta_rules,
    }


def main() -> None:
    exigir_contada("docs/research/cripto_oi_posicionamiento_20261205/PREREGISTRO.md")
    t0 = time.time()
    core = compute_cripto_oi_daily()
    idx_eval, blq, btc_eval = core["idx_eval"], core["blq"], core["btc_eval"]
    daily_by_bps, meta_rules = core["daily_by_bps"], core["meta_rules"]
    print(f"=== CRIPTO_OI_POSICIONAMIENTO: {core['n_coins_loaded']} monedas + {core['n_metrics_loaded']} metrics ({time.time() - t0:.1f}s) ===", flush=True)

    mask_dr = blq.isin(["DESC", "REP"])
    refs = {}
    for ruta, cols in (
        ("docs/research/cripto_pit_v3_20261127/SERIES_CRIPTO_PIT_V3_DR.csv.gz", ["CR3_XSMOM_21d_Stag5d"]),
        ("docs/research/cripto_ofi_20261127/SERIES_CRIPTO_OFI_DR.csv.gz", ["OFI1_TakerFlow_21d_Stag5d"]),
        ("docs/research/cripto_microestructura_20261128/SERIES_DESC_REP.csv.gz", ["CM4_Flow_Efficiency_14d"]),
    ):
        p = ROOT / ruta
        if p.exists():
            df_r = pd.read_csv(p, index_col=0, parse_dates=True).reindex(idx_eval)
            for c in cols:
                if c in df_r:
                    refs[c] = df_r[c]

    results = {"n_coins_loaded": core["n_coins_loaded"], "n_metrics_loaded": core["n_metrics_loaded"], "rules": {}}
    base_df = pd.DataFrame(index=idx_eval)
    pvals = []
    rule_names = list(daily_by_bps[20].columns)

    for name in rule_names:
        results["rules"][name] = {}
        for bps in (10, 20, 30, 40):
            s = daily_by_bps[bps][name]
            entry = {
                "DESC": stats_serie(s[blq == "DESC"]),
                "REP": stats_serie(s[blq == "REP"]),
                "DESC_REP": stats_serie(s[mask_dr]),
            }
            if bps == 20:
                base_df[name] = s
                results["rules"][name]["turnover_x_mes"] = meta_rules[name]["turnover_x_mes"]
                results["rules"][name]["delist_hits"] = meta_rules[name]["delist_hits"]
                desc_tot = float(s[blq == "DESC"].sum())
                desc_top5 = float(s[blq == "DESC"].nlargest(5).sum())
                results["rules"][name]["top5_days_share_DESC"] = round(desc_top5 / desc_tot, 3) if desc_tot > 1e-6 else 9.99
                m_s = s[mask_dr].groupby(lambda d: d.to_period("M")).sum()
                for ref_c, r_ser in refs.items():
                    m_ref = r_ser.loc[mask_dr].groupby(lambda d: d.to_period("M")).sum()
                    entry[f"corr_m_{ref_c}"] = round(float(m_s.corr(m_ref)), 3)
                entry["beta_BTC"] = round(float((s[mask_dr] / 10_000.0).cov(btc_eval[mask_dr]) / max(btc_eval[mask_dr].var(), 1e-12)), 3)
                pvals.append(float(entry["DESC_REP"]["p_una_cola"]))
            results["rules"][name][f"bps_{bps}"] = entry

    # 5ta prueba: canasta causal elegida estrictamente en DESC
    seleccionadas = {}
    for name in rule_names:
        r20 = results["rules"][name]["bps_20"]["DESC"]
        top5 = results["rules"][name]["top5_days_share_DESC"]
        if r20["usd_mes"] > 0 and top5 < 0.65:
            sd_desc = float(base_df.loc[blq == "DESC", name].std(ddof=1))
            if sd_desc > 0:
                seleccionadas[name] = 1.0 / sd_desc
    if seleccionadas:
        w_sum = sum(seleccionadas.values())
        w_can = {k: v / w_sum for k, v in seleccionadas.items()}
        canasta = sum(base_df[k] * w for k, w in w_can.items())
    else:
        w_can = {}
        canasta = pd.Series(0.0, index=idx_eval)

    c_res = {
        "miembros_DESC": {k: round(v, 3) for k, v in w_can.items()},
        "DESC": stats_serie(canasta[blq == "DESC"]),
        "REP": stats_serie(canasta[blq == "REP"]),
        "DESC_REP": stats_serie(canasta[mask_dr]),
    }
    m_c = canasta[mask_dr].groupby(lambda d: d.to_period("M")).sum()
    for ref_c, r_ser in refs.items():
        m_ref = r_ser.loc[mask_dr].groupby(lambda d: d.to_period("M")).sum()
        c_res[f"corr_m_{ref_c}"] = round(float(m_c.corr(m_ref)), 3)
    pvals.append(float(c_res["DESC_REP"]["p_una_cola"]))
    results["OI_Canasta_InvVol"] = c_res

    qs = _bh_q(pvals)
    results["bh_q_0_10"] = {k: round(float(q), 4) for k, q in zip(rule_names + ["OI_Canasta_InvVol"], qs)}

    out_series = base_df.copy()
    out_series["OI_Canasta_InvVol"] = canasta
    out_series.loc[mask_dr].to_csv(OUT / "SERIES_CRIPTO_OI_DR.csv.gz")
    (OUT / "RESULTADO.json").write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"OI_Canasta_InvVol": c_res, "bh_q_0_10": results["bh_q_0_10"]}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
