"""Mini-Builder Cripto Intradia 4H 100% PIT (CRIPTO_BUILDER_FLUJO_4H).

Evalua flujo de ordenes no-OHLC (taker buy/sell, trade count, volumen firmado,
eficiencia direccional y momentum residual) sobre barras de 4 horas de Binance
USDT-M PIT (< 2026-10-01) usando el Simulador Cripto K28 multi-timeframe con
Signal Netting, seleccion causal por familias y 20 placebos.
"""
from __future__ import annotations

import concurrent.futures
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from cripto_pit_v2 import (  # noqa: E402
    CORTE,
    CORTE_TS,
    DATA as PIT_1D_DIR,
    TRADFI_EXCLUDE,
    VIS,
    _get,
    _safe_close_returns,
    stats_serie,
)
from edgelab.cripto_builder_flujo import (  # noqa: E402
    _assert_sin_terminal,
    _norm_idx,
    _pesos_top_bot,
    _top5_share,
    _z_cs,
)
from edgelab.cripto_builder_v2 import _correr_wf_familia, _seleccionar_por_familia  # noqa: E402
from edgelab.cripto_simulador import simular_cartera_cripto  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

H4_DIR = ROOT / "data/crypto_binance_pit_4h"
H4_DIR.mkdir(parents=True, exist_ok=True)

FAMILIAS_4H: dict[str, tuple[str, ...]] = {
    "H4_EFF_ACTIVITY": (
        "H4_CM4_24b_S6",
        "H4_CM4_42b_S12",
        "H4_EFF_SIGNEDVOL_24b_S6",
        "H4_EFF_OFIACCEL_24b_S12",
    ),
    "H4_XSMOM_OFI": (
        "H4_XSMOM_CNT_24b_S6",
        "H4_XSMOM_CNT_42b_S12",
        "H4_OFI_Z_42b_S12",
        "H4_XSMOM_OFI_42b_S12",
    ),
}


def _dl_one_4h(args: tuple[str, str, str]) -> tuple[str, pd.DataFrame | None]:
    sym, ym, market = args
    u = f"{VIS}/data/{market}/monthly/klines/{sym}/4h/{sym}-4h-{ym}.zip"
    b = _get(u, timeout=15)
    if b is None:
        return sym, None
    try:
        zf = zipfile.ZipFile(io.BytesIO(b))
        raw = pd.read_csv(zf.open(zf.namelist()[0]), header=None)
        if not str(raw.iloc[0, 0]).isdigit():
            raw = raw.iloc[1:].reset_index(drop=True)
        # 0=open_time, 1..4=ohlc, 7=qvol, 8=count, 10=taker_buy_quote_vol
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


def _sym_months_pit_4h(u: pd.DataFrame) -> dict[str, list[str]]:
    u_sub = u[(u["rango"] <= 25) & (u["mes"] >= "2020-11") & (u["mes"] <= "2026-09")]
    p_min = pd.Period("2020-10", "M")
    p_max = pd.Period("2026-09", "M")
    out: dict[str, list[str]] = {}
    for sym, grp in u_sub.groupby("simbolo"):
        if not str(sym).isascii() or sym in TRADFI_EXCLUDE:
            continue
        periods: set[pd.Period] = set()
        for ym in grp["mes"].unique():
            pm = pd.Period(ym, "M")
            for k in (pm - 1, pm, pm + 1):
                if p_min <= k <= p_max:
                    periods.add(k)
        if periods:
            out[str(sym)] = [p.strftime("%Y-%m") for p in sorted(periods)]
    return out


def fetch_all_4h_pit_fast(u: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Descarga y cachea barras 4h+OFI estrictamente < CORTE_TS para el universo PIT<=25."""
    sym_months = _sym_months_pit_4h(u)
    bars: dict[str, pd.DataFrame] = {}
    todo: list[tuple[str, str]] = []
    for sym, ms in sym_months.items():
        pq = H4_DIR / f"{sym}_4h.parquet"
        if pq.exists():
            df = _norm_idx(pd.read_parquet(pq))
            _assert_sin_terminal(df.index)
            if len(df) >= 120:
                bars[sym] = df
            continue
        for ym in ms:
            todo.append((sym, ym, "futures/um"))

    if todo:
        print(f"  Descargando {len(todo)} archivos mensuales klines/4h PIT (32 hilos)...", flush=True)
        acc: dict[str, list[pd.DataFrame]] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=32) as ex:
            for sym, part in ex.map(_dl_one_4h, todo):
                if part is not None and len(part):
                    acc.setdefault(sym, []).append(part)
        for sym in sym_months:
            if sym in bars:
                continue
            pq = H4_DIR / f"{sym}_4h.parquet"
            parts = acc.get(sym, [])
            if not parts:
                pd.DataFrame(columns=["open", "high", "low", "close", "qvol", "count", "taker_qvol"]).to_parquet(pq)
                continue
            k = pd.concat(parts, ignore_index=True).drop_duplicates("t").sort_values("t")
            k["dt"] = pd.to_datetime(k["t"].astype("int64"), unit="ms", utc=True).dt.tz_localize(None)
            k = k[k["dt"] < CORTE_TS.tz_localize(None)].drop_duplicates("dt").set_index("dt")
            k = k[["open", "high", "low", "close", "qvol", "count", "taker_qvol"]]
            _assert_sin_terminal(k.index)
            k.to_parquet(pq)
            if len(k) >= 120:
                bars[sym] = _norm_idx(k)
    return bars


def _elegibilidad_pit_4h(C: pd.DataFrame, QV: pd.DataFrame, u: pd.DataFrame, vol_ann: pd.DataFrame) -> pd.DataFrame:
    mkey = C.index.to_period("M").astype(str)
    top_map = {m: set(g["simbolo"]) for m, g in u.groupby("mes")}
    pit_m = pd.DataFrame(False, index=C.index, columns=C.columns)
    for i, m in enumerate(mkey):
        if m in top_map:
            cols_ok = [c for c in top_map[m] if c in pit_m.columns]
            if cols_ok:
                pit_m.iloc[i, pit_m.columns.get_indexer(cols_ok)] = True

    rk_vol = QV.rolling(180, min_periods=60).mean().rank(axis=1, ascending=False, method="first")
    cand = pit_m & (vol_ann >= 0.25) & C.notna()
    E_hyst = pd.DataFrame(False, index=C.index, columns=C.columns)
    prev = pd.Series(False, index=C.columns)
    for i in range(len(C)):
        rc = cand.iloc[i]
        rr = rk_vol.iloc[i]
        cur = (rc & (rr <= 20)) | (prev & rc & (rr <= 25))
        E_hyst.iloc[i] = cur
        prev = cur
    return E_hyst


def cargar_paneles_4h_pit() -> dict:
    """Construye paneles OHLCV + flujo OFI + funding/6 en barras 4H PIT (< 2026-10-01)."""
    u = pd.read_csv(ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv")
    bars_4h = fetch_all_4h_pit_fast(u)

    C = pd.DataFrame({s: df["close"] for s, df in bars_4h.items()}).sort_index()
    O = pd.DataFrame({s: df["open"] for s, df in bars_4h.items()}).reindex(C.index)
    H = pd.DataFrame({s: df["high"] for s, df in bars_4h.items()}).reindex(C.index)
    L = pd.DataFrame({s: df["low"] for s, df in bars_4h.items()}).reindex(C.index)
    QV = pd.DataFrame({s: df["qvol"] for s, df in bars_4h.items()}).reindex(C.index)
    CNT = pd.DataFrame({s: df["count"] for s, df in bars_4h.items()}).reindex(C.index)
    TQV = pd.DataFrame({s: df["taker_qvol"] for s, df in bars_4h.items()}).reindex(C.index)

    _assert_sin_terminal(C.index)
    C = C[C.index < CORTE]
    O, H, L = O.reindex(C.index), H.reindex(C.index), L.reindex(C.index)
    QV, CNT, TQV = QV.reindex(C.index), CNT.reindex(C.index), TQV.reindex(C.index)

    # Funding diario cacheado repartido en 6 barras 4H/dia
    days_4h = C.index.normalize()
    f_cols = {}
    for sym in C.columns:
        pq1 = PIT_1D_DIR / f"{sym}_1d_funding.parquet"
        if pq1.exists():
            d1 = _norm_idx(pd.read_parquet(pq1))
            if "funding" in d1.columns and len(d1):
                s_f = d1["funding"].reindex(days_4h).fillna(0.0).to_numpy() / 6.0
                f_cols[sym] = s_f
    F = pd.DataFrame(f_cols, index=C.index).reindex(columns=C.columns, fill_value=0.0)

    r_safe = _safe_close_returns(C, max_gap=18).where(lambda x: x.abs() <= 1.5, 0.0)
    bpd_ann = np.sqrt(365.0 * 6.0)
    vol360 = r_safe.rolling(360, min_periods=120).std() * bpd_ann
    vol180 = r_safe.rolling(180, min_periods=60).std() * bpd_ann
    inv_vol = (1.0 / vol180.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)
    E_hyst = _elegibilidad_pit_4h(C, QV, u, vol360)

    return {
        "n_coins": len(bars_4h),
        "O": O,
        "H": H,
        "L": L,
        "C": C,
        "F": F,
        "QV": QV,
        "CNT": CNT,
        "TQV": TQV,
        "r_safe": r_safe,
        "inv_vol": inv_vol,
        "E_hyst": E_hyst,
    }


def calcular_bloques_4h(
    C: pd.DataFrame,
    QV: pd.DataFrame,
    CNT: pd.DataFrame,
    TQV: pd.DataFrame,
    E_hyst: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Construye rasgos causales 4H sin inversion de signo en multiplicadores positivos."""
    _assert_sin_terminal(C.index)
    qv_pos = QV.clip(lower=1e-6)
    cnt_pos = CNT.clip(lower=1.0)
    r_causal = C.pct_change(fill_method=None).where(lambda x: x.abs() <= 1.5, 0.0)
    vol90 = r_causal.rolling(90, min_periods=45).std().clip(lower=0.002)

    ofi = ((2.0 * TQV - QV) / qv_pos).clip(-1.0, 1.0)
    ofi_z42 = ofi.rolling(42, min_periods=21).mean() / ofi.rolling(42, min_periods=21).std().clip(lower=1e-4)
    ofi_accel = ofi.rolling(12, min_periods=6).mean() - ofi.rolling(48, min_periods=24).mean()

    cnt_ratio_24 = np.log1p(
        (cnt_pos.rolling(24, min_periods=12).mean() / cnt_pos.rolling(180, min_periods=60).mean().clip(lower=1.0)).clip(lower=0.0)
    )
    cnt_ratio_42 = np.log1p(
        (cnt_pos.rolling(42, min_periods=21).mean() / cnt_pos.rolling(180, min_periods=60).mean().clip(lower=1.0)).clip(lower=0.0)
    )
    signed_vol24 = (
        ofi * np.log1p((qv_pos / qv_pos.rolling(180, min_periods=60).mean().clip(lower=1.0)).clip(lower=0.0))
    ).rolling(24, min_periods=12).mean()

    eff24 = (C - C.shift(24)) / C.diff().abs().rolling(24, min_periods=12).sum().clip(lower=1e-9)
    eff42 = (C - C.shift(42)) / C.diff().abs().rolling(42, min_periods=21).sum().clip(lower=1e-9)
    xsm24 = C.pct_change(24, fill_method=None) / vol90
    xsm42 = C.pct_change(42, fill_method=None) / vol90

    return {
        "ofi_z42": ofi_z42,
        "ofi_accel": ofi_accel,
        "cnt_ratio_24": cnt_ratio_24,
        "cnt_ratio_42": cnt_ratio_42,
        "signed_vol24": signed_vol24,
        "eff24": eff24,
        "eff42": eff42,
        "xsm24": xsm24,
        "xsm42": xsm42,
    }


def generar_pesos_4h(
    C: pd.DataFrame,
    QV: pd.DataFrame,
    CNT: pd.DataFrame,
    TQV: pd.DataFrame,
    E_hyst: pd.DataFrame,
    inv_vol: pd.DataFrame,
    k_side: int = 4,
    min_n: int = 10,
) -> dict[str, pd.DataFrame]:
    """Construye las matrices de pesos 4H causales para los 8 candidatos de 2 familias."""
    b = calcular_bloques_4h(C, QV, CNT, TQV, E_hyst)
    z_sv24 = _z_cs(b["signed_vol24"].where(E_hyst))
    z_eff24 = _z_cs(b["eff24"].where(E_hyst))
    z_acc = _z_cs(b["ofi_accel"].where(E_hyst))
    z_oz42 = _z_cs(b["ofi_z42"].where(E_hyst))
    z_xs42 = _z_cs(b["xsm42"].where(E_hyst))

    recetas: list[tuple[str, pd.DataFrame, int]] = [
        ("H4_CM4_24b_S6", _z_cs((b["eff24"] * b["cnt_ratio_24"]).where(E_hyst)), 6),
        ("H4_CM4_42b_S12", _z_cs((b["eff42"] * b["cnt_ratio_42"]).where(E_hyst)), 12),
        ("H4_EFF_SIGNEDVOL_24b_S6", z_sv24 + z_eff24, 6),
        ("H4_EFF_OFIACCEL_24b_S12", z_acc + z_eff24, 12),
        ("H4_XSMOM_CNT_24b_S6", _z_cs((b["xsm24"] * b["cnt_ratio_24"]).where(E_hyst)), 6),
        ("H4_XSMOM_CNT_42b_S12", _z_cs((b["xsm42"] * b["cnt_ratio_42"]).where(E_hyst)), 12),
        ("H4_OFI_Z_42b_S12", z_oz42, 12),
        ("H4_XSMOM_OFI_42b_S12", z_xs42 + z_oz42, 12),
    ]
    return {
        cname: _pesos_top_bot(sc, E_hyst, inv_vol, k_side=k_side, min_n=min_n, k_stag=k_stag)
        for cname, sc, k_stag in recetas
    }


def _evaluar_4h_en_simulador(
    paneles: dict,
    W: pd.DataFrame,
    idx_eval: pd.DatetimeIndex,
    blq: pd.Series,
    mask_dr: pd.Series,
    active_mask: pd.Series | None = None,
    perfil: str = "binance_taker",
    capital_usd: float = 10_000.0,
) -> dict:
    sim = simular_cartera_cripto(
        paneles["O"],
        paneles["H"],
        paneles["L"],
        paneles["C"],
        paneles["QV"],
        paneles["F"],
        W,
        perfil=perfil,
        capital_usd=capital_usd,
        dinamico=True,
        r_override=paneles["r_safe"],
    )
    pnl_d = sim["pnl_neto"].resample("D").sum()
    use_mask = mask_dr if active_mask is None else (mask_dr & active_mask)
    pnl_dr = pnl_d.reindex(idx_eval).where(use_mask, np.nan)
    return {
        "pnl_dr": pnl_dr,
        "DESC": stats_serie(pnl_dr[blq == "DESC"]),
        "REP": stats_serie(pnl_dr[blq == "REP"]),
        "DESC_REP": stats_serie(pnl_dr[use_mask]),
        "turnover_x_mes": sim["turnover_x_mes"],
        "delist_hits": sim["delist_hits"],
        "maker_fill_rate": sim["maker_fill_rate"],
        "avg_cost_bps_rt": sim["avg_cost_bps_rt"],
        "max_squeeze_usd": sim["max_squeeze_usd"],
        "mdd_intradia_usd": sim["mdd_intradia_usd"],
    }


def ejecutar_builder_4h(
    paneles: dict,
    min_train_m: int = 12,
    min_sh: float = 0.20,
    n_placebo: int = 20,
    seed: int = 42,
    fecha_inicio: str = "2021-01-01",
    perfiles: tuple[str, ...] = ("binance_taker", "binance_bnb_postonly", "lighter_postonly", "stress_40bps"),
) -> dict:
    """Corre 8 candidatos 4H, H4_WF_FAMILIA_NET, H4_ENS_FAMILIA_NET y 20 placebos en simulador K28."""
    C = paneles["C"]
    _assert_sin_terminal(C.index)
    dias_todos = C.index.normalize().unique().sort_values()
    idx_eval = dias_todos[(dias_todos >= fecha_inicio) & (dias_todos < CORTE)]
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_eval], index=idx_eval)
    assert not blq.isin(["TERMINAL"]).any(), "Brecha TERMINAL detectada!"
    mask_dr = blq.isin(["DESC", "REP"])

    pesos = generar_pesos_4h(C, paneles["QV"], paneles["CNT"], paneles["TQV"], paneles["E_hyst"], paneles["inv_vol"])

    cand_d_taker = pd.DataFrame(index=idx_eval)
    cand_meta = {}
    for cname, W in pesos.items():
        ev = _evaluar_4h_en_simulador(paneles, W, idx_eval, blq, mask_dr, perfil="binance_taker")
        cand_d_taker[cname] = ev["pnl_dr"]
        cand_meta[cname] = {k: v for k, v in ev.items() if k != "pnl_dr"}

    # 1. H4_WF_FAMILIA_NET
    wf_no_net, hist_wf = _correr_wf_familia(cand_d_taker, blq, min_train_m=min_train_m, min_sh=min_sh, familias=FAMILIAS_4H)
    W_wf_net = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    p_4h = C.index.to_period("M")
    d_4h = C.index.normalize()
    wf_act_eval = pd.Series(False, index=idx_eval)
    for item in hist_wf:
        p = pd.Period(item["mes"], freq="M")
        w = item["elegidos"]
        m_eval = (idx_eval.to_period("M") == p) & mask_dr
        wf_act_eval.loc[m_eval] = True
        if w:
            m_bar = d_4h.isin(idx_eval[m_eval]) & (p_4h == p)
            W_wf_net.loc[m_bar] = sum(float(wt) * pesos[c].loc[m_bar] for c, wt in w.items())

    # 2. H4_ENS_FAMILIA_NET
    desc_periods = sorted({p for p, g in blq[blq == "DESC"].groupby(blq[blq == "DESC"].index.to_period("M")) if len(g) > 0})
    cand_m_desc = cand_d_taker[blq == "DESC"].groupby(cand_d_taker[blq == "DESC"].index.to_period("M")).sum()
    ens_w = _seleccionar_por_familia(cand_m_desc, cand_d_taker[blq == "DESC"], desc_periods, min_sh=min_sh, familias=FAMILIAS_4H)
    W_ens_net = sum(float(wt) * pesos[c] for c, wt in ens_w.items()) if ens_w else pd.DataFrame(0.0, index=C.index, columns=C.columns)

    evals: dict[str, dict] = {"H4_WF_FAMILIA_NET": {}, "H4_ENS_FAMILIA_NET": {}}
    for nombre, (W_obj, amask) in (
        ("H4_WF_FAMILIA_NET", (W_wf_net, wf_act_eval)),
        ("H4_ENS_FAMILIA_NET", (W_ens_net, None)),
    ):
        evals[nombre] = {
            pf: _evaluar_4h_en_simulador(paneles, W_obj, idx_eval, blq, mask_dr, active_mask=amask, perfil=pf)
            for pf in perfiles
        }

    # 3. 20 placebos mensuales WF por familia
    rng = np.random.default_rng(seed)
    p_eval = idx_eval.to_period("M")
    meses_unicos = sorted(p_eval[mask_dr].unique())
    placebo_sh: list[float] = []
    for _ in range(n_placebo):
        flips = {p: float(rng.choice([-1.0, 1.0])) for p in meses_unicos}
        day_sign = pd.Series([flips.get(p, 1.0) for p in p_eval], index=idx_eval)
        wf_p, _ = _correr_wf_familia(cand_d_taker.mul(day_sign, axis=0), blq, min_train_m=min_train_m, min_sh=min_sh, familias=FAMILIAS_4H)
        placebo_sh.append(float(stats_serie(wf_p[mask_dr])["sharpe"]))

    sh_wf = float(evals["H4_WF_FAMILIA_NET"]["binance_taker"]["DESC_REP"]["sharpe"])
    n_ge = sum(1 for s in placebo_sh if s >= sh_wf)
    p_placebo_wf = round((n_ge + 1.0) / (len(placebo_sh) + 1.0), 4)

    return {
        "idx_eval": idx_eval,
        "blq": blq,
        "mask_dr": mask_dr,
        "evals": evals,
        "cand_d_taker": cand_d_taker,
        "cand_meta": cand_meta,
        "wf_seleccion_mensual": hist_wf,
        "wf_no_net_DR": stats_serie(wf_no_net[mask_dr]),
        "ens_pesos_desc": {k: round(float(v), 4) for k, v in ens_w.items()},
        "placebo_wf_sh_dr": [round(float(x), 3) for x in placebo_sh],
        "p_placebo_wf": p_placebo_wf,
    }


def aplicar_control_squeeze_4h(
    W: pd.DataFrame,
    r_safe: pd.DataFrame,
    max_w_short: float = 0.125,
    target_vol_ann: float = 0.35,
) -> pd.DataFrame:
    """Control causal de short-squeeze y volatilidad 4H: tope corto + neutralidad USD + vol-targeting."""
    w_long = W.clip(lower=0.0)
    w_short = (-W).clip(lower=0.0).clip(upper=float(max_w_short))
    lsum = w_long.sum(axis=1)
    ssum = w_short.sum(axis=1)
    both = (lsum > 1e-12) & (ssum > 1e-12)
    target_leg = np.minimum(0.50, np.minimum(lsum, ssum))
    wl_n = w_long.div(lsum.replace(0.0, np.nan), axis=0).fillna(0.0).mul(target_leg, axis=0)
    ws_n = w_short.div(ssum.replace(0.0, np.nan), axis=0).fillna(0.0).mul(target_leg, axis=0)
    w_cap = wl_n - ws_n
    w_cap[~both] = 0.0

    # Vol-targeting causal sobre retornos realizados previos de la cartera (sin mirar futuro)
    ret_p = (w_cap.shift(1).fillna(0.0) * r_safe.reindex(index=W.index, columns=W.columns).fillna(0.0)).sum(axis=1)
    vol_ann = (ret_p.rolling(30, min_periods=12).std() * np.sqrt(365.0 * 6.0)).fillna(float(target_vol_ann)).clip(lower=0.05)
    scale = (float(target_vol_ann) / vol_ann).clip(upper=1.0)
    return w_cap.mul(scale, axis=0)


SPOT_4H_DIR = ROOT / "data/crypto_binance_spot_4h_pre2021"
SPOT_4H_DIR.mkdir(parents=True, exist_ok=True)


def load_spot_4h_pre2021() -> dict[str, pd.DataFrame]:
    """Descarga y cachea barras 4H Spot 2018-03..2020-12 (< 2021-01-01) para validacion pre-2021."""
    from cripto_ofi_pre_2017_2020_20261128 import CANDIDATOS, CORTE_SPOT, STABLES  # noqa: E402

    syms = [s for s in dict.fromkeys(CANDIDATOS) if s not in STABLES]
    meses = pd.period_range("2018-03", "2020-12", freq="M").strftime("%Y-%m").tolist()
    bars: dict[str, pd.DataFrame] = {}
    todo: list[tuple[str, str, str]] = []
    for sym in syms:
        pq = SPOT_4H_DIR / f"{sym}_spot_4h.parquet"
        if pq.exists():
            df = _norm_idx(pd.read_parquet(pq))
            assert not (df.index >= CORTE_SPOT).any(), f"Brecha pre2021 en {sym}"
            if len(df) >= 120:
                bars[sym] = df
            continue
        for ym in meses:
            todo.append((sym, ym, "spot"))

    if todo:
        print(f"  Descargando Spot 4H 2018-03..2020-12 ({len(todo)} zips mensuales, 32 hilos)...", flush=True)
        acc: dict[str, list[pd.DataFrame]] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=32) as ex:
            for sym, part in ex.map(_dl_one_4h, todo):
                if part is not None and len(part):
                    acc.setdefault(sym, []).append(part)
        for sym in syms:
            if sym in bars:
                continue
            pq = SPOT_4H_DIR / f"{sym}_spot_4h.parquet"
            parts = acc.get(sym, [])
            if not parts:
                pd.DataFrame(columns=["open", "high", "low", "close", "qvol", "count", "taker_qvol"]).to_parquet(pq)
                continue
            df = pd.concat(parts, ignore_index=True).drop_duplicates("t").sort_values("t")
            df["dt"] = pd.to_datetime(df["t"].astype("int64"), unit="ms", utc=True).dt.tz_localize(None)
            df = df[df["dt"] < CORTE_SPOT].drop_duplicates("dt").set_index("dt")
            df = df[["open", "high", "low", "close", "qvol", "count", "taker_qvol"]]
            assert not (df.index >= CORTE_SPOT).any()
            df.to_parquet(pq)
            if len(df) >= 120:
                bars[sym] = _norm_idx(df)
    return bars

