#!/usr/bin/env python3
"""Runner del Simulador Unificado de EdgeLab en el Pasado + Prop Firms (HOLDOUT A5 sellado).

Diagnostico/calibracion sobre series y familias reales ya validadas/congeladas (sin pruebas BH nuevas,
sin lecturas de HOLDOUT A5 ni >= 2026-10-01). Responde:
  1. Que retencion empirica OOS (`Pasado <-> Presente`) tuvieron las bandas C1..C4 (2015..2026).
  2. Como rindieron las carteras anidadas (`Solo_C1`, `Escalonada_C1_C2`, `Completa_C1_C2_C3`, `Control_C4`).
  3. Cual es la politica optima de riesgo diario (`B*` FTMO 100K y Lucid 50K/150K) segun el grado
     de incertidumbre bayesiana actual (`25% Nulo + 45% Pesimista 0.5x + 30% Base`) y el simulado.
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
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import cartera_lucid as CL  # noqa: E402
import cartera_operativa_20261127 as CO  # noqa: E402
import censo_prop_swing_intradia as CENSO  # noqa: E402
import run_fabrica_primas_prop as V1_RUN  # noqa: E402
from edgelab.fabrica_frecuente_prop_v4 import (  # noqa: E402
    _cargar_yahoo_v4,
    generar_bonos_metales_mom_activo,
    generar_fx_g10_trend_activo,
)
from edgelab.fabrica_primas_prop import FX_PARES, _sellar_a5, generar_todas_familias_dr  # noqa: E402
from edgelab.fabrica_primas_prop_v2 import generar_familias_v2_dr  # noqa: E402
from edgelab.fabrica_primas_prop_v3 import generar_familias_v3_dr  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from edgelab.simulador_unificado_prop import (  # noqa: E402
    correr_maquina_unificada,
    recomendar_politica_riesgo_prop,
)

OUT = ROOT / "docs/research/simulador_unificado_prop_20261207"


def _evaluar_props_completo(y_norm: np.ndarray, low_norm: np.ndarray) -> dict:
    ftmo = {}
    for sd_usd in (500.0, 750.0, 1000.0, 1250.0):
        yu = np.ascontiguousarray(y_norm * sd_usd, dtype=np.float64)
        lwu = np.ascontiguousarray(low_norm * sd_usd, dtype=np.float64)
        p1, p2, pc, ev, ev_m, pw, qd, qm, dias = CO._mc_ftmo_100k(yu, lwu, 10000, 7)
        ftmo[f"sd_{int(sd_usd)}"] = {
            "p_cobro": round(float(pc), 3),
            "ev": round(float(ev), 0),
            "ev_mes": round(float(ev_m), 1),
            "p_ganar": round(float(pw), 3),
            "q_dll": round(float(qd), 3),
            "q_ml": round(float(qm), 3),
            "dias": round(float(dias), 0),
        }

    lucid = {}
    for cta, b_list in (("50K", (200.0, 300.0, 400.0)), ("150K", (400.0, 600.0))):
        lucid[cta] = {}
        for sd_usd in b_list:
            yu = np.ascontiguousarray(y_norm * sd_usd, dtype=np.float64)
            lwu = np.ascontiguousarray(low_norm * sd_usd, dtype=np.float64)
            res = CL._sim_cuenta(yu, float(yu.mean()), 5000, 7, cta, xmin=lwu)
            lucid[cta][f"sd_{int(sd_usd)}"] = {k: round(float(v), 3) for k, v in res.items()}
    return {"ftmo_100k": ftmo, "lucid": lucid}


def _low_intradia_norm(s_norm: pd.Series, c2_low_exc: pd.Series, c2_ser: pd.Series, w_c2: float = 0.25) -> np.ndarray:
    idx = s_norm.index
    yn = s_norm.to_numpy(dtype=np.float64)
    c2_sd = max(float(c2_ser.reindex(idx).dropna().std(ddof=1)), 1e-12)
    c2_lex = c2_low_exc.reindex(idx).fillna(0.0).to_numpy(dtype=np.float64) / c2_sd
    lex_tot = w_c2 * c2_lex + (1.0 - w_c2) * (0.35 * np.minimum(yn, 0.0))
    return np.minimum(yn + lex_tot, np.minimum(yn, 0.0))


def main() -> int:
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. Unificar todas las series reales (Base + V1 + V2 + V3 + V4 activas), HOLDOUT A5 sellado
    panel_base, c2_low_exc = CENSO._cargar_series_congeladas()
    cols_base = ["Carril2_Sell16", "Global_VolComp_M1DK", "RP_Canasta_InvVol", "CME_Div10"]
    df_base_1x = panel_base[cols_base].copy()
    # Conservador: friccion extra 2x equivalente a 0.12 unidades de Sharpe anual en dias activos
    sd_roll = df_base_1x.rolling(63, min_periods=20).std().shift(1).fillna(0.0)
    act_base = (df_base_1x.abs() > 1e-12).astype(float)
    df_base_2x = df_base_1x - (0.12 / math.sqrt(252.0)) * sd_roll * act_base

    gen_v1 = generar_todas_familias_dr(fecha_ini="2011-01-01", fecha_fin="2026-09-30")
    gen_v2 = generar_familias_v2_dr(fecha_ini="2011-01-01", fecha_fin="2026-09-30")
    gen_v3 = generar_familias_v3_dr(fecha_ini="2011-01-01", fecha_fin="2026-09-30")

    yah_v4 = _cargar_yahoo_v4(fecha_fin=20260930)
    cboe_p = ROOT / "data/m1nt8/cboe_volatility_daily.parquet"
    cboe_df = pd.read_parquet(cboe_p) if cboe_p.exists() else None
    fx_bars = {k: yah_v4[k] for k in FX_PARES if k in yah_v4}
    v4_bm = generar_bonos_metales_mom_activo(yah_v4, cboe_df)
    v4_fx = generar_fx_g10_trend_activo(fx_bars)

    df_1x = pd.concat([
        df_base_1x,
        gen_v1["df_1x"],
        gen_v2["df_1x"],
        gen_v3["df_1x"],
        pd.DataFrame({
            "FAM_BONOS_METALES_MOM_ACTIVO": _sellar_a5(v4_bm["net_1x"], "2011-01-01", "2026-09-30"),
            "FAM_FX_G10_TREND_ACTIVO": _sellar_a5(v4_fx["net_1x"], "2011-01-01", "2026-09-30"),
        }),
    ], axis=1).sort_index()

    df_2x = pd.concat([
        df_base_2x,
        gen_v1["df_2x"],
        gen_v2["df_2x"],
        gen_v3["df_2x"],
        pd.DataFrame({
            "FAM_BONOS_METALES_MOM_ACTIVO": _sellar_a5(v4_bm["net_2x"], "2011-01-01", "2026-09-30"),
            "FAM_FX_G10_TREND_ACTIVO": _sellar_a5(v4_fx["net_2x"], "2011-01-01", "2026-09-30"),
        }),
    ], axis=1).sort_index()

    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in df_1x.index], index=df_1x.index)
    mask_dr = blq.isin(["DESC", "REP"])
    df_1x = df_1x.where(mask_dr, np.nan)
    df_2x = df_2x.where(mask_dr, np.nan)
    exigir_sin_holdout_no_abierto(df_1x.index[mask_dr].strftime("%Y%m%d").astype(int).tolist(), "SIMULADOR_UNIFICADO_PROP")

    # 2. Correr simulador unificado en el pasado (2015..2026 OOS)
    sim = correr_maquina_unificada(df_1x, df_2x, blq, anchor_col="Carril2_Sell16")

    resumen_esquemas: dict[str, dict] = {}
    for esq, s1 in sim["series_1x"].items():
        s2 = sim["series_2x"][esq]
        st1 = V1_RUN._stats_serie(s1.dropna(), n_placebos=50, seed=20261207)
        st2 = V1_RUN._stats_serie(s2.dropna(), n_placebos=20, seed=20261207)
        resumen_esquemas[esq] = {
            "n_eff_medio": sim["neff_medio"][esq],
            "1x": st1,
            "2x": st2,
        }

    # 3. Simulacion de Prop Firms sobre series OOS reales y mezcla bayesiana de incertidumbre
    c2_ser = df_1x["Carril2_Sell16"].dropna()
    props_esquemas: dict[str, dict] = {}
    politicas_riesgo: dict[str, dict] = {}

    for esq in ("UNIF_ESCALONADA_C1_C2", "UNIF_COMPLETA_C1_C2_C3"):
        s_oos = sim["series_1x"][esq].dropna()
        s_oos = s_oos.loc[s_oos.index >= "2019-01-01"]
        sd_oos = max(float(s_oos.std(ddof=1)), 1e-12)
        yn_real = s_oos / sd_oos
        lwn_real = _low_intradia_norm(yn_real, c2_low_exc, c2_ser, w_c2=0.25)

        st_rec = V1_RUN._stats_serie(yn_real)
        sh_base = round(min(0.85, max(0.45, float(st_rec["sharpe"]))), 3)

        esc_dict: dict[str, dict] = {
            "OOS_Real_10x": _evaluar_props_completo(yn_real.to_numpy(dtype=np.float64), lwn_real),
        }
        for nom, sh_tgt in (("Base_10x", sh_base), ("Pesimista_05x", 0.5 * sh_base), ("Nulo_00x", 0.0)):
            y_cal, lw_cal = CO.recentrar_serie(yn_real.to_numpy(dtype=np.float64), sh_tgt=sh_tgt, ann=252.0, r_low=lwn_real)
            esc_dict[nom] = _evaluar_props_completo(y_cal, lw_cal)

        props_esquemas[esq] = {"sh_base_calibrado": sh_base, "sh_oos_real_19_26": st_rec["sharpe"], "escenarios": esc_dict}
        politicas_riesgo[esq] = recomendar_politica_riesgo_prop(esc_dict, pesos_bayes=(0.25, 0.45, 0.30), max_q_dll_ftmo=0.35)

    # 4. Guardar salidas
    pd.DataFrame({k: v for k, v in sim["series_1x"].items()}, index=df_1x.index).to_csv(OUT / "SERIES_UNIF_OOS.csv.gz")

    out_json = {
        "n_fuentes_unificadas": int(df_1x.shape[1]),
        "origenes_oos": "2015-01-01 -> 2026-09-30 (DESC+REP)",
        "retencion_por_banda": sim["retencion_por_banda"],
        "esquemas_oos_2015_2026": resumen_esquemas,
        "eval_presente": sim["eval_presente"],
        "pesos_presente_c1_c2": {k: round(v, 4) for k, v in sim["pesos_presente_c1_c2"].items()},
        "pesos_presente_c1_c2_c3": {k: round(v, 4) for k, v in sim["pesos_presente_c1_c2_c3"].items()},
        "props_esquemas": props_esquemas,
        "politicas_riesgo_bayes": politicas_riesgo,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    # 5. Redactar reporte claro RESULTADO.md
    md = [
        "# SIMULADOR_UNIFICADO_EDGELAB_PROP: Pasado + Prop Firms + Gestion de Riesgo (2026-12-07)",
        "",
        f"Estado: DIAGNOSTICO — Simulador unificado causal (`{df_1x.shape[1]}` fuentes reales de EdgeLab: Base + `V1–V4` activas; corrido en `{time.time() - t0:.1f}s`). CERO pruebas estadisticas nuevas en `TRIAL_REGISTRY_GLOBAL.jsonl`. **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**",
        "",
        "## 1. Matriz Pasado <-> Presente: Retencion OOS Empirica por Banda (`2015–2026-09`)",
        "",
        "| Banda causal IS | Casos (`yr x est`) | `Sh IS` mediano | `Sh OOS` mediano | Retencion media | `% OOS > 0` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for b in ("C1", "C2", "C3", "C4"):
        r = sim["retencion_por_banda"][b]
        md.append(f"| **`{b}`** | `{r['n']}` | `{r['sh_is_med']}` | **`{r['sh_oos_med']}`** | `{r['retencion_med']}` | `{r['pct_oos_pos']}%` |")

    md.extend([
        "",
        "## 2. Simulacion Walk-Forward en el Pasado (`2015–2026-09 DESC+REP`, sin reoptimizar)",
        "",
        "| Cartera Unificada OOS | `N_eff` medio | `Sh 1x` (`t`) | `Sh 2x` | `% meses +` | Peor racha | `MDD@10%` | `p_placebo` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for esq in ("UNIF_SOLO_C1", "UNIF_ESCALONADA_C1_C2", "UNIF_COMPLETA_C1_C2_C3", "UNIF_CONTROL_C4"):
        d = resumen_esquemas[esq]
        s1, s2 = d["1x"], d["2x"]
        md.append(
            f"| **`{esq}`** | `{d['n_eff_medio']}` | **`{s1['sharpe']}`** (`{s1['t']}`) | `{s2['sharpe']}` | "
            f"`{s1['pct_meses_pos']}%` | `{s1['racha']}m` | `{s1['mdd_10vol_pct']}%` | `{s1['p_placebo']}` |"
        )

    md.extend([
        "",
        "## 3. Politica Optima de Riesgo Diario `B*` (`25% Nulo + 45% Pesimista 0.5x + 30% Base`)",
        "",
    ])
    for esq in ("UNIF_ESCALONADA_C1_C2", "UNIF_COMPLETA_C1_C2_C3"):
        pe = props_esquemas[esq]
        pol = politicas_riesgo[esq]
        rf = pol["ftmo_100k"]["recomendado"]
        rl50 = pol["lucid"]["recomendado"]["50K"]
        rl150 = pol["lucid"]["recomendado"]["150K"]
        md.append(f"### `{esq}` (`Sh_oos 19–26 = {pe['sh_oos_real_19_26']}`, `Sh_base calibrado = {pe['sh_base_calibrado']}`)")
        md.append(f"- **Recomendado Bayesiano (con `EV_pes05 > 0` y `Q_DLL <= 0.35`):** FTMO 100K = **`{rf}`** | Lucid 50K = **`{rl50}`** | Lucid 150K = **`{rl150}`**.")
        md.append("")
        md.append("| Cuenta / Riesgo diario `B` | `EV Bayes/m` | `EV Base/m` | `EV Pes 0.5x/m` | `EV Nulo/m` | `Q_DLL` (`FTMO`) / `P(gan)` | Guardas |")
        md.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: |")
        for k, row in pol["ftmo_100k"]["tabla"].items():
            ok = "SI" if row["pasa_guardas"] else "NO"
            md.append(f"| FTMO 100K `{k}` | **`${row['ev_bayes_mes']:.0f}/m`** | `${row['ev_base_mes']:.0f}/m` | `${row['ev_pes05_mes']:.0f}/m` | `${row['ev_nulo_mes']:.0f}/m` | `Q={row['q_dll_base']:.3f}` / `P={row['p_cobro_base']:.3f}` | {ok} |")
        for cta in ("50K", "150K"):
            for k, row in pol["lucid"]["tabla"][cta].items():
                ok = "SI" if row["pasa_guardas"] else "NO"
                md.append(f"| Lucid {cta} `{k}` | **`${row['ev_bayes_mes']:.0f}/m`** | `${row['ev_base_mes']:.0f}/m` | `${row['ev_pes05_mes']:.0f}/m` | `${row['ev_nulo_mes']:.0f}/m` | `P={row['p_ganar_base']:.3f}` | {ok} |")
        md.append("")

    md.append("## 4. Mapa Vigente de Bandas al Presente (`2026-09-30 DESC+REP`)")
    md.append("")
    md.append("| Fuente | Banda | `% dias+` | `Sh 1x` (`t`) | `Sh 2x` | `corr` / `cola 5%` | Peso `C1+C2` | Peso `C1+C2+C3` |")
    md.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    w12 = sim["pesos_presente_c1_c2"]
    w123 = sim["pesos_presente_c1_c2_c3"]
    for col, ev in sim["eval_presente"].items():
        md.append(
            f"| `{col}` | **`{ev['banda']}`** | `{ev['pct_dias_activos']}%` | `{ev['sh_is']}` (`{ev['t_is']}`) | `{ev['sh_2x_is']}` | "
            f"`{ev['corr_norm']}` / `{ev['corr_cola']}` | `{w12.get(col, 0.0)*100:.1f}%` | `{w123.get(col, 0.0)*100:.1f}%` |"
        )

    md.extend([
        "",
        "**Aporte al referente:** unifica las `21` fuentes de EdgeLab bajo `confianza_v3` + evaluador prop FTMO/Lucid y calibra de forma causal tanto la retención OOS esperada por banda como el riesgo diario `B*` óptimo bajo mezcla bayesiana de incertidumbre.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Listo SIMULADOR_UNIFICADO_PROP en {time.time() - t0:.1f}s ({df_1x.shape[1]} fuentes)")
    for esq in ("UNIF_SOLO_C1", "UNIF_ESCALONADA_C1_C2", "UNIF_COMPLETA_C1_C2_C3", "UNIF_CONTROL_C4"):
        s1 = resumen_esquemas[esq]["1x"]
        print(f"  {esq:24s}: Sh_1x={s1['sharpe']} (t={s1['t']}), Sh_2x={resumen_esquemas[esq]['2x']['sharpe']}, %m+={s1['pct_meses_pos']}%, racha={s1['racha']}m, N_eff={resumen_esquemas[esq]['n_eff_medio']}")
    for esq, pol in politicas_riesgo.items():
        print(f"  Politica {esq}: FTMO={pol['ftmo_100k']['recomendado']} | Lucid={pol['lucid']['recomendado']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
