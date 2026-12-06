"""Cripto Builder v3 (1D + 4H + Signal Netting + AroonOsc + -NATR20 defensivo).

Integra sin re-optimizar sobre bloques congelados de v2 (`CM4`, `XSMOM`) el factor confirmado
`AC_S3_AROON_OSC25` (`AroonOsc` en 1D y 4H) y el overlay defensivo `AC_S5_NEG_NATR20` (`-NATR20`)
con `Signal Netting` previo al Simulador Realista K28 (`edgelab/cripto_simulador.py`).
Evaluacion estricta en DESC+REP (2021-01..2026-09) y Spot virgen (2018-05..2020-12).
`HOLDOUT A5` y `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN`).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from cripto_pit_v2 import (  # noqa: E402
    CORTE,
    _safe_close_returns,
    _stagger_weights,
    stats_serie,
)
from edgelab.cripto_algocloud_scores import (  # noqa: E402
    _aplicar_en_segmentos,
    calcular_scores_algocloud,
)
from edgelab.cripto_builder_4h import (  # noqa: E402
    aplicar_control_squeeze_4h,
    calcular_bloques_4h,
    generar_pesos_4h,
    load_spot_4h_pre2021,
)
from edgelab.cripto_builder_flujo import _assert_sin_terminal, _norm_idx, _pesos_top_bot, _z_cs  # noqa: E402
from edgelab.cripto_builder_v2 import generar_pesos_v2  # noqa: E402
from edgelab.cripto_simulador import simular_cartera_cripto  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.research.estrategias._indicadores_ext import aroon_osc  # noqa: E402
from run_cripto_v2_pre2021_y_15m import _long_only_weights, _ls_weights  # noqa: E402

SPOT_1D_DIR = ROOT / "data/crypto_binance_spot_ofi_2017_2020"


def reneutralizar_y_escalar_pesos(
    W: pd.DataFrame,
    bruto_objetivo: float | None = 1.0,
    max_w: float = 0.20,
    max_w_short: float | None = None,
) -> pd.DataFrame:
    """Re-neutraliza y escala pesos fila por fila respetando topes por lado (causal, 0 look-ahead)."""
    pos_arr = np.clip(W.to_numpy(dtype=np.float64), 0.0, None)
    neg_arr = np.clip(-W.to_numpy(dtype=np.float64), 0.0, None)
    cap_l = float(max_w)
    cap_s = float(max_w if max_w_short is None else max_w_short)

    out = np.zeros_like(pos_arr)
    for i in range(pos_arr.shape[0]):
        p = pos_arr[i]
        n = neg_arr[i]
        sp = float(p.sum())
        sn = float(n.sum())
        if sp <= 1e-12 or sn <= 1e-12:
            continue
        half_g = (0.5 * float(bruto_objetivo)) if bruto_objetivo is not None else min(sp, sn)
        # Escala y recorta iterativamente cada pata manteniendo factibilidad de suma
        def _fit_side(v: np.ndarray, s0: float, tgt: float, cap: float) -> np.ndarray:
            cur = v * (tgt / s0)
            for _ in range(4):
                if cur.max() <= cap + 1e-12:
                    break
                capped = cur >= cap - 1e-12
                cur = np.minimum(cur, cap)
                rem = tgt - float(cur[capped].sum())
                free = (~capped) & (cur > 0.0)
                s_free = float(cur[free].sum())
                if rem <= 1e-12 or s_free <= 1e-12:
                    break
                cur[free] *= rem / s_free
            return np.minimum(cur, cap)

        p_fit = _fit_side(p, sp, half_g, cap_l)
        n_fit = _fit_side(n, sn, half_g, cap_s)
        sp_f = float(p_fit.sum())
        sn_f = float(n_fit.sum())
        tgt_eq = min(sp_f, sn_f)
        if tgt_eq <= 1e-12:
            continue
        if sp_f > tgt_eq + 1e-12:
            p_fit = p_fit * (tgt_eq / sp_f)
        if sn_f > tgt_eq + 1e-12:
            n_fit = n_fit * (tgt_eq / sn_f)
        out[i] = p_fit - n_fit

    return pd.DataFrame(out, index=W.index, columns=W.columns)


def calcular_aroon_4h(H: pd.DataFrame, L: pd.DataFrame, period: int = 42) -> pd.DataFrame:
    """Aroon Oscillator causal en barras 4H (default 42b = 7 dias)."""
    idx, cols = H.index, H.columns
    h_m = H.reindex(index=idx, columns=cols).to_numpy(dtype=np.float64)
    l_m = L.reindex(index=idx, columns=cols).to_numpy(dtype=np.float64)
    col_pos = {c: j for j, c in enumerate(cols)}

    def _fn(col: str, i0: int, i1: int) -> np.ndarray:
        j = col_pos[col]
        return aroon_osc(h_m[i0:i1, j], l_m[i0:i1, j], period=period)

    return _aplicar_en_segmentos(idx, cols, _fn, [h_m, l_m], warmup=period)


def construir_pesos_v3_1d(paneles_1d: dict, k_side: int = 4, min_n: int = 10) -> dict[str, pd.DataFrame]:
    """Construye pesos 1D neteados para V3 (con y sin -NATR20) y baseline V2."""
    C, H, L, QV = paneles_1d["C"], paneles_1d["H"], paneles_1d["L"], paneles_1d["QV"]
    E_hyst, inv_vol = paneles_1d["E_hyst"], paneles_1d["inv_vol"]
    _assert_sin_terminal(C.index)

    w_v2 = generar_pesos_v2(C, QV, paneles_1d["CNT"], paneles_1d["TQV"], E_hyst, inv_vol, k_side=k_side, min_n=min_n)
    scores_ac = calcular_scores_algocloud(H, L, C, QV)

    w_cm4 = w_v2["F2_CM4_EFF_CNT14_S5"]
    w_xsm = w_v2["F3_XSMOM_CNT14_S10"]
    w_aroon = _pesos_top_bot(scores_ac["AC_S3_AROON_OSC25"], E_hyst, inv_vol, k_side=k_side, min_n=min_n, k_stag=5)
    w_natr = _pesos_top_bot(scores_ac["AC_S5_NEG_NATR20"], E_hyst, inv_vol, k_side=k_side, min_n=min_n, k_stag=5)

    return {
        "V2_1D_BASE": 0.501 * w_cm4 + 0.499 * w_xsm,
        "V3_1D_AROON_ONLY_NET": (w_cm4 + w_xsm + w_aroon) / 3.0,
        "V3_1D_AROON_NATR_NET": 0.30 * w_cm4 + 0.30 * w_xsm + 0.25 * w_aroon + 0.15 * w_natr,
        "V3_COMP_CM4": w_cm4,
        "V3_COMP_XSM": w_xsm,
        "V3_COMP_AROON": w_aroon,
        "V3_COMP_NATR": w_natr,
    }


def construir_pesos_v3_4h(paneles_4h: dict, k_side: int = 4, min_n: int = 10) -> dict[str, pd.DataFrame]:
    """Construye pesos 4H neteados para V3 (con Aroon 42b y control de squeeze) y baseline V2."""
    C, H, L, QV = paneles_4h["C"], paneles_4h["H"], paneles_4h["L"], paneles_4h["QV"]
    E_hyst, inv_vol = paneles_4h["E_hyst"], paneles_4h["inv_vol"]
    _assert_sin_terminal(C.index)

    w_4h = generar_pesos_4h(C, QV, paneles_4h["CNT"], paneles_4h["TQV"], E_hyst, inv_vol, k_side=k_side, min_n=min_n)
    ar42 = calcular_aroon_4h(H, L, period=42)
    w_aroon_4h = _pesos_top_bot(ar42, E_hyst, inv_vol, k_side=k_side, min_n=min_n, k_stag=12)

    w_v2_raw = 0.4789 * w_4h["H4_CM4_42b_S12"] + 0.5211 * w_4h["H4_XSMOM_CNT_42b_S12"]
    w_v3_raw = (w_4h["H4_CM4_42b_S12"] + w_4h["H4_XSMOM_CNT_42b_S12"] + w_aroon_4h) / 3.0

    r_safe = paneles_4h["r_safe"]
    return {
        "V2_4H_SQZ_BASE": aplicar_control_squeeze_4h(w_v2_raw, r_safe, max_w_short=0.125, target_vol_ann=0.35),
        "V3_4H_AROON_SQZ_NET": aplicar_control_squeeze_4h(w_v3_raw, r_safe, max_w_short=0.125, target_vol_ann=0.35),
        "V3_4H_COMP_CM4": w_4h["H4_CM4_42b_S12"],
        "V3_4H_COMP_XSM": w_4h["H4_XSMOM_CNT_42b_S12"],
        "V3_4H_COMP_AROON": w_aroon_4h,
    }


def _eval_4h_en_simulador(
    paneles_4h: dict,
    W_4h: pd.DataFrame,
    idx_eval: pd.DatetimeIndex,
    blq: pd.Series,
    mask_dr: pd.Series,
    perfil: str = "binance_taker",
    capital_usd: float = 10_000.0,
) -> dict:
    sim = simular_cartera_cripto(
        paneles_4h["O"],
        paneles_4h["H"],
        paneles_4h["L"],
        paneles_4h["C"],
        paneles_4h["QV"],
        paneles_4h["F"],
        W_4h,
        perfil=perfil,
        capital_usd=capital_usd,
        dinamico=True,
        r_override=paneles_4h["r_safe"],
    )
    pnl_dr = sim["pnl_neto"].resample("D").sum().reindex(idx_eval).where(mask_dr, np.nan)
    stress_dr = sim["pnl_stress"].resample("D").sum().reindex(idx_eval).where(mask_dr, np.nan)
    return {
        "pnl_dr": pnl_dr,
        "stress_dr": stress_dr,
        "DESC": stats_serie(pnl_dr[blq == "DESC"]),
        "REP": stats_serie(pnl_dr[blq == "REP"]),
        "DESC_REP": stats_serie(pnl_dr[mask_dr]),
        "stress_DR": stats_serie(stress_dr[mask_dr]),
        "turnover_x_mes": sim["turnover_x_mes"],
        "delist_hits": sim["delist_hits"],
        "maker_fill_rate": sim["maker_fill_rate"],
        "avg_cost_bps_rt": sim["avg_cost_bps_rt"],
        "max_squeeze_usd": sim["max_squeeze_usd"],
        "mdd_intradia_usd": sim["mdd_intradia_usd"],
    }


def _eval_1d_en_simulador(
    paneles_1d: dict,
    W_1d: pd.DataFrame,
    idx_eval: pd.DatetimeIndex,
    blq: pd.Series,
    mask_dr: pd.Series,
    perfil: str = "binance_taker",
    capital_usd: float = 10_000.0,
) -> dict:
    sim = simular_cartera_cripto(
        paneles_1d["O"],
        paneles_1d["H"],
        paneles_1d["L"],
        paneles_1d["C"],
        paneles_1d["QV"],
        paneles_1d["F"],
        W_1d,
        perfil=perfil,
        capital_usd=capital_usd,
        dinamico=True,
        r_override=paneles_1d["r_safe"],
    )
    pnl_dr = sim["pnl_neto"].reindex(idx_eval).where(mask_dr, np.nan)
    stress_dr = sim["pnl_stress"].reindex(idx_eval).where(mask_dr, np.nan)
    return {
        "pnl_dr": pnl_dr,
        "stress_dr": stress_dr,
        "DESC": stats_serie(pnl_dr[blq == "DESC"]),
        "REP": stats_serie(pnl_dr[blq == "REP"]),
        "DESC_REP": stats_serie(pnl_dr[mask_dr]),
        "stress_DR": stats_serie(stress_dr[mask_dr]),
        "turnover_x_mes": sim["turnover_x_mes"],
        "delist_hits": sim["delist_hits"],
        "maker_fill_rate": sim["maker_fill_rate"],
        "avg_cost_bps_rt": sim["avg_cost_bps_rt"],
        "max_squeeze_usd": sim["max_squeeze_usd"],
        "mdd_intradia_usd": sim["mdd_intradia_usd"],
    }


def evaluar_cripto_v3_dr(
    paneles_1d: dict,
    paneles_4h: dict,
    fecha_inicio: str = "2021-01-01",
    perfiles: tuple[str, ...] = ("binance_taker", "binance_bnb_po_60m", "lighter_po_60m", "stress_40bps"),
    capacidades_usd: tuple[float, ...] = (10_000.0, 100_000.0, 500_000.0, 2_000_000.0),
) -> dict:
    """Evalua V3 (1D, 4H y Combo 50/50) y baseline V2 en DESC+REP (HOLDOUT NaN)."""
    C = paneles_1d["C"]
    _assert_sin_terminal(C.index)
    idx_eval = C.index[(C.index >= fecha_inicio) & (C.index < CORTE)]
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_eval], index=idx_eval)
    assert not blq.isin(["TERMINAL"]).any(), "Brecha TERMINAL detectada!"
    mask_dr = blq.isin(["DESC", "REP"])

    p1d = construir_pesos_v3_1d(paneles_1d)
    p4h = construir_pesos_v3_4h(paneles_4h)

    res_perfiles: dict[str, dict] = {}
    series_export = pd.DataFrame(index=idx_eval)

    for pf in perfiles:
        ev_v3_1d = _eval_1d_en_simulador(paneles_1d, p1d["V3_1D_AROON_NATR_NET"], idx_eval, blq, mask_dr, perfil=pf)
        ev_v3_ab = _eval_1d_en_simulador(paneles_1d, p1d["V3_1D_AROON_ONLY_NET"], idx_eval, blq, mask_dr, perfil=pf)
        ev_v2_1d = _eval_1d_en_simulador(paneles_1d, p1d["V2_1D_BASE"], idx_eval, blq, mask_dr, perfil=pf)
        ev_v3_4h = _eval_4h_en_simulador(paneles_4h, p4h["V3_4H_AROON_SQZ_NET"], idx_eval, blq, mask_dr, perfil=pf)
        ev_v2_4h = _eval_4h_en_simulador(paneles_4h, p4h["V2_4H_SQZ_BASE"], idx_eval, blq, mask_dr, perfil=pf)

        s_v3_combo = (0.5 * ev_v3_1d["pnl_dr"] + 0.5 * ev_v3_4h["pnl_dr"]).where(mask_dr, np.nan)
        s_v2_combo = (0.5 * ev_v2_1d["pnl_dr"] + 0.5 * ev_v2_4h["pnl_dr"]).where(mask_dr, np.nan)

        def _pack_combo(s: pd.Series, mdd_intra_a: float, mdd_intra_b: float, sqz_a: float, sqz_b: float) -> dict:
            return {
                "DESC": stats_serie(s[blq == "DESC"]),
                "REP": stats_serie(s[blq == "REP"]),
                "DESC_REP": stats_serie(s[mask_dr]),
                "max_squeeze_usd": round(0.5 * (sqz_a + sqz_b), 1),
                "mdd_intradia_usd": round(min(mdd_intra_a, mdd_intra_b), 1),
            }

        res_perfiles[pf] = {
            "V3_1D_AROON_NATR_NET": {k: v for k, v in ev_v3_1d.items() if not k.endswith("_dr")},
            "V3_1D_AROON_ONLY_NET": {k: v for k, v in ev_v3_ab.items() if not k.endswith("_dr")},
            "V2_1D_BASE": {k: v for k, v in ev_v2_1d.items() if not k.endswith("_dr")},
            "V3_4H_AROON_SQZ_NET": {k: v for k, v in ev_v3_4h.items() if not k.endswith("_dr")},
            "V2_4H_SQZ_BASE": {k: v for k, v in ev_v2_4h.items() if not k.endswith("_dr")},
            "V3_COMBO_1D_4H": _pack_combo(
                s_v3_combo,
                ev_v3_1d["mdd_intradia_usd"],
                ev_v3_4h["mdd_intradia_usd"],
                ev_v3_1d["max_squeeze_usd"],
                ev_v3_4h["max_squeeze_usd"],
            ),
            "V2_COMBO_1D_4H": _pack_combo(
                s_v2_combo,
                ev_v2_1d["mdd_intradia_usd"],
                ev_v2_4h["mdd_intradia_usd"],
                ev_v2_1d["max_squeeze_usd"],
                ev_v2_4h["max_squeeze_usd"],
            ),
        }

        if pf in ("binance_taker", "binance_bnb_po_60m"):
            suf = "taker" if pf == "binance_taker" else "bnb_po60m"
            series_export[f"V3_1D_{suf}"] = ev_v3_1d["pnl_dr"]
            series_export[f"V3_4H_{suf}"] = ev_v3_4h["pnl_dr"]
            series_export[f"V3_COMBO_1D_4H_{suf}"] = s_v3_combo
            series_export[f"V2_COMBO_1D_4H_{suf}"] = s_v2_combo

    # Ahorro de rotacion por Signal Netting
    turn_comp_1d = [
        _eval_1d_en_simulador(paneles_1d, p1d[k], idx_eval, blq, mask_dr)["turnover_x_mes"]
        for k in ("V3_COMP_CM4", "V3_COMP_XSM", "V3_COMP_AROON", "V3_COMP_NATR")
    ]
    turn_1d_nonet = round(float(0.30 * turn_comp_1d[0] + 0.30 * turn_comp_1d[1] + 0.25 * turn_comp_1d[2] + 0.15 * turn_comp_1d[3]), 2)
    turn_comp_4h = [
        _eval_4h_en_simulador(paneles_4h, p4h[k], idx_eval, blq, mask_dr)["turnover_x_mes"]
        for k in ("V3_4H_COMP_CM4", "V3_4H_COMP_XSM", "V3_4H_COMP_AROON")
    ]
    turn_4h_nonet = round(float(np.mean(turn_comp_4h)), 2)

    # Curva de capacidad $10k..$2M para V3_COMBO vs V2_COMBO
    cap_res: dict[str, dict] = {}
    for cap in capacidades_usd:
        cap_res[str(int(cap))] = {}
        for pf in ("binance_taker", "binance_bnb_po_60m"):
            e3_1 = _eval_1d_en_simulador(paneles_1d, p1d["V3_1D_AROON_NATR_NET"], idx_eval, blq, mask_dr, perfil=pf, capital_usd=cap)
            e3_4 = _eval_4h_en_simulador(paneles_4h, p4h["V3_4H_AROON_SQZ_NET"], idx_eval, blq, mask_dr, perfil=pf, capital_usd=cap)
            e2_1 = _eval_1d_en_simulador(paneles_1d, p1d["V2_1D_BASE"], idx_eval, blq, mask_dr, perfil=pf, capital_usd=cap)
            e2_4 = _eval_4h_en_simulador(paneles_4h, p4h["V2_4H_SQZ_BASE"], idx_eval, blq, mask_dr, perfil=pf, capital_usd=cap)
            cap_res[str(int(cap))][pf] = {
                "V3_COMBO": stats_serie((0.5 * e3_1["pnl_dr"] + 0.5 * e3_4["pnl_dr"]).where(mask_dr, np.nan)[mask_dr]),
                "V2_COMBO": stats_serie((0.5 * e2_1["pnl_dr"] + 0.5 * e2_4["pnl_dr"]).where(mask_dr, np.nan)[mask_dr]),
            }

    return {
        "idx_eval": idx_eval,
        "blq": blq,
        "mask_dr": mask_dr,
        "por_perfil": res_perfiles,
        "capacidad": cap_res,
        "netting_ahorro": {
            "turn_1d_sin_net": turn_1d_nonet,
            "turn_1d_con_net": res_perfiles["binance_taker"]["V3_1D_AROON_NATR_NET"]["turnover_x_mes"],
            "turn_4h_sin_net": turn_4h_nonet,
            "turn_4h_con_net": res_perfiles["binance_taker"]["V3_4H_AROON_SQZ_NET"]["turnover_x_mes"],
        },
        "series_export": series_export,
    }


def _cargar_spot_1d_seguro() -> dict[str, pd.DataFrame]:
    bars: dict[str, pd.DataFrame] = {}
    for p in sorted(SPOT_1D_DIR.glob("*.parquet")):
        sym = p.stem.replace("_spot_ofi_1d", "")
        df = pd.read_parquet(p)
        if not isinstance(df.index, pd.DatetimeIndex):
            continue
        df = _norm_idx(df)
        df = df.loc[df.index < "2021-01-01"]
        if len(df) >= 30:
            bars[sym] = df
    return bars


def evaluar_cripto_v3_spot_pre2021() -> dict:
    """Evalua V3 congelado (sin re-optimizar) en Binance Spot 2018-05..2020-12 (1D + 4H + Combo 50/50)."""
    # --- 1D Spot ---
    bars_1d = _cargar_spot_1d_seguro()
    C1 = pd.DataFrame({s: df["close"] for s, df in bars_1d.items()}).sort_index()
    O1 = pd.DataFrame({s: df["open"] for s, df in bars_1d.items()}).reindex(C1.index)
    H1 = pd.DataFrame({s: df["high"] for s, df in bars_1d.items()}).reindex(C1.index)
    L1 = pd.DataFrame({s: df["low"] for s, df in bars_1d.items()}).reindex(C1.index)
    QV1 = pd.DataFrame({s: df["qvol"] for s, df in bars_1d.items()}).reindex(C1.index)
    CNT1 = pd.DataFrame({s: df["count"] for s, df in bars_1d.items()}).reindex(C1.index)
    TQV1 = pd.DataFrame({s: df["taker_qvol"] for s, df in bars_1d.items()}).reindex(C1.index)
    F1_zero = pd.DataFrame(0.0, index=C1.index, columns=C1.columns)

    r1_safe = _safe_close_returns(C1).where(lambda x: x.abs() <= 2.5, 0.0)
    vol60 = r1_safe.rolling(60, min_periods=20).std() * np.sqrt(365.0)
    vol30 = r1_safe.rolling(30, min_periods=15).std() * np.sqrt(365.0)
    inv_vol1 = (1.0 / vol30.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)
    live25 = C1.notna().rolling(25, min_periods=25).sum() >= 25
    m_qv1 = QV1.resample("ME").sum().shift(1)
    top25_1 = m_qv1.where(m_qv1 > 0).rank(axis=1, ascending=False, method="first") <= 25
    p_idx1 = C1.index.to_period("M")
    tmap1 = {p: top25_1.loc[ts] for ts, p in zip(top25_1.index, top25_1.index.to_period("M"))}
    pit1 = pd.DataFrame(False, index=C1.index, columns=C1.columns)
    for i, p in enumerate(p_idx1):
        if p in tmap1:
            pit1.iloc[i] = tmap1[p].reindex(C1.columns, fill_value=False).to_numpy()
    E1 = pit1 & live25 & (vol60 >= 0.25) & C1.notna() & (TQV1 > 0) & (CNT1 > 0)
    start_1d = E1.sum(axis=1).groupby(p_idx1).median()[lambda s: s >= 8].index.min().start_time

    # Bloques v2 1D + AlgoCloud scores 1D en Spot
    from edgelab.cripto_builder_v2 import calcular_bloques_v2  # noqa: E402
    blk1 = calcular_bloques_v2(C1, QV1, CNT1, TQV1, E1)
    sc_ac1 = calcular_scores_algocloud(H1, L1, C1, QV1)
    sc_cm4_1 = _z_cs((blk1["eff14"] * blk1["cnt_ratio14"]).where(E1))
    sc_xsm_1 = _z_cs((blk1["xsmom14"] * blk1["cnt_ratio14"]).where(E1))

    w1_cm4 = _ls_weights(sc_cm4_1, E1, inv_vol1, k_stag=5, k_side=4, min_n=8)
    w1_xsm = _ls_weights(sc_xsm_1, E1, inv_vol1, k_stag=10, k_side=4, min_n=8)
    w1_aro = _ls_weights(sc_ac1["AC_S3_AROON_OSC25"], E1, inv_vol1, k_stag=5, k_side=4, min_n=8)
    w1_ntr = _ls_weights(sc_ac1["AC_S5_NEG_NATR20"], E1, inv_vol1, k_stag=5, k_side=4, min_n=8)
    w1_v3_ls = 0.30 * w1_cm4 + 0.30 * w1_xsm + 0.25 * w1_aro + 0.15 * w1_ntr
    w1_v2_ls = 0.501 * w1_cm4 + 0.499 * w1_xsm

    w1_v3_l = (
        0.30 * _long_only_weights(sc_cm4_1, E1, inv_vol1, k_stag=5, k_side=4, min_n=8)
        + 0.30 * _long_only_weights(sc_xsm_1, E1, inv_vol1, k_stag=10, k_side=4, min_n=8)
        + 0.25 * _long_only_weights(sc_ac1["AC_S3_AROON_OSC25"], E1, inv_vol1, k_stag=5, k_side=4, min_n=8)
        + 0.15 * _long_only_weights(sc_ac1["AC_S5_NEG_NATR20"], E1, inv_vol1, k_stag=5, k_side=4, min_n=8)
    )
    w_u1_raw = inv_vol1.where(E1, 0.0)
    w_u1_raw = w_u1_raw.div(w_u1_raw.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)
    w_u1 = _stagger_weights(w_u1_raw, E1, 5)
    sim_u1 = simular_cartera_cripto(
        O1, H1, L1, C1, QV1, F1_zero, w_u1, perfil="binance_taker", dinamico=False, r_override=r1_safe,
        overrides={"taker_bps": 10.0, "base_spread_bps": 0.0, "k_impact": 0.0},
    )

    # --- 4H Spot ---
    bars_4h = load_spot_4h_pre2021()
    C4 = pd.DataFrame({s: df["close"] for s, df in bars_4h.items()}).sort_index()
    C4 = C4[C4.index < "2021-01-01"]
    O4 = pd.DataFrame({s: df["open"] for s, df in bars_4h.items()}).reindex(C4.index)
    H4 = pd.DataFrame({s: df["high"] for s, df in bars_4h.items()}).reindex(C4.index)
    L4 = pd.DataFrame({s: df["low"] for s, df in bars_4h.items()}).reindex(C4.index)
    QV4 = pd.DataFrame({s: df["qvol"] for s, df in bars_4h.items()}).reindex(C4.index)
    CNT4 = pd.DataFrame({s: df["count"] for s, df in bars_4h.items()}).reindex(C4.index)
    TQV4 = pd.DataFrame({s: df["taker_qvol"] for s, df in bars_4h.items()}).reindex(C4.index)
    F4_zero = pd.DataFrame(0.0, index=C4.index, columns=C4.columns)

    r4_safe = _safe_close_returns(C4, max_gap=18).where(lambda x: x.abs() <= 1.5, 0.0)
    bpd_ann = np.sqrt(365.0 * 6.0)
    vol360 = r4_safe.rolling(360, min_periods=120).std() * bpd_ann
    vol180 = r4_safe.rolling(180, min_periods=60).std() * bpd_ann
    inv_vol4 = (1.0 / vol180.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)
    live150 = C4.notna().rolling(150, min_periods=150).sum() >= 150
    m_qv4 = QV4.resample("ME").sum().shift(1)
    top25_4 = m_qv4.where(m_qv4 > 0).rank(axis=1, ascending=False, method="first") <= 25
    p_idx4 = C4.index.to_period("M")
    tmap4 = {p: top25_4.loc[ts] for ts, p in zip(top25_4.index, top25_4.index.to_period("M"))}
    pit4 = pd.DataFrame(False, index=C4.index, columns=C4.columns)
    for i, p in enumerate(p_idx4):
        if p in tmap4:
            pit4.iloc[i] = tmap4[p].reindex(C4.columns, fill_value=False).to_numpy()
    E4 = pit4 & live150 & (vol360 >= 0.25) & C4.notna() & (TQV4 > 0) & (CNT4 > 0)
    start_4h = E4.sum(axis=1).groupby(p_idx4).median()[lambda s: s >= 8].index.min().start_time

    blk4 = calcular_bloques_4h(C4, QV4, CNT4, TQV4, E4)
    sc_ar42 = calcular_aroon_4h(H4, L4, period=42)
    sc4_cm4 = _z_cs((blk4["eff42"] * blk4["cnt_ratio_42"]).where(E4))
    sc4_xsm = _z_cs((blk4["xsm42"] * blk4["cnt_ratio_42"]).where(E4))

    w4_cm4 = _ls_weights(sc4_cm4, E4, inv_vol4, k_stag=12, k_side=4, min_n=8)
    w4_xsm = _ls_weights(sc4_xsm, E4, inv_vol4, k_stag=12, k_side=4, min_n=8)
    w4_aro = _ls_weights(sc_ar42, E4, inv_vol4, k_stag=12, k_side=4, min_n=8)
    w4_v3_ls = aplicar_control_squeeze_4h((w4_cm4 + w4_xsm + w4_aro) / 3.0, r4_safe, max_w_short=0.125, target_vol_ann=0.35)
    w4_v2_ls = aplicar_control_squeeze_4h(0.4789 * w4_cm4 + 0.5211 * w4_xsm, r4_safe, max_w_short=0.125, target_vol_ann=0.35)
    w4_v3_l = (
        _long_only_weights(sc4_cm4, E4, inv_vol4, k_stag=12, k_side=4, min_n=8)
        + _long_only_weights(sc4_xsm, E4, inv_vol4, k_stag=12, k_side=4, min_n=8)
        + _long_only_weights(sc_ar42, E4, inv_vol4, k_stag=12, k_side=4, min_n=8)
    ) / 3.0

    w_u4_raw = inv_vol4.where(E4, 0.0)
    w_u4_raw = w_u4_raw.div(w_u4_raw.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)
    w_u4 = _stagger_weights(w_u4_raw, E4, 12)
    sim_u4 = simular_cartera_cripto(
        O4, H4, L4, C4, QV4, F4_zero, w_u4, perfil="binance_taker", dinamico=False, r_override=r4_safe,
        overrides={"taker_bps": 10.0, "base_spread_bps": 0.0, "k_impact": 0.0},
    )

    start_ts = max(start_1d, start_4h)
    idx_32 = C1.index[C1.index >= start_ts]
    mask_mrg = idx_32 >= pd.Timestamp("2019-08-01")

    def _evaluar_spot_en_k28(O, H, L, C, QV, F, W, rs, taker_bps: float, is_4h: bool) -> dict:
        s = simular_cartera_cripto(
            O, H, L, C, QV, F, W, perfil="binance_taker", dinamico=False, r_override=rs,
            overrides={"taker_bps": taker_bps, "base_spread_bps": 0.0, "k_impact": 0.0},
        )
        p = s["pnl_neto"].resample("D").sum() if is_4h else s["pnl_neto"]
        return {"s": p.reindex(idx_32).fillna(0.0), "turn": s["turnover_x_mes"], "sqz": s["max_squeeze_usd"], "mdd": s["mdd_intradia_usd"]}

    s_v3_1d_20 = _evaluar_spot_en_k28(O1, H1, L1, C1, QV1, F1_zero, w1_v3_ls, r1_safe, 10.0, False)
    s_v3_1d_40 = _evaluar_spot_en_k28(O1, H1, L1, C1, QV1, F1_zero, w1_v3_ls, r1_safe, 20.0, False)
    s_v3_1d_l = _evaluar_spot_en_k28(O1, H1, L1, C1, QV1, F1_zero, w1_v3_l, r1_safe, 10.0, False)
    s_v2_1d_20 = _evaluar_spot_en_k28(O1, H1, L1, C1, QV1, F1_zero, w1_v2_ls, r1_safe, 10.0, False)

    s_v3_4h_20 = _evaluar_spot_en_k28(O4, H4, L4, C4, QV4, F4_zero, w4_v3_ls, r4_safe, 10.0, True)
    s_v3_4h_40 = _evaluar_spot_en_k28(O4, H4, L4, C4, QV4, F4_zero, w4_v3_ls, r4_safe, 20.0, True)
    s_v3_4h_l = _evaluar_spot_en_k28(O4, H4, L4, C4, QV4, F4_zero, w4_v3_l, r4_safe, 10.0, True)
    s_v2_4h_20 = _evaluar_spot_en_k28(O4, H4, L4, C4, QV4, F4_zero, w4_v2_ls, r4_safe, 10.0, True)

    u1_d = sim_u1["pnl_neto"].reindex(idx_32).fillna(0.0)
    u4_d = sim_u4["pnl_neto"].resample("D").sum().reindex(idx_32).fillna(0.0)

    c_v3_20 = 0.5 * s_v3_1d_20["s"] + 0.5 * s_v3_4h_20["s"]
    c_v3_40 = 0.5 * s_v3_1d_40["s"] + 0.5 * s_v3_4h_40["s"]
    c_v3_ex_l = 0.5 * (s_v3_1d_l["s"] - u1_d) + 0.5 * (s_v3_4h_l["s"] - u4_d)
    c_v2_20 = 0.5 * s_v2_1d_20["s"] + 0.5 * s_v2_4h_20["s"]

    series_pre = pd.DataFrame({
        "V3_1D_LS_20": s_v3_1d_20["s"],
        "V3_4H_LS_20": s_v3_4h_20["s"],
        "V3_COMBO_LS_20": c_v3_20,
        "V2_COMBO_LS_20": c_v2_20,
        "V3_COMBO_L_EXCESO_20": c_v3_ex_l,
    }, index=idx_32)

    return {
        "n_pares_1d": len(bars_1d),
        "n_pares_4h": len(bars_4h),
        "inicio": str(start_ts.date()),
        "reglas": {
            "V3_1D_PRE2021": {
                "LS_32m_20bps": stats_serie(s_v3_1d_20["s"]),
                "LS_32m_40bps": stats_serie(s_v3_1d_40["s"]),
                "L_only_exceso_32m": stats_serie(s_v3_1d_l["s"] - u1_d),
                "LS_post_margen_17m": stats_serie(s_v3_1d_20["s"][mask_mrg]),
                "turnover_x_mes": s_v3_1d_20["turn"],
            },
            "V3_4H_PRE2021": {
                "LS_32m_20bps": stats_serie(s_v3_4h_20["s"]),
                "LS_32m_40bps": stats_serie(s_v3_4h_40["s"]),
                "L_only_exceso_32m": stats_serie(s_v3_4h_l["s"] - u4_d),
                "LS_post_margen_17m": stats_serie(s_v3_4h_20["s"][mask_mrg]),
                "turnover_x_mes": s_v3_4h_20["turn"],
            },
            "V3_COMBO_1D_4H_PRE2021": {
                "LS_32m_20bps": stats_serie(c_v3_20),
                "LS_32m_40bps": stats_serie(c_v3_40),
                "L_only_exceso_32m": stats_serie(c_v3_ex_l),
                "LS_post_margen_17m": stats_serie(c_v3_20[mask_mrg]),
            },
            "V2_COMBO_1D_4H_PRE2021": {
                "LS_32m_20bps": stats_serie(c_v2_20),
                "LS_post_margen_17m": stats_serie(c_v2_20[mask_mrg]),
            },
        },
        "series_pre": series_pre,
    }
