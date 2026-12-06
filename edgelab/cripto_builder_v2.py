"""Mini-Builder Cripto de Flujo v2 (CRIPTO_BUILDER_FLUJO_V2).

Mejoras estructurales sobre v1 sobre el mismo universo PIT Binance USDT-M (< 2026-10-01):
1. Sin inversion de signo en multiplicaciones: actividad (`log1p(cnt_14/cnt_60)`) y ticket (`rank(pct=True)`)
   son estrictamente no negativos (>= 0).
2. Seleccion causal por 3 familias economicas (`OFI_TAKER`, `EFF_ACTIVITY`, `XSMOM_FLOW`) sin greedy ciego.
3. `Signal Netting` real: combina primero los pesos (`W_net`) antes de simular ejecucion en
   `edgelab/cripto_simulador.py` (5 perfiles de venue + curva de capacidad $10k..$2M).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from cripto_ofi_20261127 import fetch_all_ofi_fast  # noqa: E402
from cripto_pit_v2 import (  # noqa: E402
    CORTE,
    TRADFI_EXCLUDE,
    _safe_close_returns,
    fetch_all_pit_fast,
    stats_serie,
)
from edgelab.cripto_builder_flujo import (  # noqa: E402
    _assert_sin_terminal,
    _elegibilidad_pit_hyst,
    _pesos_top_bot,
    _top5_share,
    _z_cs,
)
from edgelab.cripto_simulador import PERFILES_VENUE, simular_cartera_cripto  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

FAMILIAS_V2: dict[str, tuple[str, ...]] = {
    "OFI_TAKER": (
        "F1_OFI_Z21_S5",
        "F1_OFI_PERSIST14_S10",
        "F1_OFI_WHALE14_S5",
        "F1_OFI_SIGNEDVOL14_S10",
    ),
    "EFF_ACTIVITY": (
        "F2_CM4_EFF_CNT14_S5",
        "F2_EFF_SIGNEDVOL14_S5",
        "F2_EFF_SIGNEDVOL14_S10",
        "F2_EFF_OFIACCEL14_S5",
    ),
    "XSMOM_FLOW": (
        "F3_XSMOM_21_S5",
        "F3_XSMOM_OFI21_S5",
        "F3_XSMOM_CNT14_S10",
        "F3_IMPACT_OFI14_S10",
    ),
}

REFERENCIAS_V2: tuple[str, ...] = (
    "F2_CM4_EFF_CNT14_S5",
    "F1_OFI_Z21_S5",
    "F3_XSMOM_21_S5",
)


from edgelab.cripto_builder_flujo import _norm_idx  # noqa: E402  (la misma; no copiar)


def cargar_paneles_ohlc_flujo() -> dict:
    """Carga O, H, L, C, F, QV, CNT, TQV y elegibilidad PIT desde parquets cacheados (< CORTE)."""
    u = pd.read_csv(ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv")
    ascii_syms = {s for s in u["simbolo"].unique() if str(s).isascii() and s not in TRADFI_EXCLUDE}
    bars = {s: _norm_idx(df) for s, df in fetch_all_pit_fast(u).items() if s in ascii_syms}
    ofi_map = {s: _norm_idx(df) for s, df in fetch_all_ofi_fast(u, set(bars.keys())).items()}

    C = pd.DataFrame({s: df["close"] for s, df in bars.items()}).sort_index()
    O = pd.DataFrame({s: df["open"] for s, df in bars.items()}).reindex(C.index)
    H = pd.DataFrame({s: df["high"] for s, df in bars.items()}).reindex(C.index)
    L = pd.DataFrame({s: df["low"] for s, df in bars.items()}).reindex(C.index)
    F = pd.DataFrame({s: df["funding"] for s, df in bars.items()}).reindex(C.index).fillna(0.0)
    QV = pd.DataFrame({s: df["qvol"] for s, df in ofi_map.items()}).reindex(C.index)
    CNT = pd.DataFrame({s: df["count"] for s, df in ofi_map.items()}).reindex(C.index)
    TQV = pd.DataFrame({s: df["taker_qvol"] for s, df in ofi_map.items()}).reindex(C.index)

    _assert_sin_terminal(C.index)
    C = C[C.index < CORTE]
    O, H, L = O.reindex(C.index), H.reindex(C.index), L.reindex(C.index)
    F = F.reindex(C.index).fillna(0.0)
    QV, CNT, TQV = QV.reindex(C.index), CNT.reindex(C.index), TQV.reindex(C.index)

    r_safe = _safe_close_returns(C, max_gap=5).where(lambda x: x.abs() <= 2.5, 0.0)
    vol60 = r_safe.rolling(60, min_periods=30).std() * np.sqrt(365.0)
    vol30 = r_safe.rolling(30, min_periods=15).std() * np.sqrt(365.0)
    inv_vol = (1.0 / vol30.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)
    E_hyst = _elegibilidad_pit_hyst(C, QV, u, vol60)

    return {
        "n_coins": len(bars),
        "n_ofi": len(ofi_map),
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


def calcular_bloques_v2(
    C: pd.DataFrame,
    QV: pd.DataFrame,
    CNT: pd.DataFrame,
    TQV: pd.DataFrame,
    E_hyst: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Construye rasgos causales sin inversion de signo en multiplicadores positivos."""
    _assert_sin_terminal(C.index)
    qv_pos = QV.clip(lower=1e-6)
    cnt_pos = CNT.clip(lower=1.0)
    r_causal = C.pct_change(fill_method=None).where(lambda x: x.abs() <= 2.5, 0.0)
    vol30_c = r_causal.rolling(30, min_periods=15).std().clip(lower=0.005)

    ofi = ((2.0 * TQV - QV) / qv_pos).clip(-1.0, 1.0)
    ofi_z14 = ofi.rolling(14, min_periods=8).mean() / ofi.rolling(14, min_periods=8).std().clip(lower=1e-4)
    ofi_z21 = ofi.rolling(21, min_periods=10).mean() / ofi.rolling(21, min_periods=10).std().clip(lower=1e-4)
    ofi_pers14 = (ofi > 0.0).astype(float).where(ofi.notna()).rolling(14, min_periods=8).mean() - 0.5
    ofi_accel = ofi.rolling(5, min_periods=3).mean() - ofi.rolling(21, min_periods=10).mean()

    # Magnitudes estrictamente no negativas para multiplicacion sin inversion de signo
    cnt_ratio14 = np.log1p(
        (cnt_pos.rolling(14, min_periods=8).mean() / cnt_pos.rolling(60, min_periods=25).mean().clip(lower=1.0)).clip(lower=0.0)
    )
    avg_ticket_rk = (
        np.log((qv_pos / cnt_pos).clip(lower=1.0))
        .rolling(14, min_periods=8)
        .mean()
        .where(E_hyst)
        .rank(axis=1, pct=True)
    )
    signed_vol14 = (
        ofi * np.log1p((qv_pos / qv_pos.rolling(60, min_periods=25).mean().clip(lower=1.0)).clip(lower=0.0))
    ).rolling(14, min_periods=8).mean()
    eff14 = (C - C.shift(14)) / C.diff().abs().rolling(14, min_periods=8).sum().clip(lower=1e-9)
    impact14 = (r_causal / np.log1p(qv_pos.clip(lower=1.0))).rolling(14, min_periods=8).mean()

    xsmom21 = C.pct_change(21, fill_method=None) / vol30_c
    xsmom14 = C.pct_change(14, fill_method=None) / vol30_c

    return {
        "ofi_z14": ofi_z14,
        "ofi_z21": ofi_z21,
        "ofi_pers14": ofi_pers14,
        "ofi_accel": ofi_accel,
        "cnt_ratio14": cnt_ratio14,
        "avg_ticket_rk": avg_ticket_rk,
        "signed_vol14": signed_vol14,
        "eff14": eff14,
        "impact14": impact14,
        "xsmom21": xsmom21,
        "xsmom14": xsmom14,
    }


def generar_pesos_v2(
    C: pd.DataFrame,
    QV: pd.DataFrame,
    CNT: pd.DataFrame,
    TQV: pd.DataFrame,
    E_hyst: pd.DataFrame,
    inv_vol: pd.DataFrame,
    k_side: int = 4,
    min_n: int = 10,
) -> dict[str, pd.DataFrame]:
    """Genera los pesos causales de los 12 candidatos v2 agrupados en 3 familias."""
    b = calcular_bloques_v2(C, QV, CNT, TQV, E_hyst)
    z_sv = _z_cs(b["signed_vol14"].where(E_hyst))
    z_eff = _z_cs(b["eff14"].where(E_hyst))
    z_acc = _z_cs(b["ofi_accel"].where(E_hyst))
    z_oz21 = _z_cs(b["ofi_z21"].where(E_hyst))
    z_oz14 = _z_cs(b["ofi_z14"].where(E_hyst))
    z_xs21 = _z_cs(b["xsmom21"].where(E_hyst))
    z_imp = _z_cs(b["impact14"].where(E_hyst))

    recetas: list[tuple[str, pd.DataFrame, int]] = [
        ("F1_OFI_Z21_S5", z_oz21, 5),
        ("F1_OFI_PERSIST14_S10", _z_cs(b["ofi_pers14"].where(E_hyst)), 10),
        ("F1_OFI_WHALE14_S5", _z_cs((b["ofi_z14"] * b["avg_ticket_rk"]).where(E_hyst)), 5),
        ("F1_OFI_SIGNEDVOL14_S10", z_sv, 10),
        ("F2_CM4_EFF_CNT14_S5", _z_cs((b["eff14"] * b["cnt_ratio14"]).where(E_hyst)), 5),
        ("F2_EFF_SIGNEDVOL14_S5", z_sv + z_eff, 5),
        ("F2_EFF_SIGNEDVOL14_S10", z_sv + z_eff, 10),
        ("F2_EFF_OFIACCEL14_S5", z_acc + z_eff, 5),
        ("F3_XSMOM_21_S5", z_xs21, 5),
        ("F3_XSMOM_OFI21_S5", z_xs21 + z_oz21, 5),
        ("F3_XSMOM_CNT14_S10", _z_cs((b["xsmom14"] * b["cnt_ratio14"]).where(E_hyst)), 10),
        ("F3_IMPACT_OFI14_S10", z_oz14 + z_imp, 10),
    ]

    return {
        cname: _pesos_top_bot(sc, E_hyst, inv_vol, k_side=k_side, min_n=min_n, k_stag=k_stag)
        for cname, sc, k_stag in recetas
    }


def _seleccionar_por_familia(
    cand_m: pd.DataFrame,
    cand_d: pd.DataFrame,
    train_periods: list[pd.Period],
    min_sh: float = 0.20,
    familias: dict[str, tuple[str, ...]] | None = None,
) -> dict[str, float]:
    """Elige el mejor candidato estable de cada familia (Sharpe > min_sh, top5 < 0.65) con shrinkage 50/50."""
    if len(train_periods) < 6:
        return {}
    fams = FAMILIAS_V2 if familias is None else familias
    m_tr = cand_m.loc[train_periods]
    d_tr = cand_d.loc[cand_d.index.to_period("M").isin(train_periods)]

    elegidos: list[str] = []
    for _fam, miembros in fams.items():
        mejor_c: str | None = None
        mejor_sc = -1e9
        for c in miembros:
            if c not in m_tr.columns:
                continue
            ms = m_tr[c].dropna()
            if len(ms) < 6:
                continue
            sd = float(ms.std(ddof=1))
            if sd <= 1e-12:
                continue
            sh = math.sqrt(12.0) * float(ms.mean()) / sd
            if sh <= min_sh:
                continue
            t5 = _top5_share(d_tr[c])
            if t5 >= 0.65:
                continue
            sc = sh * max(0.0, 1.0 - t5)
            if sc > mejor_sc:
                mejor_sc = sc
                mejor_c = c
        if mejor_c is not None:
            elegidos.append(mejor_c)

    if not elegidos:
        return {}
    inv_sd = {c: 1.0 / max(float(m_tr[c].std(ddof=1)), 1e-6) for c in elegidos}
    tot_inv = sum(inv_sd.values())
    eq_w = 1.0 / len(elegidos)
    return {c: 0.5 * (inv_sd[c] / tot_inv) + 0.5 * eq_w for c in elegidos}


def _correr_wf_familia(
    cand_d: pd.DataFrame,
    blq: pd.Series,
    min_train_m: int = 12,
    min_sh: float = 0.20,
    familias: dict[str, tuple[str, ...]] | None = None,
) -> tuple[pd.Series, list[dict]]:
    """Walk-forward mensual causal con seleccion por familia (sin netting)."""
    mask_dr = blq.isin(["DESC", "REP"])
    cand_dr = cand_d.where(mask_dr, np.nan)
    p_idx = cand_dr.index.to_period("M")

    mes_blq: dict[pd.Period, str] = {}
    for p, grp in blq[mask_dr].groupby(blq[mask_dr].index.to_period("M")):
        vals = set(grp.values)
        if "DESC" in vals and "REP" not in vals:
            mes_blq[p] = "DESC"
        elif "REP" in vals and "DESC" not in vals:
            mes_blq[p] = "REP"

    meses_eval = sorted(mes_blq.keys())
    cand_m = cand_dr.groupby(p_idx).sum().reindex(meses_eval)
    meses_desc = [p for p in meses_eval if mes_blq[p] == "DESC"]

    wf_s = pd.Series(np.nan, index=cand_d.index, dtype=float)
    hist: list[dict] = []
    for p in meses_eval:
        train_p = [dp for dp in meses_desc if dp < p]
        if len(train_p) < min_train_m:
            continue
        w = _seleccionar_por_familia(cand_m, cand_dr, train_p, min_sh=min_sh, familias=familias)
        m_mask = (p_idx == p) & mask_dr
        wf_s.loc[m_mask] = sum(wt * cand_dr.loc[m_mask, c] for c, wt in w.items()) if w else 0.0
        hist.append({"mes": str(p), "bloque": mes_blq[p], "elegidos": {k: round(float(v), 4) for k, v in w.items()}})

    return wf_s, hist


def _evaluar_en_simulador(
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
    use_mask = mask_dr if active_mask is None else (mask_dr & active_mask)
    pnl_dr = sim["pnl_neto"].reindex(idx_eval).where(use_mask, np.nan)
    stress_dr = sim["pnl_stress"].reindex(idx_eval).where(use_mask, np.nan)
    return {
        "pnl_dr": pnl_dr,
        "stress_dr": stress_dr,
        "DESC": stats_serie(pnl_dr[blq == "DESC"]),
        "REP": stats_serie(pnl_dr[blq == "REP"]),
        "DESC_REP": stats_serie(pnl_dr[use_mask]),
        "stress_DR": stats_serie(stress_dr[use_mask]),
        "turnover_x_mes": sim["turnover_x_mes"],
        "delist_hits": sim["delist_hits"],
        "maker_fill_rate": sim["maker_fill_rate"],
        "avg_cost_bps_rt": sim["avg_cost_bps_rt"],
        "max_squeeze_usd": sim["max_squeeze_usd"],
        "mdd_intradia_usd": sim["mdd_intradia_usd"],
    }


def ejecutar_builder_v2(
    paneles: dict,
    min_train_m: int = 12,
    min_sh: float = 0.20,
    n_placebo: int = 20,
    seed: int = 42,
    fecha_inicio: str = "2021-01-01",
    perfiles: tuple[str, ...] = tuple(PERFILES_VENUE.keys()),
    capacidades_usd: tuple[float, ...] = (10_000.0, 100_000.0, 500_000.0, 2_000_000.0),
) -> dict:
    """Corre los 12 candidatos v2, V2_WF_FAMILIA_NET, V2_ENS_FAMILIA_NET, 20 placebos y venues/capacidad."""
    C = paneles["C"]
    _assert_sin_terminal(C.index)
    idx_eval = C.index[(C.index >= fecha_inicio) & (C.index < CORTE)]
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_eval], index=idx_eval)
    assert not blq.isin(["TERMINAL"]).any(), "Brecha TERMINAL detectada!"
    mask_dr = blq.isin(["DESC", "REP"])

    pesos = generar_pesos_v2(
        paneles["C"],
        paneles["QV"],
        paneles["CNT"],
        paneles["TQV"],
        paneles["E_hyst"],
        paneles["inv_vol"],
    )

    cand_d_taker = pd.DataFrame(index=idx_eval)
    cand_meta = {}
    for cname, W in pesos.items():
        ev = _evaluar_en_simulador(paneles, W, idx_eval, blq, mask_dr, perfil="binance_taker", capital_usd=10_000.0)
        cand_d_taker[cname] = ev["pnl_dr"]
        cand_meta[cname] = {k: v for k, v in ev.items() if k not in ("pnl_dr", "stress_dr")}

    # 1. V2_WF_FAMILIA_NET: seleccion causal mensual -> netting en W_wf -> simulador real
    wf_no_net, hist_wf = _correr_wf_familia(cand_d_taker, blq, min_train_m=min_train_m, min_sh=min_sh)
    W_wf_net = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    p_idx_full = C.index.to_period("M")
    wf_act_eval = pd.Series(False, index=idx_eval)
    for item in hist_wf:
        p = pd.Period(item["mes"], freq="M")
        w = item["elegidos"]
        m_eval = (idx_eval.to_period("M") == p) & mask_dr
        wf_act_eval.loc[m_eval] = True
        if w:
            m_full = C.index.isin(idx_eval[m_eval]) & (p_idx_full == p)
            comb = sum(wt * pesos[c].loc[m_full] for c, wt in w.items())
            W_wf_net.loc[m_full] = comb

    # 2. V2_ENS_FAMILIA_NET: seleccion unica en DESC -> netting en W_ens -> simulador real
    desc_periods = sorted({p for p, g in blq[blq == "DESC"].groupby(blq[blq == "DESC"].index.to_period("M")) if len(g) > 0})
    cand_m_desc = cand_d_taker[blq == "DESC"].groupby(cand_d_taker[blq == "DESC"].index.to_period("M")).sum()
    ens_w = _seleccionar_por_familia(cand_m_desc, cand_d_taker[blq == "DESC"], desc_periods, min_sh=min_sh)
    if ens_w:
        W_ens_net = sum(wt * pesos[c] for c, wt in ens_w.items())
        ens_no_net = sum(wt * cand_d_taker[c] for c, wt in ens_w.items()).where(mask_dr, np.nan)
    else:
        W_ens_net = pd.DataFrame(0.0, index=C.index, columns=C.columns)
        ens_no_net = pd.Series(0.0, index=idx_eval).where(mask_dr, np.nan)

    # 3. Evaluacion por venue (y capacidad en binance_taker + binance_bnb_postonly)
    evals: dict[str, dict] = {"V2_WF_FAMILIA_NET": {}, "V2_ENS_FAMILIA_NET": {}}
    for ref in REFERENCIAS_V2:
        evals[ref] = {}

    w_objetos = {
        "V2_WF_FAMILIA_NET": (W_wf_net, wf_act_eval),
        "V2_ENS_FAMILIA_NET": (W_ens_net, None),
        **{ref: (pesos[ref], None) for ref in REFERENCIAS_V2},
    }

    for nombre, (W_obj, amask) in w_objetos.items():
        por_perfil = {}
        for pf in perfiles:
            por_perfil[pf] = _evaluar_en_simulador(
                paneles, W_obj, idx_eval, blq, mask_dr, active_mask=amask, perfil=pf, capital_usd=10_000.0
            )
        por_cap = {}
        for cap in capacidades_usd:
            por_cap[str(int(cap))] = {
                "binance_taker": _evaluar_en_simulador(
                    paneles, W_obj, idx_eval, blq, mask_dr, active_mask=amask, perfil="binance_taker", capital_usd=cap
                ),
                "binance_bnb_postonly": _evaluar_en_simulador(
                    paneles, W_obj, idx_eval, blq, mask_dr, active_mask=amask, perfil="binance_bnb_postonly", capital_usd=cap
                ),
            }
        evals[nombre] = {"por_perfil": por_perfil, "por_capital": por_cap}

    # 4. Ahorro exacto de Signal Netting (W_net vs promedio ponderado sin netting)
    turn_wf_nonet = round(
        float(np.mean([sum(wt * cand_meta[c]["turnover_x_mes"] for c, wt in x["elegidos"].items()) for x in hist_wf if x["elegidos"]]))
        if any(x["elegidos"] for x in hist_wf)
        else 0.0,
        2,
    )
    turn_ens_nonet = round(sum(wt * cand_meta[c]["turnover_x_mes"] for c, wt in ens_w.items()), 2) if ens_w else 0.0

    # 5. Placebos del proceso WF por familia (20 semillas de signo mensual +-1)
    rng = np.random.default_rng(seed)
    p_eval = idx_eval.to_period("M")
    meses_unicos = sorted(p_eval[mask_dr].unique())
    placebo_sh: list[float] = []
    for _ in range(n_placebo):
        flips = {p: float(rng.choice([-1.0, 1.0])) for p in meses_unicos}
        day_sign = pd.Series([flips.get(p, 1.0) for p in p_eval], index=idx_eval)
        wf_p, _ = _correr_wf_familia(cand_d_taker.mul(day_sign, axis=0), blq, min_train_m=min_train_m, min_sh=min_sh)
        placebo_sh.append(float(stats_serie(wf_p[mask_dr])["sharpe"]))

    sh_wf_net = float(evals["V2_WF_FAMILIA_NET"]["por_perfil"]["binance_taker"]["DESC_REP"]["sharpe"])
    n_ge = sum(1 for s in placebo_sh if s >= sh_wf_net)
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
        "ens_no_net_DR": stats_serie(ens_no_net[mask_dr]),
        "turn_wf_nonet": turn_wf_nonet,
        "turn_ens_nonet": turn_ens_nonet,
        "ens_pesos_desc": {k: round(float(v), 4) for k, v in ens_w.items()},
        "placebo_wf_sh_dr": [round(float(x), 3) for x in placebo_sh],
        "p_placebo_wf": p_placebo_wf,
    }
