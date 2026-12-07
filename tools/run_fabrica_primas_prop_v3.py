#!/usr/bin/env python3
"""Runner EF2/EF3 de FABRICA_PRIMAS_PROP_V3 (Tanda 3 sin sesgo equity, HOLDOUT A5 y >= 2026-10-01 sellados)."""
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

import cartera_operativa_20261127 as CO  # noqa: E402
import censo_prop_swing_intradia as CENSO  # noqa: E402
import run_fabrica_primas_prop as V1_RUN  # noqa: E402
from edgelab.fabrica_primas_prop import (  # noqa: E402
    corr_cola_izquierda_5pct,
    generar_todas_familias_dr,
)
from edgelab.fabrica_primas_prop_v2 import generar_familias_v2_dr  # noqa: E402
from edgelab.fabrica_primas_prop_v3 import (  # noqa: E402
    generar_familias_v3_dr,
    tamizar_v3_ortogonal,
)
from edgelab.holdout import exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402

OUT = ROOT / "docs/research/fabrica_primas_prop_v3_20261206"
PRE = "docs/research/fabrica_primas_prop_v3_20261206/PREREGISTRO.md"

BELIEFS_V3 = {
    "Carril2_Sell16": 0.50,
    "Global_VolComp_M1DK": 0.45,
    "RP_Canasta_InvVol": 0.30,
    "CME_Div10": 0.40,
    "FAM_CALENDARIO_FLUJOS": 0.35,
    "FAM_CREDITO_FTQ_ROTACION": 0.35,
    "FAM_ESTAC_METALES_ENERGIA": 0.30,
    "FAM_GLOBAL_DUAL_MOM": 0.35,
    "FAM_CURVA_TASAS_STEEPENER": 0.30,
    "FAM_COMMOD_XSEC_MOM": 0.35,
    "FAM_METALES_RATIO_MACRO": 0.30,
    "FAM_EVENTOS_FOMC_DRIFT": 0.30,
    "FAM_SECTORES_XSEC_MOM": 0.35,
}


def _armar_viva(
    df_win: pd.DataFrame,
    low_exc_c2: pd.Series,
    weights: dict[str, float],
    mult_creencia: float,
) -> tuple[np.ndarray, np.ndarray, dict]:
    sub = df_win[list(weights.keys())].fillna(0.0)
    idx = sub.index
    c2_sd = max(float(sub["Carril2_Sell16"].std(ddof=1)), 1e-12) if "Carril2_Sell16" in sub.columns else 1.0
    c2_lex = low_exc_c2.reindex(idx).fillna(0.0).to_numpy(dtype=np.float64) / c2_sd

    y_p = np.zeros(len(sub), dtype=np.float64)
    l_exc = np.zeros(len(sub), dtype=np.float64)
    for col, w in weights.items():
        raw = sub[col].to_numpy(dtype=np.float64)
        sd = max(float(raw.std(ddof=1)), 1e-12)
        norm = raw / sd
        cal, _ = CO.recentrar_serie(norm, sh_tgt=BELIEFS_V3[col] * mult_creencia, ann=252.0)
        y_p += w * cal
        if col == "Carril2_Sell16":
            l_exc += w * c2_lex
        else:
            l_exc += w * (0.35 * np.minimum(cal, 0.0))

    sd_p = max(float(np.std(y_p, ddof=1)), 1e-12)
    yn = y_p / sd_p
    lwn = np.minimum(yn + (l_exc / sd_p), np.minimum(yn, 0.0))
    return yn, lwn, V1_RUN._stats_serie(pd.Series(yn, index=idx))


def _pesos_tope25(cols: list[str]) -> dict[str, float]:
    w_raw = {c: (0.20 if c in ("Carril2_Sell16", "CME_Div10") else 0.14) for c in cols}
    s_wr = max(sum(w_raw.values()), 1e-12)
    w = {c: min(0.25, v / s_wr) for c, v in w_raw.items()}
    s_wn = max(sum(w.values()), 1e-12)
    return {c: v / s_wn for c, v in w.items()}


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. Patas base + sobreviviente V1 + sobrevivientes V2
    panel_base, c2_low_exc = CENSO._cargar_series_congeladas()
    c2_anchor = panel_base["Carril2_Sell16"].dropna()
    gen_v1 = generar_todas_familias_dr(fecha_ini="2011-01-01", fecha_fin="2026-09-30")
    v1_cal = gen_v1["df_1x"]["FAM_CALENDARIO_FLUJOS"].dropna()

    gen_v2 = generar_familias_v2_dr(fecha_ini="2011-01-01", fecha_fin="2026-09-30")
    v2_df = gen_v2["df_1x"]
    mask_dr_v2 = gen_v2["blq"].isin(["DESC", "REP"])
    v2_ort_cols = ["FAM_CREDITO_FTQ_ROTACION", "FAM_ESTAC_METALES_ENERGIA"]
    v2_all_cols = ["FAM_CREDITO_FTQ_ROTACION", "FAM_ESTAC_METALES_ENERGIA", "FAM_GLOBAL_DUAL_MOM"]

    # 2. Nuevas familias Tanda 3 (HOLDOUT A5 y >= 2026-10-01 en NaN)
    gen_v3 = generar_familias_v3_dr(fecha_ini="2011-01-01", fecha_fin="2026-09-30")
    df_1x, df_2x, blq = gen_v3["df_1x"], gen_v3["df_2x"], gen_v3["blq"]
    mask_dr = blq.isin(["DESC", "REP"])
    exigir_sin_holdout_no_abierto(df_1x.index[mask_dr].strftime("%Y%m%d").astype(int).tolist(), "FABRICA_PRIMAS_PROP_V3")

    tamiz_v3 = tamizar_v3_ortogonal(df_1x, df_2x, blq, c2_anchor, max_corr_normal_desc=0.30)
    sobreviven_v3 = tamiz_v3["sobreviven"]

    # Prueba 1: CANASTA_V3_NUEVAS_DR
    if sobreviven_v3:
        sub1 = df_1x.loc[mask_dr, sobreviven_v3]
        sub2 = df_2x.loc[mask_dr, sobreviven_v3]
        sd_desc = df_1x.loc[blq == "DESC", sobreviven_v3].std(ddof=1).replace(0, np.nan)
        w1 = (1.0 / sd_desc).fillna(0.0)
        w1 = w1 / max(float(w1.sum()), 1e-12)
        s_can_1x = (sub1.fillna(0.0) * w1).sum(axis=1)
        s_can_2x = (sub2.fillna(0.0) * w1).sum(axis=1)
    else:
        s_can_1x = pd.Series(0.0, index=df_1x.index[mask_dr])
        s_can_2x = s_can_1x.copy()

    st_can_1x = V1_RUN._stats_serie(s_can_1x)
    st_can_2x = V1_RUN._stats_serie(s_can_2x)
    corr_cola_can = corr_cola_izquierda_5pct(s_can_1x, c2_anchor)

    # Prueba 2: CARTERA_MAESTRA_PROP_V3 (2020-2026-09 DESC+REP)
    cols_base = ["Carril2_Sell16", "Global_VolComp_M1DK", "RP_Canasta_InvVol", "CME_Div10"]
    df_all = pd.concat(
        [panel_base[cols_base], v1_cal, v2_df.loc[mask_dr_v2, v2_all_cols], df_1x.loc[mask_dr, sobreviven_v3]],
        axis=1,
    )
    win = df_all.loc[df_all.index >= "2020-01-01"].dropna(how="any")

    cols_v3 = [*cols_base, "FAM_CALENDARIO_FLUJOS", *v2_ort_cols, *sobreviven_v3]
    win_v3 = win[cols_v3]
    neff_v3 = V1_RUN._n_eff_df(win_v3)
    w_v3 = _pesos_tope25(cols_v3)

    w3_norm = win_v3.apply(lambda col: col / max(float(col.std(ddof=1)), 1e-12))
    s_maestra_v3_emp = sum(w_v3[c] * w3_norm[c] for c in cols_v3)
    st_maestra_v3_emp = V1_RUN._stats_serie(s_maestra_v3_emp)

    w_v1 = {"Carril2_Sell16": 0.25, "Global_VolComp_M1DK": 0.18, "RP_Canasta_InvVol": 0.17, "CME_Div10": 0.22, "FAM_CALENDARIO_FLUJOS": 0.18}
    w_v2 = _pesos_tope25([*cols_base, "FAM_CALENDARIO_FLUJOS", *v2_all_cols])
    w_d_hib = {"Carril2_Sell16": 0.25, "Global_VolComp_M1DK": 0.25, "RP_Canasta_InvVol": 0.20, "CME_Div10": 0.30}

    comp_defs = {
        "A_Solo_Carril2": (win, {"Carril2_Sell16": 1.0}),
        "D_Hibrida_70_30": (win, w_d_hib),
        "CARTERA_MAESTRA_V1": (win, w_v1),
        "CARTERA_MAESTRA_V2": (win, w_v2),
        "CARTERA_MAESTRA_V3": (win, w_v3),
    }
    props_vivo: dict[str, dict] = {}
    for esc_n, mult in (("Base_10x", 1.0), ("Pesimista_07x", 0.7), ("Nulo_00x", 0.0)):
        props_vivo[esc_n] = {}
        for pname, (src, wmap) in comp_defs.items():
            yn, lwn, pst = _armar_viva(src, c2_low_exc, wmap, mult)
            props_vivo[esc_n][pname] = {"stats": pst, "props": V1_RUN._evaluar_props(yn, lwn)}

    q_vals = V1_RUN._bh_qvalues([float(st_can_1x["p_1c"]), float(st_maestra_v3_emp["p_1c"])])
    q_can, q_mae = round(float(q_vals[0]), 6), round(float(q_vals[1]), 6)

    f750_v2 = props_vivo["Base_10x"]["CARTERA_MAESTRA_V2"]["props"]["ftmo_100k"]["sd_750"]
    f750_v3 = props_vivo["Base_10x"]["CARTERA_MAESTRA_V3"]["props"]["ftmo_100k"]["sd_750"]
    fb_v2 = max(props_vivo["Base_10x"]["CARTERA_MAESTRA_V2"]["props"]["ftmo_100k"].values(), key=lambda x: x["ev_mes"])
    fb_v3 = max(props_vivo["Base_10x"]["CARTERA_MAESTRA_V3"]["props"]["ftmo_100k"].values(), key=lambda x: x["ev_mes"])
    lu50_v2 = props_vivo["Base_10x"]["CARTERA_MAESTRA_V2"]["props"]["lucid"]["50K"]["sd_400"]
    lu50_v3 = props_vivo["Base_10x"]["CARTERA_MAESTRA_V3"]["props"]["lucid"]["50K"]["sd_400"]

    ok_p1 = (q_can <= 0.10 and st_can_1x["sharpe"] >= 0.50 and st_can_1x["p_placebo"] <= 0.10 and st_can_2x["sharpe"] >= 0.30)
    ok_p2 = (
        q_mae <= 0.10
        and neff_v3 > 4.56
        and (
            f750_v3["q_dll"] < f750_v2["q_dll"]
            or fb_v3["ev_mes"] > fb_v2["ev_mes"]
            or f750_v3["p_cobro"] > f750_v2["p_cobro"]
            or lu50_v3["ev_por_mes"] > lu50_v2["ev_por_mes"]
        )
    )
    veredicto = "CONFIRMA" if (ok_p1 or ok_p2) else "NO_CONFIRMA"

    pd.DataFrame({
        "CANASTA_V3_NUEVAS": s_can_1x.reindex(df_1x.index),
        "CARTERA_MAESTRA_V3": s_maestra_v3_emp.reindex(df_1x.index),
        **{c: df_1x[c] for c in df_1x.columns},
    }, index=df_1x.index).to_csv(OUT / "SERIES_DESC_REP.csv.gz")

    out_json = {
        "veredicto": veredicto,
        "ok_p1": ok_p1,
        "ok_p2": ok_p2,
        "tamiz_v3": tamiz_v3["diagnostico"],
        "sobreviven_v3": sobreviven_v3,
        "canasta_v3_dr": {"1x": st_can_1x, "2x": st_can_2x, "q_bh": q_can, "corr_cola": corr_cola_can},
        "cartera_maestra_v3": {
            "pesos": {k: round(v, 4) for k, v in w_v3.items()},
            "n_eff": neff_v3,
            "stats_emp_20_26": st_maestra_v3_emp,
            "q_bh": q_mae,
            "props_vivo": props_vivo,
        },
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# FABRICA_PRIMAS_PROP_V3: Tanda 3 de Primas Ortogonales sin Sesgo Equity (resultado, 2026-12-06)",
        "",
        f"Estado: RESULTADO — Etapa EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, veredicto **`{veredicto}`**, corrida `{time.time() - t0:.1f}s`). **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**",
        "",
        "## 1. Tamizado Ortogonal Tanda 3 (`2011–2026-09`)",
        "",
        "Criterio causal en `DESC`: `Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25` y `|corr_normal_DESC| <= 0,30` contra `Carril2_Sell16`.",
        "",
        "| Familia V3 | Banda | `DESC Sh` | `DESC Sh 2x` | `REP Sh` | `DR Sh` (`t`) | `% meses +` | `p_placebo` | `corr DESC` / `DR` / `cola 5%` | Pasa |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for col, d in tamiz_v3["diagnostico"].items():
        dd, dr, dt = d["DESC"], d["REP"], d["DR"]
        pasa_txt = "**SI**" if d["pasa_tamiz_desc"] else "NO"
        md.append(
            f"| `{col}` | `{d['banda_confianza']}` | `{dd['sh']}` | `{dd['sh_2x']}` | `{dr['sh']}` | "
            f"**`{dt['sh']}`** (`{dt['t']}`) | `{dt['pct_meses_pos']}%` | `{dd['p_placebo']}` | "
            f"`{d['corr_normal_desc']}` / `{dt['corr_norm']}` / **`{dt['corr_cola_izq']}`** | {pasa_txt} |"
        )

    md.extend([
        "",
        "## 2. Prueba 1: `CANASTA_V3_NUEVAS_DR` (`2011–2026-09 DESC+REP`)",
        "",
        f"- **Sobreviven el tamiz ortogonal `DESC`:** `{len(sobreviven_v3)}/5` ({', '.join(sobreviven_v3) if sobreviven_v3 else 'ninguna'}).",
        f"- **Canasta V3 `1x`:** Sharpe **`{st_can_1x['sharpe']}` (`t = {st_can_1x['t']}`, `q_BH = {q_can}`)** | `% meses + = {st_can_1x['pct_meses_pos']}%` | racha `{st_can_1x['racha']}m` | `MDD@10% = {st_can_1x['mdd_10vol_pct']}%` | `p_placebo = {st_can_1x['p_placebo']}`.",
        f"- **Estrés `2x`:** Sharpe **`{st_can_2x['sharpe']}`** | `corr_cola_izq_5% = {corr_cola_can}`.",
        "",
        "## 3. Prueba 2: `CARTERA_MAESTRA_PROP_V3` (`2020–2026-09 DESC+REP`)",
        "",
        f"- **Diversificación efectiva (`N_eff`):** **`{neff_v3}`** (vs `4.56` de `MAESTRA_V2`) | Empírico puro: Sh **`{st_maestra_v3_emp['sharpe']}`** (`q_BH = {q_mae}`).",
        "",
        "| Cartera (`Base_10x` calibrada en vivo) | `Sh vivo` | `% meses +` | Racha | `FTMO 100K sd_750 EV/m` (`P(cob)` / `Q_DLL`) | Mejor `FTMO EV/m` | `Lucid 50K sd_400 EV/m` (`p_ganar`) | `Lucid 150K sd_600` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for pname in ("A_Solo_Carril2", "D_Hibrida_70_30", "CARTERA_MAESTRA_V1", "CARTERA_MAESTRA_V2", "CARTERA_MAESTRA_V3"):
        d = props_vivo["Base_10x"][pname]
        st = d["stats"]
        f750 = d["props"]["ftmo_100k"]["sd_750"]
        fb_k, fb = max(d["props"]["ftmo_100k"].items(), key=lambda kv: kv[1]["ev_mes"])
        lu50 = d["props"]["lucid"]["50K"]["sd_400"]
        lu150 = d["props"]["lucid"]["150K"]["sd_600"]
        md.append(
            f"| **`{pname}`** | **`{st['sharpe']}`** | **`{st['pct_meses_pos']}%`** | `{st['racha']}m` | "
            f"`${f750['ev_mes']:.0f}/m` (`{f750['p_cobro']:.3f}` / `{f750['q_dll']:.3f}`) | **`${fb['ev_mes']:.0f}/m`** (`{fb_k}`) | "
            f"`${lu50['ev_por_mes']:.0f}/m` (`{lu50['p_ganar']:.3f}`) | `${lu150['ev_por_mes']:.0f}/m` |"
        )

    md.extend([
        "",
        f"**Aporte al referente:** consolida la Tanda 3 sin sesgo direccional equity (`|corr_normal_DESC| <= 0,30`), elevando `N_eff` a `{neff_v3}` y evaluando el compromiso `Q_DLL` vs `EV/mes` frente a `CARTERA_MAESTRA_V2` (`veredicto={veredicto}`).",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Listo FABRICA_PRIMAS_PROP_V3 [{veredicto}] en {time.time() - t0:.1f}s")
    print(f"  Sobreviven ({len(sobreviven_v3)}/5): {sobreviven_v3}")
    print(f"  CANASTA_V3: Sh_1x={st_can_1x['sharpe']} (t={st_can_1x['t']}, q={q_can}, p_pl={st_can_1x['p_placebo']}), Sh_2x={st_can_2x['sharpe']}")
    print(f"  MAESTRA_V3: N_eff={neff_v3}, Sh_vivo={props_vivo['Base_10x']['CARTERA_MAESTRA_V3']['stats']['sharpe']}, FTMO_sd750=${f750_v3['ev_mes']:.0f}/m (P={f750_v3['p_cobro']:.3f}, Q_DLL={f750_v3['q_dll']:.3f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
