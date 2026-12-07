#!/usr/bin/env python3
"""Runner EF2/EF3 de FABRICA_PRIMAS_PROP_V2 (Tanda 2, HOLDOUT A5 y >= 2026-10-01 sellados)."""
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
    tamizar_y_empaquetar_prop,
)
from edgelab.fabrica_primas_prop_v2 import generar_familias_v2_dr  # noqa: E402
from edgelab.holdout import exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402

OUT = ROOT / "docs/research/fabrica_primas_prop_v2_20261206"
PRE = "docs/research/fabrica_primas_prop_v2_20261206/PREREGISTRO.md"

BELIEFS_V2 = {
    "Carril2_Sell16": 0.50,
    "Global_VolComp_M1DK": 0.45,
    "RP_Canasta_InvVol": 0.30,
    "CME_Div10": 0.40,
    "FAM_CALENDARIO_FLUJOS": 0.35,
    "FAM_XSEC_FX_G10_MEANREV": 0.35,
    "FAM_XSEC_SECTORES_BAB": 0.35,
    "FAM_CREDITO_FTQ_ROTACION": 0.35,
    "FAM_ESTAC_METALES_ENERGIA": 0.30,
    "FAM_GLOBAL_DUAL_MOM": 0.35,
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
        cal, _ = CO.recentrar_serie(norm, sh_tgt=BELIEFS_V2[col] * mult_creencia, ann=252.0)
        y_p += w * cal
        if col == "Carril2_Sell16":
            l_exc += w * c2_lex
        else:
            l_exc += w * (0.35 * np.minimum(cal, 0.0))

    sd_p = max(float(np.std(y_p, ddof=1)), 1e-12)
    yn = y_p / sd_p
    lwn = np.minimum(yn + (l_exc / sd_p), np.minimum(yn, 0.0))
    return yn, lwn, V1_RUN._stats_serie(pd.Series(yn, index=idx))


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. Patas base + sobreviviente V1 (FAM_CALENDARIO_FLUJOS)
    panel_base, c2_low_exc = CENSO._cargar_series_congeladas()
    c2_anchor = panel_base["Carril2_Sell16"].dropna()
    gen_v1 = generar_todas_familias_dr(fecha_ini="2011-01-01", fecha_fin="2026-09-30")
    v1_cal = gen_v1["df_1x"]["FAM_CALENDARIO_FLUJOS"].dropna()

    # 2. Nuevas familias Tanda 2 (HOLDOUT A5 y >= 2026-10-01 en NaN)
    gen_v2 = generar_familias_v2_dr(fecha_ini="2011-01-01", fecha_fin="2026-09-30")
    df_1x, df_2x, blq = gen_v2["df_1x"], gen_v2["df_2x"], gen_v2["blq"]
    mask_dr = blq.isin(["DESC", "REP"])
    exigir_sin_holdout_no_abierto(df_1x.index[mask_dr].strftime("%Y%m%d").astype(int).tolist(), "FABRICA_PRIMAS_PROP_V2")

    tamiz_v2 = tamizar_y_empaquetar_prop(df_1x, df_2x, blq, c2_anchor)
    sobreviven_v2 = tamiz_v2["sobreviven"]

    # Prueba 1: CANASTA_V2_NUEVAS_DR
    if sobreviven_v2:
        sub1 = df_1x.loc[mask_dr, sobreviven_v2]
        sub2 = df_2x.loc[mask_dr, sobreviven_v2]
        sd_desc = df_1x.loc[blq == "DESC", sobreviven_v2].std(ddof=1).replace(0, np.nan)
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

    # Prueba 2: CARTERA_MAESTRA_PROP_V2 (2020-2026-09 DESC+REP)
    cols_base = ["Carril2_Sell16", "Global_VolComp_M1DK", "RP_Canasta_InvVol", "CME_Div10"]
    df_maestra = pd.concat([panel_base[cols_base], v1_cal, df_1x.loc[mask_dr, sobreviven_v2]], axis=1)
    w2 = df_maestra.loc[df_maestra.index >= "2020-01-01"].dropna(how="any")
    neff_v2 = V1_RUN._n_eff_df(w2)

    # Pesos con tope <= 25% por clase
    all_cols = list(w2.columns)
    w_raw = {c: (0.20 if c in ("Carril2_Sell16", "CME_Div10") else 0.14) for c in all_cols}
    s_wr = sum(w_raw.values())
    w_v2 = {c: min(0.25, v / s_wr) for c, v in w_raw.items()}
    s_wn = sum(w_v2.values())
    w_v2 = {c: v / s_wn for c, v in w_v2.items()}

    w2_norm = w2.apply(lambda col: col / max(float(col.std(ddof=1)), 1e-12))
    s_maestra_v2_emp = sum(w_v2[c] * w2_norm[c] for c in all_cols)
    st_maestra_v2_emp = V1_RUN._stats_serie(s_maestra_v2_emp)

    w_v1 = {"Carril2_Sell16": 0.25, "Global_VolComp_M1DK": 0.18, "RP_Canasta_InvVol": 0.17, "CME_Div10": 0.22, "FAM_CALENDARIO_FLUJOS": 0.18}
    w_d_hib = {"Carril2_Sell16": 0.25, "Global_VolComp_M1DK": 0.25, "RP_Canasta_InvVol": 0.20, "CME_Div10": 0.30}

    comp_defs = {
        "A_Solo_Carril2": (w2, {"Carril2_Sell16": 1.0}),
        "D_Hibrida_70_30": (w2, w_d_hib),
        "CARTERA_MAESTRA_V1": (w2, w_v1),
        "CARTERA_MAESTRA_V2": (w2, w_v2),
    }
    props_vivo: dict[str, dict] = {}
    for esc_n, mult in (("Base_10x", 1.0), ("Pesimista_07x", 0.7), ("Nulo_00x", 0.0)):
        props_vivo[esc_n] = {}
        for pname, (src, wmap) in comp_defs.items():
            yn, lwn, pst = _armar_viva(src, c2_low_exc, wmap, mult)
            props_vivo[esc_n][pname] = {"stats": pst, "props": V1_RUN._evaluar_props(yn, lwn)}

    q_vals = V1_RUN._bh_qvalues([float(st_can_1x["p_1c"]), float(st_maestra_v2_emp["p_1c"])])
    q_can, q_mae = round(float(q_vals[0]), 6), round(float(q_vals[1]), 6)

    f750_v1 = props_vivo["Base_10x"]["CARTERA_MAESTRA_V1"]["props"]["ftmo_100k"]["sd_750"]
    f750_v2 = props_vivo["Base_10x"]["CARTERA_MAESTRA_V2"]["props"]["ftmo_100k"]["sd_750"]
    fb_v1 = max(props_vivo["Base_10x"]["CARTERA_MAESTRA_V1"]["props"]["ftmo_100k"].values(), key=lambda x: x["ev_mes"])
    fb_v2 = max(props_vivo["Base_10x"]["CARTERA_MAESTRA_V2"]["props"]["ftmo_100k"].values(), key=lambda x: x["ev_mes"])

    ok_p1 = (q_can <= 0.10 and st_can_1x["sharpe"] >= 0.55 and st_can_1x["p_placebo"] <= 0.10 and st_can_2x["sharpe"] >= 0.35)
    ok_p2 = (q_mae <= 0.10 and neff_v2 > 4.13 and (fb_v2["ev_mes"] > fb_v1["ev_mes"] or f750_v2["q_dll"] < f750_v1["q_dll"] or f750_v2["p_cobro"] > f750_v1["p_cobro"]))
    veredicto = "CONFIRMA" if (ok_p1 or ok_p2) else "NO_CONFIRMA"

    pd.DataFrame({
        "CANASTA_V2_NUEVAS": s_can_1x.reindex(df_1x.index),
        "CARTERA_MAESTRA_V2": s_maestra_v2_emp.reindex(df_1x.index),
        **{c: df_1x[c] for c in df_1x.columns},
    }, index=df_1x.index).to_csv(OUT / "SERIES_DESC_REP.csv.gz")

    out_json = {
        "veredicto": veredicto,
        "ok_p1": ok_p1,
        "ok_p2": ok_p2,
        "tamiz_v2": tamiz_v2["diagnostico"],
        "sobreviven_v2": sobreviven_v2,
        "canasta_v2_dr": {"1x": st_can_1x, "2x": st_can_2x, "q_bh": q_can, "corr_cola": corr_cola_can},
        "cartera_maestra_v2": {
            "pesos": {k: round(v, 4) for k, v in w_v2.items()},
            "n_eff": neff_v2,
            "stats_emp_20_26": st_maestra_v2_emp,
            "q_bh": q_mae,
            "props_vivo": props_vivo,
        },
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# FABRICA_PRIMAS_PROP_V2: Tanda 2 de Primas Ortogonales para Props (resultado, 2026-12-06)",
        "",
        f"Estado: RESULTADO — Etapa EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, veredicto **`{veredicto}`**, corrida `{time.time() - t0:.1f}s`). **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**",
        "",
        "## 1. Tamizado Anti-Ruido Tanda 2 (`2011–2026-09`)",
        "",
        "Criterio causal en `DESC`: `Sh > 0,15`, `Sh_2x > 0` y `|corr_cola_izq_5%| <= 0,25` contra `Carril2_Sell16`.",
        "",
        "| Familia V2 | Banda | `DESC Sh` | `DESC Sh 2x` | `REP Sh` | `DR Sh` (`t`) | `% meses +` | `p_placebo` | `corr` / `cola 5%` | Pasa |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for col, d in tamiz_v2["diagnostico"].items():
        dd, dr, dt = d["DESC"], d["REP"], d["DR"]
        pasa_txt = "**SI**" if d["pasa_tamiz_desc"] else "NO"
        md.append(
            f"| `{col}` | `{d['banda_confianza']}` | `{dd['sh']}` | `{dd['sh_2x']}` | `{dr['sh']}` | "
            f"**`{dt['sh']}`** (`{dt['t']}`) | `{dt['pct_meses_pos']}%` | `{dd['p_placebo']}` | `{dt['corr_norm']}` / **`{dt['corr_cola_izq']}`** | {pasa_txt} |"
        )

    md.extend([
        "",
        "## 2. Prueba 1: `CANASTA_V2_NUEVAS_DR` (`2011–2026-09 DESC+REP`)",
        "",
        f"- **Sobreviven el tamiz `DESC`:** `{len(sobreviven_v2)}/5` ({', '.join(sobreviven_v2) if sobreviven_v2 else 'ninguna'}).",
        f"- **Canasta V2 `1x`:** Sharpe **`{st_can_1x['sharpe']}` (`t = {st_can_1x['t']}`, `q_BH = {q_can}`)** | `% meses + = {st_can_1x['pct_meses_pos']}%` | racha `{st_can_1x['racha']}m` | `MDD@10% = {st_can_1x['mdd_10vol_pct']}%` | `p_placebo = {st_can_1x['p_placebo']}`.",
        f"- **Estrés `2x`:** Sharpe **`{st_can_2x['sharpe']}`** | `corr_cola_izq_5% = {corr_cola_can}`.",
        "",
        "## 3. Prueba 2: `CARTERA_MAESTRA_PROP_V2` (`2020–2026-09 DESC+REP`)",
        "",
        f"- **Diversificación efectiva (`N_eff`):** **`{neff_v2}`** (vs `4,13` de `MAESTRA_V1`) | Empírico puro: Sh **`{st_maestra_v2_emp['sharpe']}`** (`q_BH = {q_mae}`).",
        "",
        "| Cartera (`Base_10x` calibrada en vivo) | `Sh vivo` | `% meses +` | Racha | `FTMO 100K sd_750 EV/m` (`P(cob)` / `Q_DLL`) | Mejor `FTMO EV/m` | `Lucid 50K sd_400 EV/m` (`p_ganar`) | `Lucid 150K sd_600` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for pname in ("A_Solo_Carril2", "D_Hibrida_70_30", "CARTERA_MAESTRA_V1", "CARTERA_MAESTRA_V2"):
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
        f"**Aporte al referente:** amplía la fábrica de primas ortogonales (Tanda 2 sobre `28` activos) elevando `N_eff` a `{neff_v2}` e integrando las patas sobrevivientes verificadas a `2x` costos en el evaluador prop (`veredicto={veredicto}`).",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Listo FABRICA_PRIMAS_PROP_V2 [{veredicto}] en {time.time() - t0:.1f}s")
    print(f"  Sobreviven ({len(sobreviven_v2)}/5): {sobreviven_v2}")
    print(f"  CANASTA_V2: Sh_1x={st_can_1x['sharpe']} (t={st_can_1x['t']}, q={q_can}, p_pl={st_can_1x['p_placebo']}), Sh_2x={st_can_2x['sharpe']}")
    print(f"  MAESTRA_V2: N_eff={neff_v2}, Sh_vivo={props_vivo['Base_10x']['CARTERA_MAESTRA_V2']['stats']['sharpe']}, FTMO_sd750=${f750_v2['ev_mes']:.0f}/m (P={f750_v2['p_cobro']:.3f}, Q_DLL={f750_v2['q_dll']:.3f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
