#!/usr/bin/env python3
"""Evaluador de preparación K27 del 3er Frente Ortogonal (`Macro_MVC` vs `MetaSimu ETFs/Futuros D1`) + Sintesis Multi-Frente.

Lectura ESTRICTAMENTE en `DESC+REP` (`HOLDOUT A5` sellado y verificado `NaN`; 0 aperturas de holdout).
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

from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from edgelab.research import holdout_ventanas as HV  # noqa: E402
from run_cartera_multifrente_cripto_tradfi import _metricas_pct  # noqa: E402

OUT = ROOT / "docs/research/tercer_frente_k27_20261206"
OUT.mkdir(parents=True, exist_ok=True)


def _to_m(s: pd.Series) -> pd.Series:
    ok = s.dropna()
    return ok.groupby(ok.index.to_period("M")).sum()


def _k27_meses(m: pd.Series, n_holdout: int, fuente: str) -> dict:
    mu = float(m.mean())
    sd = float(m.std(ddof=1))
    sh = (mu / sd) * math.sqrt(12.0) if sd > 1e-12 else 0.0
    out = {"meses_dr": int(len(m)), "sharpe_dr": round(sh, 3), "media_m": round(mu, 5), "sd_m": round(sd, 5)}
    for mult, lab in ((1.0, "eff_100"), (0.7, "eff_070"), (0.5, "eff_050")):
        pl = HV.plan_potencia("fijo", max(mu * mult, 1e-9), sd, n=n_holdout, fuente_efecto=f"{fuente} ({mult}x)")
        out[lab] = {
            "potencia": pl.get("potencia", 0.0),
            "n_necesarias": pl.get("n_necesarias"),
            "habilitado": len(pl["problemas"]) == 0,
            "problemas": pl["problemas"],
        }
    return out


def main() -> int:
    t0 = time.time()

    # 1. Macro_MVC (2006-01..2026-09): verificar estrictamente 0 datos en HOLDOUT/TERMINAL
    df_mv = pd.read_csv(ROOT / "docs/research/macro_cta_vrp_20261127/SERIES_DESC_REP.csv.gz", index_col=0, parse_dates=True)
    blq_mv = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in df_mv.index], index=df_mv.index)
    assert int(df_mv.loc[blq_mv.isin(["HOLDOUT", "TERMINAL", "EMBARGO"]), "MVC_Canasta_InvVol"].notna().sum()) == 0, (
        "Violacion: Macro_MVC tiene filas no-NaN fuera de DESC/REP!"
    )
    df_mv_dr = df_mv.loc[blq_mv.isin(["DESC", "REP"])]
    fechas_mv_dr = df_mv_dr.index[df_mv_dr["MVC_Canasta_InvVol"].notna()].strftime("%Y%m%d").astype(int).tolist()
    exigir_sin_holdout_no_abierto(fechas_mv_dr, "TERCER_FRENTE_K27_MACRO_READONLY")

    n_ho_mv = int((pd.Series([a5_bloque(int(f"{p.year:04d}{p.month:02d}15")) for p in df_mv.index.to_period("M").unique()]) == "HOLDOUT").sum())
    k27_macro = {}
    for col in ("MVC_Canasta_InvVol", "MVC1_CTA_NonEq_MultiHorizon", "MVC4_MoreiraMuir_VolManaged"):
        m_col = _to_m(df_mv_dr[col])
        k27_macro[col] = _k27_meses(m_col, n_holdout=n_ho_mv, fuente="MACRO_CTA_VRP_20Y DESC+REP")

    # 2. Referencia MetaSimu ETFs V2/V3-T (de PLAN_POTENCIA.json existente)
    pp_ms = json.loads((ROOT / "docs/research/metasimu_v2_holdout_20261129/PLAN_POTENCIA.json").read_text(encoding="utf-8"))
    k27_etfs = {
        "meses_holdout": pp_ms.get("meses_holdout", 51),
        "potencia_100": pp_ms.get("planes", {}).get("1.0", {}).get("potencia"),
        "potencia_050": pp_ms.get("planes", {}).get("0.5", {}).get("potencia"),
        "n_necesarias_050": pp_ms.get("planes", {}).get("0.5", {}).get("n_necesarias"),
    }

    # 3. Cripto v3 vs Cripto v2 + Carril 2 + Macro_MVC en solape 2021-2026 (DESC+REP 51m; HOLDOUT NaN)
    df_c3 = pd.read_csv(ROOT / "docs/research/cripto_builder_v3_20261206/SERIES_DESC_REP.csv.gz", index_col=0, parse_dates=True)
    df_c2 = pd.read_csv(ROOT / "docs/research/canasta_amplia_20261127/SERIE_CANONICA_CARRIL2.csv.gz", index_col=0, parse_dates=True)
    df_c2 = df_c2.loc[df_c2.index < "2026-10-01"]

    r_v3_d = df_c3["V3_COMBO_1D_4H_taker"] / 10_000.0
    r_v2_d = df_c3["V2_COMBO_1D_4H_taker"] / 10_000.0
    r_c2_d = df_c2["Carril2_Sell16_Canonica"]
    r_mv_d = df_mv_dr["MVC_Canasta_InvVol"]

    m_v3 = _to_m(r_v3_d)
    m_v2 = _to_m(r_v2_d)
    m_c2 = _to_m(r_c2_d)
    m_mv = _to_m(r_mv_d)

    meses_51 = sorted(m_v3.index)
    blq_51 = pd.Series([a5_bloque(int(f"{p.year:04d}{p.month:02d}15")) for p in meses_51], index=meses_51)
    assert blq_51.isin(["DESC", "REP"]).all(), "Solo meses DESC+REP permitidos aqui!"
    desc_51 = blq_51 == "DESC"

    m_df = pd.DataFrame({
        "Cripto_v3": m_v3.reindex(meses_51),
        "Cripto_v2": m_v2.reindex(meses_51),
        "Carril2": m_c2.reindex(meses_51),
        "Macro_MVC": m_mv.reindex(meses_51),
    }, index=meses_51)

    target_m_vol = 0.10 / math.sqrt(12.0)
    scales = {
        c: target_m_vol / max(float(m_df.loc[desc_51, c].dropna().std(ddof=1)), 1e-6)
        for c in m_df.columns
    }
    m_sc = pd.DataFrame({c: m_df[c] * scales[c] for c in m_df.columns}, index=meses_51)
    m_sc["Cartera_2F_V2_C2"] = 0.5 * m_sc["Cripto_v2"] + 0.5 * m_sc["Carril2"]
    m_sc["Cartera_2F_V3_C2"] = 0.5 * m_sc["Cripto_v3"] + 0.5 * m_sc["Carril2"]
    m_sc["Cartera_3F_V2_C2_MVC"] = (m_sc["Cripto_v2"] + m_sc["Carril2"] + m_sc["Macro_MVC"]) / 3.0
    m_sc["Cartera_3F_V3_C2_MVC"] = (m_sc["Cripto_v3"] + m_sc["Carril2"] + m_sc["Macro_MVC"]) / 3.0
    m_sc["Cartera_3F_40_40_20_V3"] = 0.40 * m_sc["Cripto_v3"] + 0.40 * m_sc["Carril2"] + 0.20 * m_sc["Macro_MVC"]

    metricas_51m = {c: _metricas_pct(m_sc[c]) for c in m_sc.columns}
    k27_carteras_18m = {
        c: _k27_meses(m_sc[c], n_holdout=18, fuente="DESC+REP 51m")
        for c in ("Cartera_2F_V3_C2", "Cartera_3F_V3_C2_MVC", "Cripto_v3")
    }
    corr_51 = m_df.corr().round(3).to_dict()

    out_json = {
        "n_holdout_macro_mvc": n_ho_mv,
        "k27_macro_mvc_63m": k27_macro,
        "k27_metasimu_etfs_51m": k27_etfs,
        "carteras_51m_DR": metricas_51m,
        "k27_carteras_18m": k27_carteras_18m,
        "corr_mensual_51m": corr_51,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        "# TERCER_FRENTE_K27: Preparación K27 (`Macro_MVC` vs `MetaSimu`) y Síntesis Multi-Frente con `Cripto v3` (2026-12-06)",
        "",
        f"Estado: ANÁLISIS PREVIO K27 (`corrida {time.time() - t0:.2f}s`) — Lectura exclusiva en `DESC+REP` (`0` aperturas nuevas de `HOLDOUT A5`; `HOLDOUT A5` de `Macro_MVC` `63m` y `Cripto v3` `18m` permanecen **SELLADOS**).",
        "",
        "## 1. Compuerta de Potencia Previa K27 para el 3.º Frente (sin gastar aperturas inútiles)",
        "",
        "| Candidato 3.º Frente | `Sharpe DR` | Ventana HO (`N` m) | Potencia `1,0x` | Potencia `0,7x` | Potencia `0,5x` | Veredicto K27 (`>= 0,80` a `0,5x`) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for col in ("MVC_Canasta_InvVol", "MVC1_CTA_NonEq_MultiHorizon", "MVC4_MoreiraMuir_VolManaged"):
        d = k27_macro[col]
        md.append(
            f"| **`{col}`** | **`{d['sharpe_dr']}`** | `{n_ho_mv}m` (`2006–2026`) | `{d['eff_100']['potencia']}` | `{d['eff_070']['potencia']}` | **`{d['eff_050']['potencia']}`** (`n_req={d['eff_050']['n_necesarias']}`) | `{'HABILITADO' if d['eff_050']['habilitado'] else 'NO_ABRIR_E8 (ir directo a forward/e-proceso)'}` |"
        )
    md.append(
        f"| `MetaSimu ETFs V2/V3-T` | `~0,85` | `{k27_etfs['meses_holdout']}m` | `{k27_etfs['potencia_100']}` | `-` | **`{k27_etfs['potencia_050']}`** (`n_req={k27_etfs['n_necesarias_050']}`) | `NO_ABRIR_E8` |"
    )

    md.extend([
        "",
        "## 2. Salto Multi-Frente en `DESC+REP` (`51m`, `2021–2026`, `10%` Vol Objetivo Causal en `DESC`)",
        "",
        "| Cartera (`51m`) | `Sharpe` | `t` | `Ret anual` | `MDD` | `Calmar` | `% meses +` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for col in ("Cripto_v2", "Cripto_v3", "Carril2", "Macro_MVC", "Cartera_2F_V2_C2", "Cartera_2F_V3_C2", "Cartera_3F_V3_C2_MVC", "Cartera_3F_40_40_20_V3"):
        d = metricas_51m[col]
        md.append(
            f"| **`{col}`** | **`{d['sh']}`** | `{d['t']}` | `{d['ret_anual_pct']}%` | `{d['mdd_pct']}%` | `{d['calmar']}` | `{d['pct_pos']}%` |"
        )

    md.extend([
        "",
        f"- **Correlaciones mensuales `51m`:** `Cripto_v3` vs `Carril2` = **`{corr_51['Cripto_v3']['Carril2']}`** | `Cripto_v3` vs `Macro_MVC` = **`{corr_51['Cripto_v3']['Macro_MVC']}`** | `Carril2` vs `Macro_MVC` = `{corr_51['Carril2']['Macro_MVC']}`.",
        f"- **Potencia K27 `18m` (`Cripto_v3` y carteras):** `Cripto_v3` `1,0x={k27_carteras_18m['Cripto_v3']['eff_100']['potencia']}` / `0,5x={k27_carteras_18m['Cripto_v3']['eff_050']['potencia']}`; `Cartera_3F_V3_C2_MVC` `1,0x={k27_carteras_18m['Cartera_3F_V3_C2_MVC']['eff_100']['potencia']}` / `0,5x={k27_carteras_18m['Cartera_3F_V3_C2_MVC']['eff_050']['potencia']}`.",
        "",
        "**Aporte al referente:** cuantifica bajo la compuerta K27 si `Macro_MVC` (`63m` sellados) tiene potencia para una lectura única de holdout o debe pasar directo a forward secuencial (`e-proceso`), y compara el aporte conjunto de `Cripto v3` en la cartera multi-frente.",
    ])
    (OUT / "ANALISIS_K27_TERCER_FRENTE.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Listo TERCER_FRENTE_K27 en {time.time() - t0:.1f}s")
    print("  Macro_MVC 63m K27:", k27_macro["MVC_Canasta_InvVol"])
    print("  3F V3+C2+MVC 51m:", metricas_51m["Cartera_3F_V3_C2_MVC"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
