#!/usr/bin/env python3
"""Escaneo de pares de meseta amplia decorrelacionados, mapa causal de regímenes y benchmark del generador (2026-12-08).

Opera exclusivamente sobre sesiones limpias `DESC` y `REP` de `HOLDOUT-A5` (cero `HOLDOUT`, `EMBARGO` ni `TERMINAL`):
  1. Pares de la misma familia rentables en `DESC` (`corr <= 0,45`, `jaccard <= 0,65`, mejora `Sharpe >= +8%`) validados en `REP`:
     - Intra-activo (dos versiones/sub-reglas de la misma familia en el mismo instrumento).
     - Cross-activo (misma familia en dos instrumentos).
  2. Mapa causal de regímenes (`VOL_ALTA/MEDIA/BAJA`, `CONTANGO/BACKWARDATION`, `ALTA_TASA/ZIRP`, `EVENTO_MACRO`) + E-process
     sobre el núcleo activo (`T, R, Z, SOM, Franklin`).
  3. Ablación causal Walk-Forward del Generador 2 Etapas (`max_corr_mismo_grupo=None` vs `0,45`) sobre `100` series.

Salidas:
  - docs/research/mesetas_y_regimenes_20261208/INFORME_MESETAS_Y_REGIMENES.md
  - docs/research/mesetas_y_regimenes_20261208/RESULTADOS_MESETAS_Y_REGIMENES.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.research import motor_regimen_2etapas as MR  # noqa: E402
from edgelab.research import regimen_meseta as RG  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "mesetas_y_regimenes_20261208"
NUCLEO = ["T_NQ", "T_ES", "R_NQ", "R_ES", "Z_NQ", "SOMSF_NQ", "SOMSF_ES", "FR_NQ", "FR_ES", "FR_GC"]


def _parsear_familia_y_activo(col: str) -> dict[str, str]:
    """Mapea nombre de columna de SERIES_DIARIAS a (familia canonica, instrumento)."""
    partes = col.split("_")
    inst = partes[-1]
    raiz = "_".join(partes[:-1])
    if raiz in ("R", "RQ5"):
        fam = "R_REVERSION"
    elif raiz.startswith("FS_"):
        fam = "FRANKLIN_SUB"
    elif raiz in ("C2EVRP", "C2_EVRPN"):
        fam = "C2_EVRP"
    elif raiz in ("C2VZ", "C2_VZN"):
        fam = "C2_VZ"
    elif raiz.startswith("C2_") and raiz.endswith("N") and len(raiz) > 4:
        fam = raiz[:-1]
    else:
        fam = raiz
    return {"familia": fam, "instrumento": inst, "version": raiz}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(ROOT / "docs/research/estabilidad_cartera_20261126/SERIES_DIARIAS.csv.gz")
    raw["ses"] = raw["dia"].str.replace("-", "").astype(np.int64)
    raw["bloque"] = [holdout.a5_bloque(int(s)) for s in raw["ses"]]
    clean = raw[raw["bloque"].isin(["DESC", "REP"])].sort_values("ses", kind="mergesort").reset_index(drop=True)
    holdout.exigir_sin_holdout_no_abierto(clean["ses"].to_numpy(np.int64), "MESETAS_Y_REGIMENES_A5")

    cols = [c for c in clean.columns if c not in ("dia", "ses", "bloque")]
    meta = {c: _parsear_familia_y_activo(c) for c in cols}

    df_desc = clean[clean["bloque"] == "DESC"][cols].reset_index(drop=True)
    df_rep = clean[clean["bloque"] == "REP"][cols].reset_index(drop=True)

    # 1. Pares de meseta amplia decorrelacionados
    pares = RG.buscar_pares_meseta_decorrelacionados(
        df_desc, df_rep, meta, corr_max=0.45, overlap_max=0.65, min_dias_desc=20, min_t_desc=1.0
    )
    pares_intra = [p for p in pares if p["tipo"] == "INTRA_ACTIVO"]
    pares_cross = [p for p in pares if p["tipo"] == "CROSS_ACTIVO"]

    # 2. Mapa causal de regímenes + gestor E-process sobre el núcleo
    tab_reg = RG.cargar_tabla_regimenes_causales()
    sub_d = clean[clean["bloque"] == "DESC"].reset_index(drop=True)
    sub_r = clean[clean["bloque"] == "REP"].reset_index(drop=True)
    ses_d = sub_d["ses"].to_numpy(dtype=np.int64)
    ses_r = sub_r["ses"].to_numpy(dtype=np.int64)
    ses_all = clean["ses"].to_numpy(dtype=np.int64)

    regimenes_nucleo: list[dict[str, Any]] = []
    for col in NUCLEO:
        sym = col.split("_")[-1]
        xd = sub_d[col].to_numpy(dtype=float)
        xr = sub_r[col].to_numpy(dtype=float)
        xa = clean[col].to_numpy(dtype=float)
        sd_d = float(np.std(xd[np.abs(xd) > 1e-12], ddof=1)) if np.sum(np.abs(xd) > 1e-12) > 5 else 100.0
        # Evaluar sobre días donde la estrategia operó para no diluir señal por días flat
        m_d = np.abs(xd) > 1e-12
        m_r = np.abs(xr) > 1e-12
        m_a = np.abs(xa) > 1e-12
        reg_out = RG.analizar_regimenes_estrategia(ses_d[m_d], xd[m_d] / sd_d, ses_r[m_r], xr[m_r] / sd_d, sym, tab_reg, min_n_bucket=15)
        eproc = RG.gestor_eprocess_regimen(ses_all[m_a], xa[m_a] / sd_d)
        regimenes_nucleo.append({
            "estrategia": col,
            "sym": sym,
            "perfil": reg_out["perfil"],
            "base_desc_R": reg_out["base_desc"]["mean_R"],
            "base_rep_R": reg_out["base_rep"]["mean_R"],
            "filtro_eje": reg_out["filtro_eje"],
            "filtro_excluir": reg_out["filtro_excluir"],
            "rep_con_filtro_R": reg_out["rep_con_filtro"]["mean_R"] if reg_out["rep_con_filtro"] else None,
            "eprocess": eproc,
            "por_eje": reg_out["por_eje"],
        })

    # 3. Ablación causal Walk-Forward del Generador 2 Etapas (sin vs con max_corr_mismo_grupo=0.45)
    # Normalizamos cada columna por la desviación estándar en sus primeros 180 días (estrictamente causal) o escala por activo
    X_raw = clean[cols].to_numpy(dtype=float)
    C_raw = (np.abs(X_raw) > 1e-12).astype(np.float32)
    sd_init = np.maximum(np.std(X_raw[:189], axis=0, ddof=1), 25.0)
    R_norm = X_raw / sd_init[None, :]
    vecinos = [[] for _ in range(len(cols))]
    for i, ci in enumerate(cols):
        fi = meta[ci]["familia"]
        for j, cj in enumerate(cols):
            if i != j and meta[cj]["familia"] == fi:
                vecinos[i].append(j)

    univ = MR.UniversoDiario(
        fechas=ses_all,
        R=R_norm,
        C=C_raw,
        nombres=cols,
        familias=[meta[c]["familia"] for c in cols],
        instrumentos=[meta[c]["instrumento"] for c in cols],
        vecinos=vecinos,
    )
    wf_base = MR.ejecutar_walk_forward(
        univ, w_is=189, w_rep=84, paso=21, k_top=15, min_ops_is=15, min_dias_is=15,
        min_ops_rep=8, min_dias_rep=8, min_meseta=0.50, max_por_grupo=3, alpha_bh=0.15,
        exigir_a5=True, max_corr_mismo_grupo=None,
    )
    wf_decorr = MR.ejecutar_walk_forward(
        univ, w_is=189, w_rep=84, paso=21, k_top=15, min_ops_is=15, min_dias_is=15,
        min_ops_rep=8, min_dias_rep=8, min_meseta=0.50, max_por_grupo=3, alpha_bh=0.15,
        exigir_a5=True, max_corr_mismo_grupo=0.45,
    )
    hoy_decorr = MR.generar_candidatos_hoy(
        univ, w_is=189, w_rep=84, k_top=20, min_ops_is=15, min_dias_is=15,
        min_ops_rep=8, min_dias_rep=8, min_meseta=0.50, max_por_grupo=3, alpha_bh=0.15,
        exigir_a5=True, max_corr_mismo_grupo=0.45,
    )

    res = {
        "n_desc": int(len(df_desc)),
        "n_rep": int(len(df_rep)),
        "n_estrategias": len(cols),
        "pares_intra_activo": pares_intra,
        "pares_cross_activo": pares_cross,
        "regimenes_nucleo": regimenes_nucleo,
        "ablacion_generador": {
            "sin_tope_corr": {
                "cartera_uncond": wf_base["cartera_uncond"]["motor_2etapas"],
                "cartera_cond": wf_base["cartera_condicional"]["motor_2etapas_cond"],
                "media_surv_fold": wf_base["media_surv_por_fold"],
            },
            "con_max_corr_045": {
                "cartera_uncond": wf_decorr["cartera_uncond"]["motor_2etapas"],
                "cartera_cond": wf_decorr["cartera_condicional"]["motor_2etapas_cond"],
                "media_surv_fold": wf_decorr["media_surv_por_fold"],
            },
            "candidatos_recientes_decorr": hoy_decorr,
        },
    }
    (OUT_DIR / "RESULTADOS_MESETAS_Y_REGIMENES.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )

    # Render Markdown
    md = [
        "# Mesetas Amplias Decorrelacionadas, Mapa Causal de Regímenes y Mejora del Generador",
        "",
        f"Fecha: `2026-12-08` | Script: `tools/buscar_mesetas_decorrelacionadas.py` | Base: `SERIES_DIARIAS` (`DESC n={len(df_desc)}`, `REP n={len(df_rep)}`, `100` estrategias)",
        "Gobernanza: **0 sesiones `HOLDOUT A5`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; selección/cortes solo en `DESC` y verificación pura en `REP`.",
        "",
        "---",
        "",
        "## 1. Pares de Meseta Amplia Decorrelacionados (Misma Familia, `corr_DESC <= 0,45`, Validados en `REP`)",
        "",
        f"- Total descubiertos en `DESC`: **`{len(pares_intra)}`** pares **INTRA-ACTIVO** (mismo símbolo, distinta versión) y **`{len(pares_cross)}`** pares **CROSS-ACTIVO** (misma familia en dos activos).",
        f"- Confirmados OOS en `REP` (`mean_A > 0` y `mean_B > 0` y `corr_REP <= 0,55`): **`{sum(1 for p in pares_intra if p['veredicto'] == 'CONFIRMADO_OOS')}`** INTRA-ACTIVO y **`{sum(1 for p in pares_cross if p['veredicto'] == 'CONFIRMADO_OOS')}`** CROSS-ACTIVO.",
        "",
        "### Top Pares INTRA-ACTIVO (dos versiones rentables y decorrelacionadas de la misma familia en el mismo activo)",
        "",
        "| Familia | Par (`A` vs `B`) | `corr DESC -> REP` | `Jaccard DESC` | `Sh A -> B` (`DESC`) | `Sh Combo DESC` | `Sh A -> B` (`REP`) | `Sh Combo REP` | `Ret/MDD REP` | Veredicto |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for p in pares_intra[:20]:
        md.append(
            f"| `{p['familia']}` | `{p['var_a']}` + `{p['var_b']}` | {p['corr_desc']:+.2f} -> {p['corr_rep']:+.2f} | {p['jaccard_desc']:.2f} | "
            f"{p['sh_a_desc']:.2f} / {p['sh_b_desc']:.2f} | **{p['sh_combo_desc']:.2f}** | "
            f"{p['sh_a_rep']:.2f} / {p['sh_b_rep']:.2f} | **{p['sh_combo_rep']:.2f}** | {p['ret_mdd_combo_rep']:.2f} | `{p['veredicto']}` |"
        )
    if not pares_intra:
        md.append("| - | _Sin pares intra-activo con `corr<=0,45` y ambos positivos en DESC_ | - | - | - | - | - | - | - | - |")

    md.extend([
        "",
        "### Top Pares CROSS-ACTIVO (misma estrategia decorrelacionada entre instrumentos)",
        "",
        "| Familia | Par (`A` vs `B`) | `corr DESC -> REP` | `Sh A / B` (`DESC`) | `Sh Combo DESC` | `Sh A / B` (`REP`) | `Sh Combo REP` | `Ret/MDD REP` | Veredicto |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|",
    ])
    for p in pares_cross[:20]:
        md.append(
            f"| `{p['familia']}` | `{p['var_a']}` + `{p['var_b']}` | {p['corr_desc']:+.2f} -> {p['corr_rep']:+.2f} | "
            f"{p['sh_a_desc']:.2f} / {p['sh_b_desc']:.2f} | **{p['sh_combo_desc']:.2f}** | "
            f"{p['sh_a_rep']:.2f} / {p['sh_b_rep']:.2f} | **{p['sh_combo_rep']:.2f}** | {p['ret_mdd_combo_rep']:.2f} | `{p['veredicto']}` |"
        )

    md.extend([
        "",
        "---",
        "",
        "## 2. Mapa Causal de Regímenes y Gestor E-Process sobre el Núcleo (`DESC -> REP`)",
        "",
        "| Estrategia | Perfil `DESC` | `mean_R DESC -> REP` | Filtro Causal `DESC` | `REP` Sin -> Con Filtro | E-Process Base `Ret/MDD` -> Gest. `Ret/MDD` | `% Días Full` / Estado |",
        "|---|---|---:|---|---|---:|---|",
    ])
    for rg in regimenes_nucleo:
        ep = rg["eprocess"]
        f_txt = f"{rg['filtro_eje']} != {rg['filtro_excluir']}" if rg["filtro_eje"] else "-"
        r_txt = f"{rg['base_rep_R']:+.3f} -> {rg['rep_con_filtro_R']:+.3f}" if rg["rep_con_filtro_R"] is not None else f"{rg['base_rep_R']:+.3f}"
        md.append(
            f"| `{rg['estrategia']}` | `{rg['perfil']}` | {rg['base_desc_R']:+.3f} -> {rg['base_rep_R']:+.3f} | `{f_txt}` | {r_txt} | "
            f"{ep['base']['ret_mdd']:.2f} (`mdd={ep['base']['mdd_R']:.1f}R`) -> **{ep['gestionada']['ret_mdd']:.2f}** (`mdd={ep['gestionada']['mdd_R']:.1f}R`) | "
            f"{ep['pct_dias_full']*100:.0f}% / `{ep['estado_final']}` |"
        )

    wb = res["ablacion_generador"]["sin_tope_corr"]["cartera_uncond"]
    wd = res["ablacion_generador"]["con_max_corr_045"]["cartera_uncond"]
    cb = res["ablacion_generador"]["sin_tope_corr"]["cartera_cond"]
    cd = res["ablacion_generador"]["con_max_corr_045"]["cartera_cond"]
    rm_wb = wb["r_total"] / max(abs(wb["mdd_r"]), 1e-6)
    rm_wd = wd["r_total"] / max(abs(wd["mdd_r"]), 1e-6)
    rm_cb = cb["r_total"] / max(abs(cb["mdd_r"]), 1e-6)
    rm_cd = cd["r_total"] / max(abs(cd["mdd_r"]), 1e-6)
    md.extend([
        "",
        "---",
        "",
        "## 3. Ablación del Generador 2 Etapas (`max_corr_mismo_grupo = None` vs `0,45`)",
        "",
        "| Variante Generador | Uncond Sharpe | Uncond `Ret/MDD` | Uncond `MDD_R` | Cond. Sharpe | Cond. `Ret/MDD` | Surv/Fold |",
        "|---|---:|---:|---:|---:|---:|---:|",
        f"| Sin tope de correlación (`None`) | {wb['sharpe_anual']:.2f} | {rm_wb:.2f} | {wb['mdd_r']:.2f} | {cb['sharpe_anual']:.2f} | {rm_cb:.2f} | {res['ablacion_generador']['sin_tope_corr']['media_surv_fold']:.2f} |",
        f"| **Con `max_corr_mismo_grupo = 0,45`** | **{wd['sharpe_anual']:.2f}** | **{rm_wd:.2f}** | **{wd['mdd_r']:.2f}** | **{cd['sharpe_anual']:.2f}** | **{rm_cd:.2f}** | {res['ablacion_generador']['con_max_corr_045']['media_surv_fold']:.2f} |",
        "",
        f"Última ventana limpia (`REP` {hoy_decorr['ventana_rep']}): `{hoy_decorr['n_sobrevivientes']}` sobrevivientes (`p_Simes = {hoy_decorr['p_simes_lote']:.4f}`).",
        "",
    ])

    md_path = OUT_DIR / "INFORME_MESETAS_Y_REGIMENES.md"
    md_path.write_text("\n".join(md), encoding="utf-8")
    print(f"OK -> {md_path} | intra={len(pares_intra)} cross={len(pares_cross)}")


if __name__ == "__main__":
    main()
