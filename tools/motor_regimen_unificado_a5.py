#!/usr/bin/env python3
"""Motor 2 Etapas Unificado sobre Toda la Base (`SERIES_DIARIAS` + Tier 1A + Tier 1B + Tier 2/3) bajo HOLDOUT-A5.

Evalúa de forma estrictamente causal (cero HOLDOUT, EMBARGO ni TERMINAL >= 2026-10-01):
  1. Walk-Forward del Motor 2 Etapas (`max_corr_mismo_grupo=None` vs `0,45`) + Controles (Estático, 1 Etapa, Sin Meseta, Azar).
  2. Nulo obligatorio de volteo de signo por sesión (`B=60`).
  3. Perfilador causal de regímenes (`VOL/ESTRES/TASAS/EVENTO`) y gestor dinámico E-process sobre la cartera VIVO del generador.
  4. Búsqueda unificada de pares de meseta amplia decorrelacionados (`DESC -> REP`).
  5. Tablero de Candidatos HOY (última ventana limpia <= 2026-09-30) enriquecido con régimen y E-process.

Salidas:
  - docs/research/motor_regimen_unificado_20261208/INFORME_MOTOR_UNIFICADO.md
  - docs/research/motor_regimen_unificado_20261208/RESULTADOS_MOTOR_UNIFICADO.json
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.research import motor_regimen_2etapas as MR  # noqa: E402
from edgelab.research import regimen_meseta as RG  # noqa: E402
from tools import buscar_mesetas_decorrelacionadas as BM  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "motor_regimen_unificado_20261208"
OPS_PATHS = [
    ("T1A", ROOT / "docs/research/rescate_tier1a_a5_20261207/OPS_FINALISTAS_A5.csv.gz"),
    ("T1B", ROOT / "docs/research/rescate_tier1b_a5_20261208/OPS_FINALISTAS_TIER1B_A5.csv.gz"),
    ("T23", ROOT / "docs/research/rescate_tier2_3_a5_20261208/OPS_FINALISTAS_TIER2_3_A5.csv.gz"),
]


def construir_universo_unificado(incluir_ops: bool = True) -> tuple[MR.UniversoDiario, pd.DataFrame, dict[str, dict[str, str]]]:
    """Construye UniversoDiario unificado en `DESC+REP` desde `SERIES_DIARIAS` + ops rescatadas."""
    raw = pd.read_csv(ROOT / "docs/research/estabilidad_cartera_20261126/SERIES_DIARIAS.csv.gz")
    raw["ses"] = raw["dia"].str.replace("-", "").astype(np.int64)
    raw["bloque"] = [holdout.a5_bloque(int(s)) for s in raw["ses"]]
    clean = raw[raw["bloque"].isin(["DESC", "REP"])].sort_values("ses", kind="mergesort").reset_index(drop=True)
    holdout.exigir_sin_holdout_no_abierto(clean["ses"].to_numpy(np.int64), "MOTOR_UNIFICADO_SERIES")

    fechas = clean["ses"].to_numpy(dtype=np.int64)
    idx_f = {int(f): i for i, f in enumerate(fechas)}
    d_total = len(fechas)

    cols_sd = [c for c in clean.columns if c not in ("dia", "ses", "bloque")]
    X_sd = clean[cols_sd].to_numpy(dtype=float)
    sd_init = np.maximum(np.std(X_sd[:189], axis=0, ddof=1), 25.0)
    R_sd = X_sd / sd_init[None, :]
    C_sd = (np.abs(X_sd) > 1e-12).astype(np.float32)

    nombres = list(cols_sd)
    meta: dict[str, dict[str, str]] = {c: BM._parsear_familia_y_activo(c) for c in cols_sd}
    familias = [meta[c]["familia"] for c in cols_sd]
    instrumentos = [meta[c]["instrumento"] for c in cols_sd]
    sensores = list(instrumentos)
    es_cruzado = [False] * len(cols_sd)
    R_list = [R_sd]
    C_list = [C_sd]

    if incluir_ops:
        for tag, path in OPS_PATHS:
            if not path.exists():
                continue
            df_op = pd.read_csv(path)
            if not len(df_op):
                continue
            df_op = df_op[df_op["bloque"].isin(["DESC", "REP"]) & (df_op["fric_rel"] <= 0.08)].copy()
            if not len(df_op):
                continue
            holdout.exigir_sin_holdout_no_abierto(df_op["ses"].to_numpy(np.int64), f"MOTOR_UNIFICADO_{tag}")
            df_op = df_op[df_op["ses"] >= int(fechas[0])].copy()
            df_op["r_neto"] = df_op["pnl_neto_pts"] / df_op["risk_pts"]
            df_op = df_op[np.isfinite(df_op["r_neto"])]
            for (fam, reg), g in df_op.groupby(["familia", "regla"]):
                if len(g) < 20:
                    continue
                nom = f"{tag}:{fam}:{reg}"
                if nom in meta:
                    continue
                sym = str(g["sym"].iloc[0])
                r_col = np.zeros((d_total, 1), dtype=float)
                c_col = np.zeros((d_total, 1), dtype=np.float32)
                for s_i, grp in g.groupby("ses"):
                    pos = idx_f.get(int(s_i))
                    if pos is not None:
                        r_col[pos, 0] = float(grp["r_neto"].sum())
                        c_col[pos, 0] = float(len(grp))
                if float(c_col.sum()) < 15.0:
                    continue
                fam_raiz = f"{tag}_{fam}"
                meta[nom] = {"familia": fam_raiz, "instrumento": sym, "version": str(reg)}
                nombres.append(nom)
                familias.append(fam_raiz)
                instrumentos.append(sym)
                cruz = ("CRUZADO" in str(fam)) or ("_A_" in str(fam))
                sensores.append("EXT" if cruz else sym)
                es_cruzado.append(cruz)
                R_list.append(r_col)
                C_list.append(c_col)

    R_all = np.hstack(R_list)
    C_all = np.hstack(C_list)
    vecinos = [[] for _ in range(len(nombres))]
    for i in range(len(nombres)):
        for j in range(len(nombres)):
            if i != j and familias[i] == familias[j]:
                vecinos[i].append(j)

    univ = MR.UniversoDiario(
        fechas=fechas,
        R=R_all,
        C=C_all,
        nombres=nombres,
        familias=familias,
        instrumentos=instrumentos,
        sensores=sensores,
        es_cruzado=np.asarray(es_cruzado, dtype=bool),
        vecinos=vecinos,
        friccion_rel=np.full(len(nombres), 0.04, dtype=float),
    )
    return univ, clean[["ses", "bloque"]].copy(), meta


def _reconstruir_serie_vivo(univ: MR.UniversoDiario, folds: list[dict[str, Any]], paso: int = 21) -> tuple[np.ndarray, np.ndarray]:
    """Reconstruye (sesiones, retornos diarios) de la cartera VIVO del walk-forward."""
    nom_idx = {n: i for i, n in enumerate(univ.nombres)}
    f_pos = {int(f): i for i, f in enumerate(univ.fechas)}
    ses_out, r_out = [], []
    for fld in folds:
        p0 = f_pos.get(int(fld["fecha_vivo_0"]))
        if p0 is None:
            continue
        p1 = min(len(univ.fechas), p0 + int(paso))
        surv_idx = [nom_idx[n] for n in fld["nombres_surv"] if n in nom_idx]
        for t in range(p0, p1):
            ses_out.append(int(univ.fechas[t]))
            r_out.append(float(np.mean(univ.R[t, surv_idx])) if surv_idx else 0.0)
    return np.asarray(ses_out, dtype=np.int64), np.asarray(r_out, dtype=float)


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    univ, cal_df, meta = construir_universo_unificado(incluir_ops=True)
    tab_reg = RG.cargar_tabla_regimenes_causales()

    cfg = dict(
        w_is=189, w_rep=84, paso=21, k_top=15,
        min_ops_is=15, min_dias_is=15, min_ops_rep=8, min_dias_rep=8,
        min_meseta=0.35, max_por_grupo=2, alpha_bh=0.15,
    )
    print(f"[Motor Unificado] Universo: {univ.R.shape[0]} días DESC+REP x {univ.R.shape[1]} estrategias...", flush=True)
    wf_base = MR.ejecutar_walk_forward(univ, exigir_a5=True, max_corr_mismo_grupo=None, **cfg)
    wf_decorr = MR.ejecutar_walk_forward(univ, exigir_a5=True, max_corr_mismo_grupo=0.45, **cfg)

    print("[Control 1] Corriendo Nulo de volteo de signo por sesión (B=60)...", flush=True)
    nulo = MR.nulo_volteo_sesion(
        univ, wf_decorr, B=60, seed=20261208,
        w_is=cfg["w_is"], w_rep=cfg["w_rep"], paso=cfg["paso"], k_top=cfg["k_top"],
        min_ops_is=cfg["min_ops_is"], min_dias_is=cfg["min_dias_is"],
        min_ops_rep=cfg["min_ops_rep"], min_dias_rep=cfg["min_dias_rep"],
        min_meseta=cfg["min_meseta"], max_por_grupo=cfg["max_por_grupo"],
        alpha_bh=cfg["alpha_bh"], max_corr_mismo_grupo=0.45,
    )

    # Perfil causal de regímenes + E-process sobre la cartera VIVO del generador
    ses_vivo, r_vivo = _reconstruir_serie_vivo(univ, wf_decorr["folds"], paso=cfg["paso"])
    mitad = len(ses_vivo) // 2
    reg_vivo = RG.analizar_regimenes_estrategia(
        ses_vivo[:mitad], r_vivo[:mitad], ses_vivo[mitad:], r_vivo[mitad:], "NQ", tab_reg, min_n_bucket=25
    ) if len(ses_vivo) >= 60 else {}
    ep_vivo = RG.gestor_eprocess_regimen(ses_vivo, r_vivo) if len(ses_vivo) else {}

    # Pares decorrelacionados sobre todo el universo unificado (`DESC -> REP`)
    m_desc = (cal_df["bloque"] == "DESC").to_numpy()
    m_rep = (cal_df["bloque"] == "REP").to_numpy()
    df_all = pd.DataFrame(univ.R, columns=univ.nombres)
    pares_uni = RG.buscar_pares_meseta_decorrelacionados(
        df_all[m_desc].reset_index(drop=True),
        df_all[m_rep].reset_index(drop=True),
        meta, corr_max=0.45, overlap_max=0.65, min_dias_desc=20, min_t_desc=1.0,
    )

    # Tablero de candidatos HOY (última ventana limpia <= 2026-09-30)
    hoy = MR.generar_candidatos_hoy(
        univ, w_is=189, w_rep=84, k_top=20,
        min_ops_is=15, min_dias_is=15, min_ops_rep=8, min_dias_rep=8,
        min_meseta=0.35, max_por_grupo=2, alpha_bh=0.20,
        exigir_a5=True, max_corr_mismo_grupo=0.45,
    )
    nom_idx = {n: i for i, n in enumerate(univ.nombres)}
    for cand in hoy["candidatos"]:
        j = nom_idx[cand["nombre"]]
        r_j = univ.R[:, j]
        m_act = np.abs(r_j) > 1e-12
        ep_c = RG.gestor_eprocess_regimen(univ.fechas[m_act], r_j[m_act])
        rg_c = RG.analizar_regimenes_estrategia(
            univ.fechas[m_desc & m_act], r_j[m_desc & m_act],
            univ.fechas[m_rep & m_act], r_j[m_rep & m_act],
            cand["instrumento"], tab_reg, min_n_bucket=15,
        )
        cand["regimen_perfil"] = rg_c.get("perfil", "-")
        cand["eprocess_estado"] = ep_c["estado_final"]
        cand["eprocess_ret_mdd_gest"] = ep_c["gestionada"]["ret_mdd"]

    res = {
        "fecha": "2026-12-08",
        "tiempo_s": round(time.perf_counter() - t0, 1),
        "universo": {
            "dias": int(univ.R.shape[0]),
            "estrategias": int(univ.R.shape[1]),
            "de_ops_tier1_2_3": int(sum(1 for n in univ.nombres if ":" in n)),
        },
        "walk_forward_sin_tope": {
            "n_folds": wf_base["n_folds"],
            "media_surv_fold": wf_base["media_surv_por_fold"],
            "cartera_uncond": wf_base["cartera_uncond"],
            "cartera_condicional": wf_base["cartera_condicional"],
        },
        "walk_forward_decorr_045": {
            "n_folds": wf_decorr["n_folds"],
            "media_surv_fold": wf_decorr["media_surv_por_fold"],
            "vida_media_meses": wf_decorr["vida_media_meses"],
            "cartera_uncond": wf_decorr["cartera_uncond"],
            "cartera_condicional": wf_decorr["cartera_condicional"],
            "retencion": wf_decorr["retencion"],
        },
        "nulo_volteo_sesion": nulo,
        "regimenes_vivo": reg_vivo,
        "eprocess_vivo": ep_vivo,
        "pares_decorrelacionados_unificado": pares_uni,
        "candidatos_hoy": hoy,
    }
    (OUT_DIR / "RESULTADOS_MOTOR_UNIFICADO.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )

    u_b = wf_base["cartera_uncond"]["motor_2etapas"]
    u_d = wf_decorr["cartera_uncond"]["motor_2etapas"]
    u_est = wf_decorr["cartera_uncond"]["ctrl_estatico_match"]
    u_1et = wf_decorr["cartera_uncond"]["ctrl_1etapa"]
    u_sm = wf_decorr["cartera_uncond"]["ctrl_sin_meseta"]
    u_az = wf_decorr["cartera_uncond"]["ctrl_azar"]

    md = [
        "# Motor 2 Etapas Unificado sobre Toda la Base (`HOLDOUT-A5`)",
        "",
        f"Fecha: `2026-12-08` | Script: `tools/motor_regimen_unificado_a5.py` | Universo: `{univ.R.shape[0]}` días `DESC+REP` x `{univ.R.shape[1]}` estrategias (`{res['universo']['de_ops_tier1_2_3']}` de rescates Tier 1A/1B/2/3 en `R`) | Tiempo: `{res['tiempo_s']}s`",
        "Gobernanza: **0 sesiones `HOLDOUT A5`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**.",
        "",
        "---",
        "",
        "## 1. Desempeño `VIVO` Walk-Forward + Controles y Ablación (`max_corr_mismo_grupo = 0,45`)",
        "",
        "| Modelo / Control | Días `VIVO` | `R` Total | `R/día` | Sharpe Anual | `MDD_R` | `Ret/MDD` |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for etiq, blk in (
        ("**Motor 2 Etapas (`max_corr=0,45`)**", u_d),
        ("Motor 2 Etapas (sin tope corr)", u_b),
        ("Control Estático (match folds)", u_est),
        ("Control 1 Etapa (sin REP)", u_1et),
        ("Control Sin Meseta", u_sm),
        ("Control Azar", u_az),
    ):
        rm = blk["r_total"] / max(abs(blk["mdd_r"]), 1e-6)
        md.append(
            f"| {etiq} | {blk['dias']} | {blk['r_total']:+.2f} | {blk['r_medio_dia']:+.4f} | "
            f"**{blk['sharpe_anual']:.2f}** | {blk['mdd_r']:.2f} | {rm:.2f} |"
        )

    md.extend([
        "",
        f"- **Control Nulo (volteo por sesión, `B=60`):** `p_regimen_sharpe = {nulo['p_regimen_sharpe']:.4f}`, "
        f"`p_regimen_r_medio = {nulo['p_regimen_r_medio']:.4f}`, `FDR empírico = {nulo['fdr_empirico_sobreajuste']:.3f}` "
        f"(`surv/fold real = {wf_decorr['media_surv_por_fold']:.2f}` vs `nulo = {nulo['null_surv_por_fold_media']:.2f}`), "
        f"vida media = `{wf_decorr['vida_media_meses']}` meses.",
        f"- **Cartera condicional (`folds_activos = {wf_decorr['cartera_condicional']['folds_activos']}/{wf_decorr['cartera_condicional']['folds_totales']}`):** "
        f"Sharpe = **{wf_decorr['cartera_condicional']['motor_2etapas_cond']['sharpe_anual']:.2f}** vs Estático match = `{wf_decorr['cartera_condicional']['estatico_match_cond']['sharpe_anual']:.2f}`.",
        "",
        "## 2. Regímenes Causales y E-Process sobre la Cartera `VIVO` del Generador",
        "",
        f"- Perfil dominante primera mitad `VIVO`: **`{reg_vivo.get('perfil', '-')}`** "
        f"(`mean_R` 1ra mitad = `{reg_vivo.get('base_desc', {}).get('mean_R', float('nan')):+.4f}` -> 2da mitad = `{reg_vivo.get('base_rep', {}).get('mean_R', float('nan')):+.4f}`).",
    ])
    if ep_vivo:
        md.append(
            f"- **Gestor E-Process sobre cartera `VIVO`:** `Ret/MDD` base = `{ep_vivo['base']['ret_mdd']:.2f}` (`MDD={ep_vivo['base']['mdd_R']:.2f}R`) "
            f"-> gestionado = **`{ep_vivo['gestionada']['ret_mdd']:.2f}`** (`MDD={ep_vivo['gestionada']['mdd_R']:.2f}R`), "
            f"`% días full = {ep_vivo['pct_dias_full']*100:.0f}%`, estado actual = `{ep_vivo['estado_final']}`."
        )

    md.extend([
        "",
        f"## 3. Pares de Meseta Decorrelacionados Unificados (`{len(pares_uni)}` encontrados, `{sum(1 for p in pares_uni if p['veredicto'] == 'CONFIRMADO_OOS')}` confirmados OOS)",
        "",
        "| Familia | Tipo | Par (`A` + `B`) | `corr DESC -> REP` | `Sh Combo DESC -> REP` | `Ret/MDD REP` | Veredicto |",
        "|---|---|---|---:|---:|---:|---|",
    ])
    for p in pares_uni[:15]:
        md.append(
            f"| `{p['familia']}` | {p['tipo']} | `{p['var_a']}` + `{p['var_b']}` | {p['corr_desc']:+.2f} -> {p['corr_rep']:+.2f} | "
            f"{p['sh_combo_desc']:.2f} -> **{p['sh_combo_rep']:.2f}** | {p['ret_mdd_combo_rep']:.2f} | `{p['veredicto']}` |"
        )

    md.extend([
        "",
        f"## 4. Tablero de Candidatos HOY (Última Ventana Limpia `REP {hoy['ventana_rep']}`, `p_Simes = {hoy['p_simes_lote']:.4f}`, `n = {hoy['n_sobrevivientes']}`)",
        "",
        "| Candidato | Familia | Inst. | `IS t_ses` | `REP mu_R` (`n`, `q_BH`) | Perfil Régimen | E-Process (`Ret/MDD`) |",
        "|---|---|---|---:|---|---|---|",
    ])
    for c in hoy["candidatos"]:
        md.append(
            f"| `{c['nombre']}` | `{c['familia']}` | {c['instrumento']} | {c['is_t_ses']:.2f} | "
            f"{c['rep_mu_r']:+.3f} (n={c['rep_n_ops']}, q={c['rep_q_bh']:.3f}) | `{c['regimen_perfil']}` | "
            f"`{c['eprocess_estado']}` ({c['eprocess_ret_mdd_gest']:.2f}) |"
        )
    if not hoy["candidatos"]:
        md.append("| _Ningún candidato sobrevivió en la última ventana limpia_ | - | - | - | - | - | - |")

    md_path = OUT_DIR / "INFORME_MOTOR_UNIFICADO.md"
    md_path.write_text("\n".join(md), encoding="utf-8")
    print(f"OK -> {md_path}")


if __name__ == "__main__":
    main()
