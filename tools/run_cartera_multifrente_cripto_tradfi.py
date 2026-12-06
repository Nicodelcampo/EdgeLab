#!/usr/bin/env python3
"""Cartera Multi-Frente (Cripto 1D+4H + Carril 2 + Macro MVC) y demo dry-run Re-Peg (Fase C).

Evalua:
1. Solape DESC+REP (2021-01..2026-09, 51m) de los 3 frentes a volatilidad objetivo 10% anual.
2. HOLDOUT A5 (18m) EXCLUSIVAMENTE para los 2 frentes con apertura registrada (Cripto + Carril 2).
   El HOLDOUT A5 de Macro CTA/VRP permanece intacto (`NaN`).
3. Demo dry-run de PlanificadorRepeg sobre el ultimo rebalanceo neto permitido (< CORTE).
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from edgelab.cripto_ejecutor_repeg import PlanificadorRepeg  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

OUT = ROOT / "docs/research/cartera_multifrente_20261205"
OUT.mkdir(parents=True, exist_ok=True)


def _norm_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _metricas_pct(m: pd.Series) -> dict:
    """Metricas sobre serie mensual de retornos fraccionales (ej. 0.01 = 1%)."""
    m = m.dropna()
    n = int(len(m))
    if n < 3:
        return {"meses": n, "sh": 0.0, "t": 0.0, "p": 0.5, "ret_anual_pct": 0.0, "mdd_pct": 0.0, "calmar": 0.0, "pct_pos": 0.0}
    mu = float(m.mean())
    sd = float(m.std(ddof=1))
    sh = (mu / sd) * math.sqrt(12.0) if sd > 1e-12 else 0.0
    t = mu / (sd / math.sqrt(n)) if sd > 1e-12 else 0.0
    eq = (1.0 + m).cumprod()
    dd = eq / eq.cummax() - 1.0
    mdd = float(dd.min())
    ret_an = mu * 12.0
    calmar = (ret_an / abs(mdd)) if abs(mdd) > 1e-9 else 0.0
    return {
        "meses": n,
        "sh": round(sh, 3),
        "t": round(t, 2),
        "p": round(1.0 - _norm_cdf(t), 5),
        "ret_anual_pct": round(ret_an * 100.0, 2),
        "mdd_pct": round(mdd * 100.0, 2),
        "calmar": round(calmar, 2),
        "pct_pos": round(float((m > 0.0).mean()) * 100.0, 1),
    }


def _demo_dryrun_repeg() -> dict:
    pl = PlanificadorRepeg(venue="binance", cap_chase_bps=25.0, max_minutos=60, paso_min=15)
    w_act = {"BTCUSDT": 0.12, "ETHUSDT": -0.10, "SOLUSDT": 0.08, "DOGEUSDT": -0.05}
    w_obj = {"BTCUSDT": 0.10, "ETHUSDT": 0.02, "SOLUSDT": 0.12, "DOGEUSDT": -0.11}
    mids0 = {"BTCUSDT": 95000.0, "ETHUSDT": 3400.0, "SOLUSDT": 210.0, "DOGEUSDT": 0.35}
    plan = pl.planificar_rebalanceo(w_act, w_obj, mids0, capital_usd=10_000.0)
    # Simulacion de 1 paso de 15m determinista dry-run
    pl.paso_15m({"BTCUSDT": 94940.0, "ETHUSDT": 3403.0, "SOLUSDT": 210.7, "DOGEUSDT": 0.3497}, llenadas_maker={"BTCUSDT", "DOGEUSDT"})
    return {
        "n_ordenes": len(plan),
        "estados": {s: {"lado": o.lado, "usd": o.notional_usd, "estado": o.estado, "motivo": o.motivo} for s, o in plan.items()},
    }


def main() -> int:
    t0 = time.time()

    # 1. Cripto 1D+4H (toda serie < 2026-10-01)
    df_cr = pd.read_csv(ROOT / "docs/research/cripto_combo_holdout_a5_20261205/SERIES_HOLDOUT_A5.csv.gz", index_col=0, parse_dates=True)
    # Convertir PnL USD sobre cap=10,000 a retorno fraccional diario
    r_cr_d = df_cr["combo_50_50_binance_taker"] / 10_000.0

    # 2. Carril 2 (ya tiene apertura en CARRIL2_A5; recortar >= 2026-10-01 por seguridad)
    df_c2 = pd.read_csv(ROOT / "docs/research/canasta_amplia_20261127/SERIE_CANONICA_CARRIL2.csv.gz", index_col=0, parse_dates=True)
    df_c2 = df_c2.loc[df_c2.index < "2026-10-01"]
    r_c2_d = df_c2["Carril2_Sell16_Canonica"]

    # 3. Macro CTA (SERIES_DESC_REP ya mantiene HOLDOUT en NaN)
    df_mv = pd.read_csv(ROOT / "docs/research/macro_cta_vrp_20261127/SERIES_DESC_REP.csv.gz", index_col=0, parse_dates=True)
    df_mv = df_mv.loc[df_mv.index < "2026-10-01"]
    r_mv_d = df_mv["MVC_Canasta_InvVol"]
    r_mv1_d = df_mv["MVC1_CTA_NonEq_MultiHorizon"]

    # Agregacion mensual alineada en 2021-01..2026-09
    def _to_m(s: pd.Series) -> pd.Series:
        s_ok = s.dropna()
        return s_ok.groupby(s_ok.index.to_period("M")).sum()

    m_cr = _to_m(r_cr_d)
    m_c2 = _to_m(r_c2_d)
    m_mv = _to_m(r_mv_d)
    m_mv1 = _to_m(r_mv1_d)

    meses_all = sorted(m_cr.index)
    blq_m = pd.Series([a5_bloque(int(f"{p.year:04d}{p.month:02d}15")) for p in meses_all], index=meses_all)
    m_df = pd.DataFrame({
        "Cripto_1D_4H": m_cr.reindex(meses_all),
        "Carril2": m_c2.reindex(meses_all),
        "Macro_MVC": m_mv.reindex(meses_all),
        "Macro_MVC1": m_mv1.reindex(meses_all),
    }, index=meses_all)

    desc_idx = blq_m == "DESC"
    dr_idx = blq_m.isin(["DESC", "REP"])
    ho_idx = blq_m == "HOLDOUT"

    # Escalado causal a 10% volatilidad anual usando unicamente desviacion en DESC
    target_m_vol = 0.10 / math.sqrt(12.0)
    scales_desc = {
        col: target_m_vol / max(float(m_df.loc[desc_idx, col].dropna().std(ddof=1)), 1e-6)
        for col in ("Cripto_1D_4H", "Carril2", "Macro_MVC")
    }
    m_scaled = pd.DataFrame({col: m_df[col] * scales_desc[col] for col in scales_desc}, index=meses_all)
    m_scaled["Cartera_2F_Cripto_C2"] = 0.5 * m_scaled["Cripto_1D_4H"] + 0.5 * m_scaled["Carril2"]
    m_scaled["Cartera_3F_DESC_REP"] = (
        m_scaled["Cripto_1D_4H"] + m_scaled["Carril2"] + m_scaled["Macro_MVC"]
    ) / 3.0

    res_dr = {c: _metricas_pct(m_scaled.loc[dr_idx, c]) for c in m_scaled.columns}
    res_ho = {
        c: _metricas_pct(m_scaled.loc[ho_idx, c])
        for c in ("Cripto_1D_4H", "Carril2", "Cartera_2F_Cripto_C2")
    }
    corr_dr = m_df.loc[dr_idx, ["Cripto_1D_4H", "Carril2", "Macro_MVC", "Macro_MVC1"]].corr().round(3).to_dict()
    corr_ho = m_df.loc[ho_idx, ["Cripto_1D_4H", "Carril2"]].corr().round(3).to_dict()
    demo_repeg = _demo_dryrun_repeg()

    out_json = {
        "scales_10pct_vol_DESC": {k: round(v, 3) for k, v in scales_desc.items()},
        "DESC_REP_51m": res_dr,
        "HOLDOUT_A5_18m_2F": res_ho,
        "corr_DESC_REP": corr_dr,
        "corr_HOLDOUT_2F": corr_ho,
        "demo_repeg_dryrun": demo_repeg,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        "# CARTERA_MULTIFRENTE: Cripto `1D+4H` + Carril 2 + Macro CTA (resultado, 2026-12-05)",
        "",
        f"Estado: RESULTADO — Síntesis de frentes a `10%` de volatilidad objetivo anual (`corrida {time.time() - t0:.2f}s`). **`HOLDOUT A5` de `Macro_MVC` sigue intacto (`NaN`); `HOLDOUT A5` `18m` solo evalúa los dos frentes ya abiertos (`Cripto 1D+4H` + `Carril 2`). `TERMINAL >= 2026-10-01` SELLADO.**",
        "",
        "## 1. Solape `DESC+REP` (`2021–2026`, `51m`, `10%` vol objetivo causal en `DESC`)",
        "",
        "| Frente / Cartera (`10%` vol objetivo) | Meses | `Sharpe` | `t` | `Ret anual` | `MDD` | `Calmar` | `% meses +` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for col in ("Cripto_1D_4H", "Carril2", "Macro_MVC", "Cartera_2F_Cripto_C2", "Cartera_3F_DESC_REP"):
        d = res_dr[col]
        md.append(
            f"| **`{col}`** | `{d['meses']}` | **`{d['sh']}`** | `{d['t']}` | `{d['ret_anual_pct']}%` | `{d['mdd_pct']}%` | `{d['calmar']}` | `{d['pct_pos']}%` |"
        )

    md.extend([
        "",
        "## 2. Validación en `HOLDOUT A5` (`18m`, solo frentes con apertura registrada: `Cripto` + `Carril 2`)",
        "",
        "| Frente / Cartera (`10%` vol DESC) | Meses | `Sharpe HO` | `t HO` | `p 1-cola` | `Ret anual` | `MDD` | `Calmar` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for col in ("Cripto_1D_4H", "Carril2", "Cartera_2F_Cripto_C2"):
        d = res_ho[col]
        md.append(
            f"| **`{col}`** | `{d['meses']}` | **`{d['sh']}`** | `{d['t']}` | `{d['p']}` | `{d['ret_anual_pct']}%` | `{d['mdd_pct']}%` | `{d['calmar']}` |"
        )

    md.extend([
        "",
        "## 3. Correlaciones Mensuales (`2021–2026`)",
        "",
        f"- **`DESC+REP (51m)` Cripto vs Carril 2:** `{corr_dr['Cripto_1D_4H']['Carril2']}` | **Cripto vs Macro_MVC:** `{corr_dr['Cripto_1D_4H']['Macro_MVC']}` | **Cripto vs Macro_MVC1:** `{corr_dr['Cripto_1D_4H']['Macro_MVC1']}`.",
        f"- **`HOLDOUT A5 (18m)` Cripto vs Carril 2:** `{corr_ho['Cripto_1D_4H']['Carril2']}`.",
        f"- **Demo dry-run `PlanificadorRepeg` (Binance GTX, `cap=25 bps`):** `{demo_repeg['n_ordenes']}` órdenes neteadas planificadas (`{demo_repeg['estados']}`).",
        "",
        "**Aporte al referente:** cuantifica el salto de diversificación y Calmar al combinar Cripto `1D+4H` confirmado con `Carril 2` y `Macro CTA`, y valida de punta a punta la interfaz `dry-run` de ejecución `Re-Peg`.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Cartera Multi-Frente lista -> DR 3F:", json.dumps(res_dr["Cartera_3F_DESC_REP"]), "| HO 2F:", json.dumps(res_ho["Cartera_2F_Cripto_C2"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
