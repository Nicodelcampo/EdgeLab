#!/usr/bin/env python3
"""Rescate sistemático del Tier 2 (Cruzados) y Tier 3 (Indicadores Propios en R) bajo HOLDOUT-A5 (2018-01 .. 2026-09).

Tier 2 — Cruzados Sensor != Ejecución (patrón `U1-CRUZADO`, `u1_cfd` con escala mensual adaptativa):
  1. T2_1_U1_ES_A_NQ_CRUZADO   (`ES -> NQ`)
  2. T2_2_U1_NQ_A_ES_CRUZADO   (`NQ -> ES`)
  3. T2_3_U1_NQ_A_YM_CRUZADO   (`NQ -> YM`)

Tier 3 — Indicadores propios de Nico M1-nativos evaluados en unidad `R`:
  4. T3_1A_DOBLE_RETROCESO_NQ     (`doble_retroceso`, `NQ -> NQ`)
  5. T3_1B_DOBLE_RETROCESO_ES     (`doble_retroceso`, `ES -> ES`)
  6. T3_1C_DOBLE_RETROCESO_ES_NQ  (`doble_retroceso`, `ES -> NQ`)
  7. T3_2A_SEGUNDO_INTENTO_NQ     (`segundo_intento`, `NQ -> NQ`)
  8. T3_2B_SEGUNDO_INTENTO_ES_NQ  (`segundo_intento`, `ES -> NQ`)
  9. T3_3_EXPANSION_ZONAS_NQ      (`expansion_zonas`, `NQ -> NQ`)
  10. T3_4_ESPEJO_REGLA_NQ        (`espejo_regla`, `NQ -> NQ`)

Salidas:
  - docs/research/rescate_tier2_3_a5_20261208/INFORME_TIER2_3_A5.md
  - docs/research/rescate_tier2_3_a5_20261208/RESULTADOS_TIER2_3_A5.json
  - docs/research/rescate_tier2_3_a5_20261208/OPS_FINALISTAS_TIER2_3_A5.csv.gz
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.research import (  # noqa: E402
    doble_retroceso,
    espejo_regla,
    expansion_zonas,
    grilla_generica as GG,
    regimen_meseta as RG,
    segundo_intento,
    u1_cfd,
)
from tools import rescate_tier1a_a5 as RT1A  # noqa: E402
from tools import rescate_tier1b_a5 as RT1B  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "rescate_tier2_3_a5_20261208"
DESDE_A5 = 20180102
HASTA_A5 = 20260930


def _construir_celdas_doble_retroceso(exp, cortes: dict) -> list[dict[str, Any]]:
    """Vecindad estructurada para `doble_retroceso` (`modo x resolucion x imp1 x ret1 x 6 ejecuciones`)."""
    P = GG.perillas(exp, cortes)
    any_lv = [RT1A._any_lv(p) for p in P[:-1]]
    cands: list[dict[str, Any]] = []
    seen = set()

    def add(nom: str, cel: list[int], es_hist: bool = False):
        tc = tuple(cel)
        if tc in seen:
            return
        seen.add(tc)
        cands.append({"nombre": nom, "celda": list(cel), "es_hist": es_hist})

    add("HIST_DR_BASE", [0, 1, any_lv[2], any_lv[3], any_lv[4], any_lv[5], any_lv[6], any_lv[7], any_lv[8], any_lv[9], 0], True)

    for modo in (0, 1):
        for res_i in (0, 1, 2):
            for imp1 in (0, 1):
                for ret1 in (1, 3):
                    for ej_i, ej_t in enumerate(exp.EJECUCIONES):
                        add(
                            f"m{modo}_r{res_i}_i{imp1}_rt{ret1}_{ej_t[0]}_{ej_t[1]}",
                            [modo, res_i, imp1, ret1, any_lv[4], any_lv[5], any_lv[6], any_lv[7], any_lv[8], any_lv[9], ej_i],
                        )
    return cands


def _construir_celdas_segundo_intento(exp, cortes: dict) -> list[dict[str, Any]]:
    """Vecindad estructurada para `segundo_intento` (`N x r x A/H x dur_ida x 4 ejecuciones`)."""
    P = GG.perillas(exp, cortes)
    any_lv = [RT1A._any_lv(p) for p in P[:-1]]
    cands: list[dict[str, Any]] = []
    seen = set()

    def add(nom: str, cel: list[int], es_hist: bool = False):
        tc = tuple(cel)
        if tc in seen:
            return
        seen.add(tc)
        cands.append({"nombre": nom, "celda": list(cel), "es_hist": es_hist})

    add("HIST_SI_BASE", [0, 1, any_lv[2], any_lv[3], 0], True)

    for n_i in (0, 1, 2):
        for r_i in (0, 1, 2):
            for ah in (0, any_lv[2]):
                for dur in (0, any_lv[3]):
                    for ej_i, ej_t in enumerate(exp.EJECUCIONES):
                        add(
                            f"N{n_i}_r{r_i}_ah{ah}_d{dur}_{ej_t[0]}_{ej_t[1]}",
                            [n_i, r_i, ah, dur, ej_i],
                        )
    return cands


def _construir_celdas_expansion_zonas(exp, cortes: dict) -> list[dict[str, Any]]:
    """Vecindad estructurada para `expansion_zonas` (`variante x R x n_zonas x velocidad x ejecuciones clave`)."""
    P = GG.perillas(exp, cortes)
    any_lv = [RT1A._any_lv(p) for p in P[:-1]]
    ej_map = {ej: i for i, ej in enumerate(exp.EJECUCIONES)}
    cands: list[dict[str, Any]] = []
    seen = set()

    def add(nom: str, cel: list[int], es_hist: bool = False):
        tc = tuple(cel)
        if tc in seen:
            return
        seen.add(tc)
        cands.append({"nombre": nom, "celda": list(cel), "es_hist": es_hist})

    deseadas = [
        ("CONTRA", "E1A", "A", 0.5),
        ("CONTRA", "E1A", "50", 0.5),
        ("CONTRA", "E1C", "A", 0.5),
        ("CONTRA", "E1A", "ZONAS", 0.5),
        ("FAVOR", "E1A", "1R", 0.5),
        ("FAVOR", "E1A", "2R", 0.5),
    ]
    ej_indices = [ej_map[e] for e in deseadas if e in ej_map]
    if not ej_indices:
        ej_indices = list(range(min(6, len(exp.EJECUCIONES))))

    add("HIST_EZ_BASE", [0, 1, 1, any_lv[3], any_lv[4], any_lv[5], any_lv[6], any_lv[7], ej_indices[0]], True)

    for var_i in (0, 1):
        for r_i in (0, 1, 2):
            for nz in (0, 1, 2):
                for vel in (0, any_lv[3]):
                    for ej_i in ej_indices:
                        ej_t = exp.EJECUCIONES[ej_i]
                        add(
                            f"v{var_i}_R{r_i}_nz{nz}_vel{vel}_{ej_t[0][:3]}_{ej_t[1]}_{ej_t[2]}",
                            [var_i, r_i, nz, vel, any_lv[4], any_lv[5], any_lv[6], any_lv[7], ej_i],
                        )
    return cands


def _construir_celdas_espejo_regla(exp, cortes: dict) -> list[dict[str, Any]]:
    """Vecindad estructurada para `espejo_regla` (`direccion x entrada x solo_rth x eficiencia x semejanza`)."""
    P = GG.perillas(exp, cortes)
    any_lv = [RT1A._any_lv(p) for p in P[:-1]]
    cands: list[dict[str, Any]] = []
    seen = set()

    def add(nom: str, cel: list[int], es_hist: bool = False):
        tc = tuple(cel)
        if tc in seen:
            return
        seen.add(tc)
        cands.append({"nombre": nom, "celda": list(cel), "es_hist": es_hist})

    add("HIST_ER_BASE", [any_lv[0], any_lv[1], any_lv[2], 0, 0, 1, 0], True)

    for d_i in (0, 1):
        for ent_i in (0, 1):
            for rth_i in (0, 1):
                for ef_i in (0, 1, 2):
                    for sm_i in (0, 1, 2):
                        add(
                            f"d{d_i}_e{ent_i}_rth{rth_i}_ef{ef_i}_sm{sm_i}",
                            [ef_i, any_lv[1], sm_i, d_i, ent_i, rth_i, 0],
                        )
    return cands


def main() -> None:
    t_ini = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    parcial_path = OUT_DIR / "PARCIAL_TIER2_3_A5.json"
    tab_reg = RG.cargar_tabla_regimenes_causales()
    res: dict[str, Any] = {"fecha": "2026-12-08", "particion": "HOLDOUT-A5 (DESC+REP)", "familias": []}
    ops_frames: list[pd.DataFrame] = []

    def _ckpt(item: dict[str, Any], tier: str) -> None:
        ops_df = item.pop("_ops_df", None)
        if ops_df is not None and len(ops_df):
            ops_df = ops_df.assign(tier=tier)
            ops_frames.append(ops_df)
        item["tier"] = tier
        res["familias"].append(item)
        parcial_path.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")

    print("[1/2] Cargando NQ, ES e YM 2018-01 .. 2026-09 para Tier 2 Cruzados...", flush=True)
    ctx_nq = RT1A.cargar_ctx_m1("NQ", 0.25, DESDE_A5, HASTA_A5)
    ctx_es = RT1A.cargar_ctx_m1("ES", 0.25, DESDE_A5, HASTA_A5)
    ctx_ym = RT1A.cargar_ctx_m1("YM", 1.0, DESDE_A5, HASTA_A5)

    # Tier 2 Cruzados (`u1_cfd`)
    _ckpt(RT1B.evaluar_familia_1b_a5("T2_1_U1_ES_A_NQ_CRUZADO", u1_cfd, ctx_es, "NQ", RT1B._construir_celdas_u1_cfd, tab_reg, cx_ej=ctx_nq), "TIER2")
    _ckpt(RT1B.evaluar_familia_1b_a5("T2_2_U1_NQ_A_ES_CRUZADO", u1_cfd, ctx_nq, "ES", RT1B._construir_celdas_u1_cfd, tab_reg, cx_ej=ctx_es), "TIER2")
    _ckpt(RT1B.evaluar_familia_1b_a5("T2_3_U1_NQ_A_YM_CRUZADO", u1_cfd, ctx_nq, "YM", RT1B._construir_celdas_u1_cfd, tab_reg, cx_ej=ctx_ym), "TIER2")
    del ctx_ym

    # Tier 3 Propios en R
    print("[2/2] Evaluando Tier 3 (Indicadores Propios en R)...", flush=True)
    _ckpt(RT1B.evaluar_familia_1b_a5("T3_1A_DOBLE_RETROCESO_NQ", doble_retroceso, ctx_nq, "NQ", _construir_celdas_doble_retroceso, tab_reg), "TIER3")
    _ckpt(RT1B.evaluar_familia_1b_a5("T3_1B_DOBLE_RETROCESO_ES", doble_retroceso, ctx_es, "ES", _construir_celdas_doble_retroceso, tab_reg), "TIER3")
    _ckpt(RT1B.evaluar_familia_1b_a5("T3_1C_DOBLE_RETROCESO_ES_NQ", doble_retroceso, ctx_es, "NQ", _construir_celdas_doble_retroceso, tab_reg, cx_ej=ctx_nq), "TIER3")
    _ckpt(RT1B.evaluar_familia_1b_a5("T3_2A_SEGUNDO_INTENTO_NQ", segundo_intento, ctx_nq, "NQ", _construir_celdas_segundo_intento, tab_reg), "TIER3")
    _ckpt(RT1B.evaluar_familia_1b_a5("T3_2B_SEGUNDO_INTENTO_ES_NQ", segundo_intento, ctx_es, "NQ", _construir_celdas_segundo_intento, tab_reg, cx_ej=ctx_nq), "TIER3")
    _ckpt(RT1B.evaluar_familia_1b_a5("T3_3_EXPANSION_ZONAS_NQ", expansion_zonas, ctx_nq, "NQ", _construir_celdas_expansion_zonas, tab_reg), "TIER3")
    _ckpt(RT1B.evaluar_familia_1b_a5("T3_4_ESPEJO_REGLA_NQ", espejo_regla, ctx_nq, "NQ", _construir_celdas_espejo_regla, tab_reg), "TIER3")
    del ctx_nq, ctx_es

    (OUT_DIR / "RESULTADOS_TIER2_3_A5.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )
    if ops_frames:
        pd.concat(ops_frames, ignore_index=True).to_csv(OUT_DIR / "OPS_FINALISTAS_TIER2_3_A5.csv.gz", index=False, compression="gzip")
    if parcial_path.exists():
        parcial_path.unlink()

    md = [
        "# Rescate Tier 2 (Cruzados) y Tier 3 (Indicadores Propios en `R`) bajo `HOLDOUT-A5` (`2018-01 .. 2026-09`)",
        "",
        f"Fecha: `2026-12-08` | Script: `tools/rescate_tier2_3_a5.py` | Tiempo total: `{time.perf_counter()-t_ini:.1f}s`",
        "Gobernanza: **0 sesiones `HOLDOUT`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; estándar `R` vs puntos, regímenes causales (`VOL/ESTRES/TASAS/EVENTO`), gestor E-process y pares decorrelacionados intra-familia.",
        "",
        "## Resumen ejecutivo por familia (Tier 2 y Tier 3)",
        "",
        "| Tier | Familia | Vecindad DESC (`<=0,08R`) | Eleg. `18-26`/`22-26` | `p_Simes` REP | Mejor finalista (`n`, neto `R`, `PF_R/pts`, `p_ses`, `q_BH`) | Pares decorr. | Veredicto A5 |",
        "|---|---|---|---:|---:|---|---:|---|",
    ]
    for f in res["familias"]:
        non_hist = [r for r in f["finalistas"] if r["origen_sel"] != "HIST_REF"]
        best = min(
            non_hist,
            key=lambda r: (r["rep_ok_22_26"]["p_ses"] if r["origen_sel"] == "DESC_22_26" else r["rep_ok"]["p_ses"]),
        ) if non_hist else (f["finalistas"][0] if f["finalistas"] else None)
        if best:
            sr = best["rep_ok_22_26"] if best["origen_sel"] == "DESC_22_26" else best["rep_ok"]
            dr = best["diag_r_pts_rep"]
            b_txt = f"`{best['nombre']}` ({best['origen_sel']}): n={sr['n']}, **{sr['neto']:+.3f} R**, PF_R/pts={dr['pf_R']:.2f}/{dr['pf_pts']:.2f}, p={sr['p_ses']:.4f}, q={best['q_bh_lote']:.3f}"
            pasa = (
                best["origen_sel"] != "HIST_REF"
                and sr["n"] >= 15 and sr["neto"] > 0 and sr["bruto"] > 0 and dr["sesgo_puntos_ok"]
                and sr["p_ses"] <= 0.05 and (best["q_bh_lote"] <= 0.15 or f["p_simes_lote"] <= 0.15)
            )
            verd = "**CANDIDATA A HOLDOUT A5**" if pasa else ("PISTA_REGIMEN_DEBIL" if sr["neto"] > 0 and dr["sesgo_puntos_ok"] and sr["p_ses"] <= 0.10 else "DESCARTADA_EN_A5")
        else:
            b_txt, verd = "Sin finalistas", "DESCARTADA_EN_A5"
        md.append(
            f"| {f['tier']} | **{f['nombre']}** | {f['vecindad_desc_ok_pos']}/{f['vecindad_desc_ok_eval']} | "
            f"{f['elegibles_desc_18_26']}/{f['elegibles_desc_22_26']} | {f['p_simes_lote']:.4f} | {b_txt} | "
            f"{len(f['pares_decorrelacionados'])} | {verd} |"
        )

    md.extend(["", "---", "", "## Detalle por familia (`R` vs Puntos, Regímenes, E-Process y Pares Decorrelacionados)", ""])
    for f in res["familias"]:
        md.append(f"### {f['nombre']} ({f['tier']}, `sym={f['sym_ejecucion']}`, `p_Simes={f['p_simes_lote']:.4f}`, `tiempo={f['tiempo_s']}s`)")
        if f["finalistas"]:
            md.append("| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |")
            md.append("|---|---|---|---|---|")
            for r in f["finalistas"]:
                d = r["desc_ok_22_26"] if r["origen_sel"] == "DESC_22_26" else r["desc_ok"]
                rp = r["rep_ok_22_26"] if r["origen_sel"] == "DESC_22_26" else r["rep_ok"]
                dr = r["diag_r_pts_rep"]
                rg = r.get("regimenes") or {}
                ep = r.get("eprocess") or {}
                rg_s = f"`{rg.get('perfil', '-')}`"
                if rg.get("filtro_eje"):
                    rep_f = (rg.get("rep_con_filtro") or {}).get("mean_R", float("nan"))
                    rg_s += f" (exc `{rg['filtro_excluir']}` -> REP `{rep_f:+.3f}`)"
                if ep:
                    rg_s += f" | E-proc `Ret/MDD` {ep['base']['ret_mdd']:.2f}->{ep['gestionada']['ret_mdd']:.2f}"
                md.append(
                    f"| `{r['nombre']}` ({r['origen_sel']}) | "
                    f"n={d['n']}, **{d['neto']:+.3f}** ({d['neto_18_21']:+.3f}/{d['neto_22_26']:+.3f}), lat={r['latencia_desc_ok_1m']:+.3f}/{r['latencia_desc_ok_2m']:+.3f} | "
                    f"n={rp['n']}, **{rp['neto']:+.3f}**, adv={rp['adv']:+.3f}, **p={rp['p_ses']:.4f}**, q={r['q_bh_lote']:.3f}, null={r['p_null_rep_ok']:.3f} | "
                    f"PF={dr['pf_R']:.2f}/{dr['pf_pts']:.2f}, disp={dr['risk_p90_p10']:.1f}x, ok={dr['sesgo_puntos_ok']} | {rg_s} |"
                )
        if f["pares_decorrelacionados"]:
            md.append("")
            md.append(f"Pares decorrelacionados intra-familia en `DESC -> REP` ({f['nombre']}):")
            for pr in f["pares_decorrelacionados"][:5]:
                md.append(
                    f"- `{pr['var_a']}` + `{pr['var_b']}`: `corr={pr['corr_desc']:+.2f}->{pr['corr_rep']:+.2f}`, "
                    f"`Sh combo={pr['sh_combo_desc']:.2f}->{pr['sh_combo_rep']:.2f}`, veredicto=`{pr['veredicto']}`"
                )
        md.append("")

    md_path = OUT_DIR / "INFORME_TIER2_3_A5.md"
    md_path.write_text("\n".join(md), encoding="utf-8")
    print(f"\nOK -> {md_path}")


if __name__ == "__main__":
    main()
