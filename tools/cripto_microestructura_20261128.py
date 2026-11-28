#!/usr/bin/env python3
"""CRIPTO-MICROESTRUCTURA-PIT: 4 Mecanismos Estructurales No-OHLC en 226 Perpetuos PIT (2021 -> 2026-09).

Pre-registro: docs/research/cripto_microestructura_20261128/PREREGISTRO.md (K32/K51/K58/K64).
Evalua ESTRICTAMENTE sobre DESC (39m) y REP (12m); HOLDOUT A5 (18m) y >=2026-10-01 SELLADOS (NaN).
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
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402

PRE = "docs/research/cripto_microestructura_20261128/PREREGISTRO.md"
BASIS_DIR = ROOT / "data/crypto_binance_pit_basis_1d"
OUT = ROOT / "docs/research/cripto_microestructura_20261128"
OUT.mkdir(parents=True, exist_ok=True)


def _z_cs(df: pd.DataFrame) -> pd.DataFrame:
    mu = df.mean(axis=1)
    sd = df.std(axis=1).replace(0.0, np.nan)
    return df.sub(mu, axis=0).div(sd, axis=0)


def _top_bot_positions(score: pd.DataFrame, E: pd.DataFrame, inv_vol: pd.DataFrame, k_side: int = 4, min_n: int = 10) -> pd.DataFrame:
    sc = score.where(E)
    rk_hi = sc.rank(axis=1, ascending=False, method="first")
    rk_lo = sc.rank(axis=1, ascending=True, method="first")
    n_act = sc.notna().sum(axis=1).to_numpy()[:, None]
    p = pd.DataFrame(0.0, index=sc.index, columns=sc.columns)
    p[(rk_hi <= k_side) & (n_act >= min_n) & (sc > 0)] = 1.0
    p[(rk_lo <= k_side) & (n_act >= min_n) & (sc < 0)] = -1.0
    # Para rankings puros donde todos tienen signo variado usar umbral directo sobre ranking
    if (p.abs().sum(axis=1) > 0).mean() < 0.40:
        p = pd.DataFrame(0.0, index=sc.index, columns=sc.columns)
        p[(rk_hi <= k_side) & (n_act >= min_n)] = 1.0
        p[(rk_lo <= k_side) & (n_act >= min_n)] = -1.0
    return _stagger_weights(_normalize_active_neutral(p, inv_vol, max_w=0.20), E, 5)


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()
    u = pd.read_csv(ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv")
    ascii_syms = {s for s in u["simbolo"].unique() if str(s).isascii() and s not in TRADFI_EXCLUDE}
    bars = {s: df for s, df in fetch_all_pit_fast(u).items() if s in ascii_syms}
    ofi_map = fetch_all_ofi_fast(u, set(bars.keys()))

    basis_map = {}
    for sym in bars:
        bp = BASIS_DIR / f"{sym}_basis_1d.parquet"
        if bp.exists():
            bdf = pd.read_parquet(bp)
            if len(bdf):
                if bdf.index.tz is not None:
                    bdf.index = bdf.index.tz_convert("UTC").tz_localize(None)
                assert not (bdf.index >= pd.Timestamp("2026-10-01")).any()
                basis_map[sym] = bdf.iloc[:, 0]

    C = pd.DataFrame({s: df["close"] for s, df in bars.items()}).sort_index()
    F = pd.DataFrame({s: df["funding"] for s, df in bars.items()}).reindex(C.index).fillna(0.0)
    QV = pd.DataFrame({s: df["qvol"] for s, df in ofi_map.items()}).reindex(C.index)
    CNT = pd.DataFrame({s: df["count"] for s, df in ofi_map.items()}).reindex(C.index)
    TQV = pd.DataFrame({s: df["taker_qvol"] for s, df in ofi_map.items()}).reindex(C.index)
    BAS = pd.DataFrame({s: basis_map[s] for s in basis_map}).reindex(C.index)

    for df in (C, F, QV, CNT, TQV, BAS):
        if df.index.tz is not None:
            df.index = df.index.tz_localize(None)
    C = C[C.index < CORTE]
    F, QV, CNT, TQV, BAS = F.reindex(C.index), QV.reindex(C.index), CNT.reindex(C.index), TQV.reindex(C.index), BAS.reindex(C.index)

    r_safe = _safe_close_returns(C).where(lambda x: x.abs() <= 2.5, 0.0)
    vol60 = r_safe.rolling(60, min_periods=30).std() * np.sqrt(365.0)
    vol30 = r_safe.rolling(30, min_periods=15).std() * np.sqrt(365.0)
    inv_vol = (1.0 / vol30.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)

    # Elegibilidad PIT identica a cripto_ofi_20261127.py
    mkey = C.index.to_period("M").astype(str)
    top_map = {m: set(g["simbolo"]) for m, g in u.groupby("mes")}
    pit_m = pd.DataFrame(False, index=C.index, columns=C.columns)
    for i, m in enumerate(mkey):
        if m in top_map:
            cols_ok = [c for c in top_map[m] if c in pit_m.columns]
            pit_m.iloc[i, pit_m.columns.get_indexer(cols_ok)] = True
    rk_vol = QV.rolling(30, min_periods=15).mean().rank(axis=1, ascending=False, method="first")
    cand = pit_m & (vol60 >= 0.25) & C.notna()
    E_hyst = pd.DataFrame(False, index=C.index, columns=C.columns)
    prev = pd.Series(False, index=C.columns)
    for i in range(len(C)):
        cur = (cand.iloc[i] & (rk_vol.iloc[i] <= 20)) | (prev & (rk_vol.iloc[i] <= 25) & cand.iloc[i])
        E_hyst.iloc[i] = cur
        prev = cur

    # 1. CM1_Crowding_Unwind: funding+basis extremos opuestos al flujo taker 5d
    ofi = ((2.0 * TQV - QV) / QV.clip(lower=1e-6)).clip(-1.0, 1.0)
    crowd_7d = 0.5 * _z_cs(F.rolling(7, min_periods=4).sum().where(E_hyst)) + 0.5 * _z_cs(BAS.rolling(7, min_periods=4).mean().where(E_hyst))
    ofi_5d_z = _z_cs(ofi.rolling(5, min_periods=3).mean().where(E_hyst))
    sc1 = pd.DataFrame(np.where(crowd_7d * ofi_5d_z < 0, -crowd_7d * ofi_5d_z.abs(), 0.0), index=C.index, columns=C.columns)
    w1 = _top_bot_positions(sc1, E_hyst, inv_vol)

    # 2. CM2_Amihud_Illiq_Rev_5d: reversion corta en iliquidez alta
    amihud_5d = (r_safe.abs() / QV.clip(lower=1e4)).rolling(5, min_periods=3).mean().where(E_hyst)
    illiq_rk = amihud_5d.rank(axis=1, pct=True)
    r5 = r_safe.rolling(5, min_periods=3).sum().where(E_hyst)
    sc2 = (-_z_cs(r5)) * illiq_rk
    w2 = _top_bot_positions(sc2, E_hyst, inv_vol)

    # 3. CM3_ResidRev_5d_BTC: reversion del retorno residual beta-BTC 5d
    btc_r = r_safe["BTCUSDT"]
    v_b = btc_r.rolling(60, min_periods=25).var().clip(lower=1e-7)
    beta_60 = pd.DataFrame({c: (r_safe[c].rolling(60, min_periods=25).cov(btc_r) / v_b).clip(0.2, 2.5) for c in C.columns}, index=C.index)
    r5_btc = btc_r.rolling(5, min_periods=3).sum()
    resid_5d = (r5 - beta_60.mul(r5_btc, axis=0)).where(E_hyst)
    sc3 = -_z_cs(resid_5d)
    w3 = _top_bot_positions(sc3, E_hyst, inv_vol)

    # 4. CM4_Flow_Efficiency_14d: eficiencia direccional * aceleracion de numero de trades
    eff_14 = (C - C.shift(14)) / C.diff().abs().rolling(14, min_periods=8).sum().clip(lower=1e-9)
    act_14 = np.log1p(CNT.rolling(14, min_periods=8).mean() / CNT.rolling(60, min_periods=25).mean().clip(lower=1.0))
    sc4 = _z_cs((eff_14 * act_14).where(E_hyst))
    w4 = _top_bot_positions(sc4, E_hyst, inv_vol)

    w_map = {
        "CM1_Crowding_Unwind": w1,
        "CM2_Amihud_Illiq_Rev_5d": w2,
        "CM3_ResidRev_5d_BTC": w3,
        "CM4_Flow_Efficiency_14d": w4,
    }

    idx_eval = C.index[(C.index >= "2021-01-01") & (C.index < CORTE)]
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_eval], index=idx_eval)
    mask_dr = blq.isin(["DESC", "REP"])
    exigir_sin_holdout_no_abierto(idx_eval[mask_dr].strftime("%Y%m%d").astype(int).tolist(), "CRIPTO_MICROESTRUCTURA_PIT")

    # Series existentes para medir ortogonalidad en DESC+REP
    cr3_dr = pd.read_csv(ROOT / "docs/research/cripto_pit_v3_20261127/SERIES_CRIPTO_PIT_V3_DR.csv.gz", index_col=0, parse_dates=True)
    ofi_dr = pd.read_csv(ROOT / "docs/research/cripto_ofi_20261127/SERIES_CRIPTO_OFI_DR.csv.gz", index_col=0, parse_dates=True)
    xsm_m = cr3_dr["CR3_XSMOM_21d_Stag5d"].dropna().groupby(lambda d: d.to_period("M")).sum()
    ofi1_m = ofi_dr["OFI1_TakerFlow_21d_Stag5d"].dropna().groupby(lambda d: d.to_period("M")).sum()
    btc_eval = btc_r.reindex(idx_eval).fillna(0.0)

    out_rules = {}
    dr_20 = pd.DataFrame(index=idx_eval)
    dr_40 = pd.DataFrame(index=idx_eval)

    for name, W in w_map.items():
        s20, _, turn_m, dh = _pnl(C, W, F, 20 / 10_000.0, r_override=r_safe)
        s40, _, _, _ = _pnl(C, W, F, 40 / 10_000.0, r_override=r_safe)
        s20_dr = s20.reindex(idx_eval).where(mask_dr, np.nan)
        s40_dr = s40.reindex(idx_eval).where(mask_dr, np.nan)
        dr_20[name] = s20_dr
        dr_40[name] = s40_dr

        d_sub = s20_dr[blq == "DESC"]
        r_sub = s20_dr[blq == "REP"]
        tot_d = float(d_sub.sum())
        top5 = round(float(d_sub.nlargest(5).sum()) / tot_d, 3) if tot_d > 1e-6 else 9.99
        m_dr = s20_dr.dropna().groupby(lambda d: d.to_period("M")).sum()
        out_rules[name] = {
            "turnover_x_mes": turn_m,
            "delist_hits": dh,
            "top5_days_share_DESC": top5,
            "DESC": stats_serie(d_sub),
            "REP": stats_serie(r_sub),
            "DESC_REP": stats_serie(s20_dr),
            "bps_40_DR": stats_serie(s40_dr),
            "corr_BTC": round(float(s20_dr[mask_dr].corr(btc_eval[mask_dr])), 3),
            "corr_XSMOM": round(float(m_dr.corr(xsm_m.reindex(m_dr.index).dropna())), 3),
            "corr_OFI1": round(float(m_dr.corr(ofi1_m.reindex(m_dr.index).dropna())), 3),
        }

    # Canasta causal DESC: reglas con DESC usd_mes > 0 y top5 < 0.65
    alive = [k for k, v in out_rules.items() if v["DESC"]["usd_mes"] > 0 and v["top5_days_share_DESC"] < 0.65]
    if not alive:
        alive = [k for k, v in out_rules.items() if v["DESC_REP"]["usd_mes"] > 0]
    weights_desc = {}
    if alive:
        inv_s = {k: 1.0 / max(float(dr_20[k][blq == "DESC"].std(ddof=1)), 1e-6) for k in alive}
        sm = sum(inv_s.values())
        weights_desc = {k: round(v / sm, 4) for k, v in inv_s.items()}
        can_20 = sum(weights_desc[k] * dr_20[k] for k in alive).where(mask_dr, np.nan)
        can_40 = sum(weights_desc[k] * dr_40[k] for k in alive).where(mask_dr, np.nan)
    else:
        can_20 = pd.Series(0.0, index=idx_eval).where(mask_dr, np.nan)
        can_40 = can_20.copy()

    dr_20["CM_Canasta_InvVol"] = can_20
    dr_20.to_csv(OUT / "SERIES_DESC_REP.csv.gz")

    m_can = can_20.dropna().groupby(lambda d: d.to_period("M")).sum()
    can_res = {
        "incluidas_DESC": alive,
        "pesos_DESC": weights_desc,
        "DESC": stats_serie(can_20[blq == "DESC"]),
        "REP": stats_serie(can_20[blq == "REP"]),
        "DESC_REP": stats_serie(can_20),
        "bps_40_DR": stats_serie(can_40),
        "corr_XSMOM": round(float(m_can.corr(xsm_m.reindex(m_can.index).dropna())), 3) if len(alive) else None,
        "corr_OFI1": round(float(m_can.corr(ofi1_m.reindex(m_can.index).dropna())), 3) if len(alive) else None,
    }

    res = {"n_coins": len(bars), "n_basis": len(basis_map), "n_ofi": len(ofi_map), "rules": out_rules, "CM_Canasta_InvVol": can_res}
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        "# CRIPTO-MICROESTRUCTURA-PIT: 4 Mecanismos Estructurales (`2021–2026-09`, resultado)",
        "",
        "Estado: RESULTADO — campaña EF2 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`5` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS (`NaN`).**",
        "",
        "| Mecanismo (`20 bps + funding`, `51m DR`) | Rot/m | `DESC Sh / t` | `REP Sh / t` | `DR Sh / t` | `40 bps Sh` | `corr XSMOM` | `corr OFI1` | `top5 D` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for k, v in out_rules.items():
        md.append(
            f"| `{k}` | `{v['turnover_x_mes']}x` | `{v['DESC']['sharpe']} / {v['DESC']['t_mes']}` | `{v['REP']['sharpe']} / {v['REP']['t_mes']}` | "
            f"**`{v['DESC_REP']['sharpe']} / {v['DESC_REP']['t_mes']}`** | `{v['bps_40_DR']['sharpe']}` | `{v['corr_XSMOM']}` | `{v['corr_OFI1']}` | `{v['top5_days_share_DESC']}` |"
        )
    md.append(
        f"| **`CM_Canasta_InvVol`** ({', '.join(alive) or 'ninguna'}) | — | `{can_res['DESC']['sharpe']} / {can_res['DESC']['t_mes']}` | `{can_res['REP']['sharpe']} / {can_res['REP']['t_mes']}` | "
        f"**`{can_res['DESC_REP']['sharpe']} / {can_res['DESC_REP']['t_mes']}`** | `{can_res['bps_40_DR']['sharpe']}` | `{can_res['corr_XSMOM']}` | `{can_res['corr_OFI1']}` | — |"
    )
    md.extend([
        "",
        "Diagnóstico de grilla: cero grilla paramétrica (`4` reglas fijas sobre OHLC/funding/basis/OFI + `1` canasta causal `DESC`).",
        "Episodios: evaluado estrictamente en `DESC` (`39m`) + `REP` (`12m`); `HOLDOUT A5` (`18m`) sellado en `NaN`.",
        "",
        "Aporte al referente: explora 4 señales estructurales no-OHLC sobre los 226 perpetuos PIT ya en disco con `HOLDOUT A5` sellado.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Listo CRIPTO-MICROESTRUCTURA en {time.time()-t0:.1f}s ->", json.dumps({k: v["DESC_REP"] for k, v in out_rules.items()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
