"""Mini-Builder de Flujo de Ordenes Cripto PIT (CRIPTO_BUILDER_FLUJO).

Combina bloques atomicos causales no-OHLC sobre perpetuos Binance USDT-M PIT
(taker buy/sell imbalance, persistencia, aceleracion, conteo de trades, ticket
promedio, eficiencia direccional e impacto) con seleccion causal walk-forward
estrictamente en DESC (39m) y evaluacion OOS en REP (12m), manteniendo HOLDOUT
A5 (18m) y >= 2026-10-01 estrictamente sellados.

No define funciones `simular*` (usa `_pnl` de `tools/cripto_pit_v2.py` para K28).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402
from cripto_ofi_20261127 import fetch_all_ofi_fast  # noqa: E402
from cripto_pit_v2 import (  # noqa: E402
    CORTE,
    CORTE_TS,
    TRADFI_EXCLUDE,
    _normalize_active_neutral,
    _pnl,
    _safe_close_returns,
    _stagger_weights,
    fetch_all_pit_fast,
    stats_serie,
)

CATALOGO_NOMBRES = (
    "B1_OFI_Z21",
    "B2_OFI_PERSIST14",
    "B3_OFI_ACCEL",
    "B4_EFF_x_COUNT14",
    "B5_OFI_x_TICKET14",
    "B6_PERSIST_x_COUNT14",
    "B7_SIGNED_VOL_x_EFF14",
    "B8_OFI_ACCEL_x_EFF14",
    "B9_OFI_x_IMPACT14",
)


def _z_cs(df: pd.DataFrame) -> pd.DataFrame:
    """Estandarizacion cross-sectional causal fila por fila (por fecha)."""
    mu = df.mean(axis=1)
    sd = df.std(axis=1).replace(0.0, np.nan)
    return df.sub(mu, axis=0).div(sd, axis=0)


def _assert_sin_terminal(idx: pd.DatetimeIndex) -> None:
    """Falla cerrado si alguna fecha alcanza el holdout terminal >= 2026-10-01."""
    if not len(idx):
        return
    idx_naive = idx.tz_convert("UTC").tz_localize(None) if idx.tz is not None else idx
    max_td = int(idx_naive.max().strftime("%Y%m%d"))
    assert max_td < HOLDOUT_PRIMERA_SESION_INT, (
        f"Custodia violada: fecha {max_td} >= {HOLDOUT_PRIMERA_SESION_INT}"
    )


def _elegibilidad_pit_hyst(
    C: pd.DataFrame,
    QV: pd.DataFrame,
    u: pd.DataFrame,
    vol60: pd.DataFrame,
) -> pd.DataFrame:
    """Elegibilidad causal PIT con histeresis (top-20 entra / top-25 permanece, ex-TradFi)."""
    mkey = C.index.to_period("M").astype(str)
    top_map = {m: set(g["simbolo"]) for m, g in u.groupby("mes")}
    pit_m = pd.DataFrame(False, index=C.index, columns=C.columns)
    for i, m in enumerate(mkey):
        if m in top_map:
            cols_ok = [c for c in top_map[m] if c in pit_m.columns]
            if cols_ok:
                pit_m.iloc[i, pit_m.columns.get_indexer(cols_ok)] = True

    rk_vol = QV.rolling(30, min_periods=15).mean().rank(axis=1, ascending=False, method="first")
    cand = pit_m & (vol60 >= 0.25) & C.notna()
    E_hyst = pd.DataFrame(False, index=C.index, columns=C.columns)
    prev = pd.Series(False, index=C.columns)
    for i in range(len(C)):
        row_c = cand.iloc[i]
        row_r = rk_vol.iloc[i]
        cur = (row_c & (row_r <= 20)) | (prev & row_c & (row_r <= 25))
        E_hyst.iloc[i] = cur
        prev = cur
    return E_hyst


def _norm_idx(df: pd.DataFrame) -> pd.DataFrame:
    """Índice UTC naive en ns (lo comparten flujo y v2)."""
    d = df.copy()
    idx = pd.to_datetime(d.index, utc=True).tz_localize(None)
    if hasattr(idx, "as_unit"):
        idx = idx.as_unit("ns")
    d.index = idx
    return d


def cargar_paneles_flujo() -> dict:
    """Carga universo PIT Binance USDT-M y flujo diario klines/1d (< 2026-10-01)."""
    u = pd.read_csv(ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv")
    ascii_syms = {s for s in u["simbolo"].unique() if str(s).isascii() and s not in TRADFI_EXCLUDE}
    bars = {s: df for s, df in fetch_all_pit_fast(u).items() if s in ascii_syms}
    ofi_map = fetch_all_ofi_fast(u, set(bars.keys()))

    bars = {s: _norm_idx(df) for s, df in bars.items()}
    ofi_map = {s: _norm_idx(df) for s, df in ofi_map.items()}

    C = pd.DataFrame({s: df["close"] for s, df in bars.items()}).sort_index()
    F = pd.DataFrame({s: df["funding"] for s, df in bars.items()}).reindex(C.index).fillna(0.0)
    QV = pd.DataFrame({s: df["qvol"] for s, df in ofi_map.items()}).reindex(C.index)
    CNT = pd.DataFrame({s: df["count"] for s, df in ofi_map.items()}).reindex(C.index)
    TQV = pd.DataFrame({s: df["taker_qvol"] for s, df in ofi_map.items()}).reindex(C.index)

    _assert_sin_terminal(C.index)
    C = C[C.index < CORTE]
    F = F.reindex(C.index).fillna(0.0)
    QV = QV.reindex(C.index)
    CNT = CNT.reindex(C.index)
    TQV = TQV.reindex(C.index)

    r_safe = _safe_close_returns(C, max_gap=5).where(lambda x: x.abs() <= 2.5, 0.0)
    vol60 = r_safe.rolling(60, min_periods=30).std() * np.sqrt(365.0)
    vol30 = r_safe.rolling(30, min_periods=15).std() * np.sqrt(365.0)
    inv_vol = (1.0 / vol30.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)
    E_hyst = _elegibilidad_pit_hyst(C, QV, u, vol60)

    return {
        "n_coins": len(bars),
        "n_ofi": len(ofi_map),
        "C": C,
        "F": F,
        "QV": QV,
        "CNT": CNT,
        "TQV": TQV,
        "r_safe": r_safe,
        "inv_vol": inv_vol,
        "E_hyst": E_hyst,
    }


def calcular_bloques_flujo(
    C: pd.DataFrame,
    QV: pd.DataFrame,
    CNT: pd.DataFrame,
    TQV: pd.DataFrame,
    E_hyst: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Construye bloques atomicos causales de flujo de ordenes, normalizados solo en E_hyst."""
    _assert_sin_terminal(C.index)
    qv_pos = QV.clip(lower=1e-6)
    cnt_pos = CNT.clip(lower=1.0)
    r_causal = C.pct_change(fill_method=None).where(lambda x: x.abs() <= 2.5, 0.0)

    ofi = ((2.0 * TQV - QV) / qv_pos).clip(-1.0, 1.0)

    ofi_z14 = ofi.rolling(14, min_periods=8).mean() / ofi.rolling(14, min_periods=8).std().clip(lower=1e-4)
    ofi_z21 = ofi.rolling(21, min_periods=10).mean() / ofi.rolling(21, min_periods=10).std().clip(lower=1e-4)
    ofi_pers14 = (ofi > 0.0).astype(float).where(ofi.notna()).rolling(14, min_periods=8).mean() - 0.5
    ofi_accel = ofi.rolling(5, min_periods=3).mean() - ofi.rolling(21, min_periods=10).mean()

    count_accel14 = np.log1p(
        cnt_pos.rolling(14, min_periods=8).mean()
        / cnt_pos.rolling(60, min_periods=25).mean().clip(lower=1.0)
    )
    avg_ticket14 = np.log((qv_pos / cnt_pos).clip(lower=1.0)).rolling(14, min_periods=8).mean()
    eff_dir14 = (C - C.shift(14)) / C.diff().abs().rolling(14, min_periods=8).sum().clip(lower=1e-9)

    vol_ratio = qv_pos / qv_pos.rolling(60, min_periods=25).mean().clip(lower=1.0)
    signed_vol14 = (ofi * np.log1p(vol_ratio.clip(lower=0.0))).rolling(14, min_periods=8).mean()
    impact14 = (r_causal / np.log1p(qv_pos.clip(lower=1.0))).rolling(14, min_periods=8).mean()

    raw_blocks = {
        "F_OFI_Z_14": ofi_z14,
        "F_OFI_Z_21": ofi_z21,
        "F_OFI_PERSIST_14": ofi_pers14,
        "F_OFI_ACCEL": ofi_accel,
        "F_COUNT_ACCEL_14": count_accel14,
        "F_AVG_TICKET_14": avg_ticket14,
        "F_EFF_DIR_14": eff_dir14,
        "F_SIGNED_VOL_14": signed_vol14,
        "F_IMPACT_14": impact14,
    }
    return {k: _z_cs(v.where(E_hyst)) for k, v in raw_blocks.items()}


def _pesos_top_bot(
    score: pd.DataFrame,
    E_hyst: pd.DataFrame,
    inv_vol: pd.DataFrame,
    k_side: int = 4,
    min_n: int = 10,
    k_stag: int = 5,
) -> pd.DataFrame:
    sc = score.where(E_hyst)
    rk_hi = sc.rank(axis=1, ascending=False, method="first")
    rk_lo = sc.rank(axis=1, ascending=True, method="first")
    n_act = sc.notna().sum(axis=1).to_numpy()[:, None]
    pos = pd.DataFrame(0.0, index=sc.index, columns=sc.columns)
    valid = n_act >= int(min_n)
    pos[(rk_hi <= k_side) & valid] = 1.0
    pos[(rk_lo <= k_side) & valid] = -1.0
    w_norm = _normalize_active_neutral(pos, inv_vol, max_w=0.20)
    return _stagger_weights(w_norm, E_hyst, k_stag)


def generar_pesos_candidatos(
    C: pd.DataFrame,
    QV: pd.DataFrame,
    CNT: pd.DataFrame,
    TQV: pd.DataFrame,
    E_hyst: pd.DataFrame,
    inv_vol: pd.DataFrame,
    staggers: tuple[int, ...] = (5, 10),
    k_side: int = 4,
    min_n: int = 10,
) -> dict[str, pd.DataFrame]:
    """Construye los pesos causales de los 18 candidatos (9 recetas x 2 horizontes Stag)."""
    blk = calcular_bloques_flujo(C, QV, CNT, TQV, E_hyst)
    ticket_rk = blk["F_AVG_TICKET_14"].where(E_hyst).rank(axis=1, pct=True)

    scores = {
        "B1_OFI_Z21": blk["F_OFI_Z_21"],
        "B2_OFI_PERSIST14": blk["F_OFI_PERSIST_14"],
        "B3_OFI_ACCEL": blk["F_OFI_ACCEL"],
        "B4_EFF_x_COUNT14": _z_cs((blk["F_EFF_DIR_14"] * blk["F_COUNT_ACCEL_14"]).where(E_hyst)),
        "B5_OFI_x_TICKET14": _z_cs((blk["F_OFI_Z_14"] * ticket_rk).where(E_hyst)),
        "B6_PERSIST_x_COUNT14": _z_cs((blk["F_OFI_PERSIST_14"] * blk["F_COUNT_ACCEL_14"]).where(E_hyst)),
        "B7_SIGNED_VOL_x_EFF14": blk["F_SIGNED_VOL_14"] + blk["F_EFF_DIR_14"],
        "B8_OFI_ACCEL_x_EFF14": blk["F_OFI_ACCEL"] + blk["F_EFF_DIR_14"],
        "B9_OFI_x_IMPACT14": blk["F_OFI_Z_14"] + blk["F_IMPACT_14"],
    }

    pesos: dict[str, pd.DataFrame] = {}
    for s_name, sc in scores.items():
        for k_stag in staggers:
            cname = f"{s_name}_S{k_stag}"
            pesos[cname] = _pesos_top_bot(sc, E_hyst, inv_vol, k_side=k_side, min_n=min_n, k_stag=k_stag)
    return pesos


def generar_candidatos_flujo(
    paneles: dict,
    bps_grid: tuple[int, ...] = (0, 5, 10, 20, 40),
    fecha_inicio: str = "2021-01-01",
) -> dict:
    """Evalua los 18 candidatos sobre el universo PIT (sellando HOLDOUT A5 en NaN)."""
    C, F = paneles["C"], paneles["F"]
    QV, CNT, TQV = paneles["QV"], paneles["CNT"], paneles["TQV"]
    E_hyst, inv_vol, r_safe = paneles["E_hyst"], paneles["inv_vol"], paneles["r_safe"]

    _assert_sin_terminal(C.index)
    pesos = generar_pesos_candidatos(C, QV, CNT, TQV, E_hyst, inv_vol)

    idx_eval = C.index[(C.index >= fecha_inicio) & (C.index < CORTE)]
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_eval], index=idx_eval)
    assert not blq.isin(["TERMINAL"]).any(), "Brecha TERMINAL detectada!"
    mask_dr = blq.isin(["DESC", "REP"])

    daily_by_bps = {bps: pd.DataFrame(index=idx_eval) for bps in bps_grid}
    meta_cands = {}
    for cname, W in pesos.items():
        for bps in bps_grid:
            s_raw, _, turn_m, dh = _pnl(C, W, F, bps / 10_000.0, r_override=r_safe)
            # Custodia estricta A5: sesiones fuera de DESC/REP (HOLDOUT y EMBARGO) quedan en NaN
            daily_by_bps[bps][cname] = s_raw.reindex(idx_eval).where(mask_dr, np.nan)
            if bps == 20:
                meta_cands[cname] = {"turnover_x_mes": turn_m, "delist_hits": dh}

    btc_eval = r_safe["BTCUSDT"].reindex(idx_eval).where(mask_dr, np.nan) if "BTCUSDT" in r_safe else pd.Series(np.nan, index=idx_eval)

    return {
        "idx_eval": idx_eval,
        "blq": blq,
        "mask_dr": mask_dr,
        "daily_by_bps": daily_by_bps,
        "meta_cands": meta_cands,
        "btc_eval": btc_eval,
        "pesos": pesos,
    }


def _top5_share(x: pd.Series) -> float:
    x = x.dropna()
    tot = float(x.sum())
    if tot <= 1e-9 or len(x) < 5:
        return 9.99
    arr = x.to_numpy(dtype=float)
    top5 = float(np.partition(arr, -5)[-5:].sum())
    return top5 / tot


def _seleccionar_en_entrenamiento(
    cand_m: pd.DataFrame,
    cand_d: pd.DataFrame,
    train_periods: list[pd.Period],
    k_max: int = 4,
    corr_max: float = 0.70,
) -> tuple[list[str], dict[str, float]]:
    """Selector causal de candidatos por estabilidad Sharpe*(1-top5_share) y baja correlacion."""
    if len(train_periods) < 3:
        return [], {}
    m_tr = cand_m.loc[train_periods]
    p_d = cand_d.index.to_period("M")
    d_tr = cand_d.loc[p_d.isin(train_periods)]

    scored: list[tuple[float, str, float]] = []
    for c in cand_m.columns:
        ms = m_tr[c].dropna()
        if len(ms) < 6:
            continue
        sd = float(ms.std(ddof=1))
        if sd <= 1e-12:
            continue
        sh = math.sqrt(12.0) * float(ms.mean()) / sd
        if sh <= 0.0:
            continue
        t5 = _top5_share(d_tr[c])
        if t5 >= 0.65:
            continue
        score = sh * max(0.0, 1.0 - t5)
        scored.append((score, c, sd))

    if not scored:
        return [], {}

    scored.sort(reverse=True, key=lambda x: x[0])
    chosen: list[str] = []
    with np.errstate(divide="ignore", invalid="ignore"):
        corr_mat = m_tr.corr().fillna(0.0)
    for _, c, _ in scored:
        if any(abs(float(corr_mat.loc[c, sel])) >= corr_max for sel in chosen):
            continue
        chosen.append(c)
        if len(chosen) >= k_max:
            break

    if not chosen:
        chosen = [scored[0][1]]

    inv_sd = {c: 1.0 / max(float(m_tr[c].std(ddof=1)), 1e-6) for c in chosen}
    tot_inv = sum(inv_sd.values())
    eq_w = 1.0 / len(chosen)
    weights = {c: 0.5 * (inv_sd[c] / tot_inv) + 0.5 * eq_w for c in chosen}
    return chosen, weights


def _correr_wf_serie(
    cand_d: pd.DataFrame,
    blq: pd.Series,
    min_train_m: int = 12,
    k_max: int = 4,
    corr_max: float = 0.70,
) -> tuple[pd.Series, list[dict]]:
    """Ejecuta el walk-forward mensual causal sobre series ya enmascaradas en DESC/REP."""
    mask_dr = blq.isin(["DESC", "REP"])
    cand_dr = cand_d.where(mask_dr, np.nan)
    p_idx = cand_dr.index.to_period("M")

    # Identifica bloque limpio de cada mes (DESC vs REP)
    mes_blq: dict[pd.Period, str] = {}
    for p, grp in blq[mask_dr].groupby(blq[mask_dr].index.to_period("M")):
        vals = set(grp.values)
        if "DESC" in vals and "REP" not in vals:
            mes_blq[p] = "DESC"
        elif "REP" in vals and "DESC" not in vals:
            mes_blq[p] = "REP"

    meses_eval = sorted(mes_blq.keys())
    cand_m = cand_dr.groupby(p_idx).sum().reindex(meses_eval)

    wf_s = pd.Series(np.nan, index=cand_d.index, dtype=float)
    hist_sel: list[dict] = []
    meses_desc = [p for p in meses_eval if mes_blq[p] == "DESC"]

    for p in meses_eval:
        train_p = [dp for dp in meses_desc if dp < p]
        if len(train_p) < min_train_m:
            continue
        chosen, w = _seleccionar_en_entrenamiento(cand_m, cand_dr, train_p, k_max=k_max, corr_max=corr_max)
        m_mask = (p_idx == p) & mask_dr
        if not chosen:
            wf_s.loc[m_mask] = 0.0
        else:
            comb = sum(w[c] * cand_dr.loc[m_mask, c] for c in chosen)
            wf_s.loc[m_mask] = comb
        hist_sel.append({"mes": str(p), "bloque": mes_blq[p], "elegidos": w})

    return wf_s, hist_sel


def ejecutar_builder_proceso(
    daily_by_bps: dict[int, pd.DataFrame],
    blq: pd.Series,
    base_bps: int = 20,
    min_train_m: int = 12,
    k_max: int = 4,
    corr_max: float = 0.70,
    n_placebo: int = 20,
    seed: int = 42,
) -> dict:
    """Ejecuta WF_BUILDER_FLUJO, ENS_DESC_FLUJO y 20 semillas placebo causales (solo DESC/REP)."""
    if blq.isin(["TERMINAL", "HOLDOUT"]).any() and not daily_by_bps[base_bps].loc[blq.isin(["HOLDOUT", "TERMINAL"])].isna().all().all():
        raise AssertionError("Custodia violada: series no-NaN detectadas en HOLDOUT/TERMINAL")

    mask_dr = blq.isin(["DESC", "REP"])
    cand_base = daily_by_bps[base_bps].where(mask_dr, np.nan)

    # 1. WF_BUILDER_FLUJO (pesos determinados en cada mes t a partir de base_bps)
    wf_base, hist_sel = _correr_wf_serie(
        cand_base, blq, min_train_m=min_train_m, k_max=k_max, corr_max=corr_max
    )

    # Reaplica las selecciones causales EXACTAS a cada regimen de costo (0..40 bps)
    wf_by_bps: dict[int, pd.Series] = {}
    p_idx = cand_base.index.to_period("M")
    for bps, df_b in daily_by_bps.items():
        df_dr = df_b.where(mask_dr, np.nan)
        s_out = pd.Series(np.nan, index=df_dr.index, dtype=float)
        for item in hist_sel:
            p = pd.Period(item["mes"], freq="M")
            m_mask = (p_idx == p) & mask_dr
            w = item["elegidos"]
            s_out.loc[m_mask] = sum(wt * df_dr.loc[m_mask, c] for c, wt in w.items()) if w else 0.0
        wf_by_bps[bps] = s_out

    # 2. ENS_DESC_FLUJO (seleccion unica sobre todos los meses DESC, congelada hacia REP)
    desc_periods = sorted(
        {p for p, g in blq[blq == "DESC"].groupby(blq[blq == "DESC"].index.to_period("M")) if len(g) > 0}
    )
    cand_m_desc = cand_base[blq == "DESC"].groupby(blq[blq == "DESC"].index.to_period("M")).sum()
    ens_chosen, ens_w = _seleccionar_en_entrenamiento(
        cand_m_desc, cand_base[blq == "DESC"], desc_periods, k_max=k_max, corr_max=corr_max
    )
    ens_by_bps: dict[int, pd.Series] = {}
    for bps, df_b in daily_by_bps.items():
        df_dr = df_b.where(mask_dr, np.nan)
        if ens_w:
            ens_by_bps[bps] = sum(wt * df_dr[c] for c, wt in ens_w.items()).where(mask_dr, np.nan)
        else:
            ens_by_bps[bps] = pd.Series(0.0, index=df_dr.index).where(mask_dr, np.nan)

    # 3. Placebos de proceso: inversion aleatoria de signo mensual en el selector WF
    rng = np.random.default_rng(seed)
    meses_unicos = sorted(p_idx[mask_dr].unique())
    placebo_wf_sh_dr: list[float] = []
    for _ in range(n_placebo):
        flips = {p: float(rng.choice([-1.0, 1.0])) for p in meses_unicos}
        day_sign = pd.Series([flips.get(p, 1.0) for p in p_idx], index=cand_base.index)
        cand_perm = cand_base.mul(day_sign, axis=0)
        wf_p, _ = _correr_wf_serie(
            cand_perm, blq, min_train_m=min_train_m, k_max=k_max, corr_max=corr_max
        )
        st_p = stats_serie(wf_p[mask_dr])
        placebo_wf_sh_dr.append(float(st_p["sharpe"]))

    wf_dr_stats = stats_serie(wf_base[mask_dr])
    sh_real = float(wf_dr_stats["sharpe"])
    n_ge = sum(1 for s in placebo_wf_sh_dr if s >= sh_real)
    p_placebo = round((n_ge + 1.0) / (len(placebo_wf_sh_dr) + 1.0), 4)

    return {
        "wf_by_bps": wf_by_bps,
        "wf_seleccion_mensual": hist_sel,
        "ens_by_bps": ens_by_bps,
        "ens_pesos_desc": {k: round(float(v), 4) for k, v in ens_w.items()},
        "placebo_wf_sh_dr": [round(float(x), 3) for x in placebo_wf_sh_dr],
        "p_placebo_wf": p_placebo,
    }
