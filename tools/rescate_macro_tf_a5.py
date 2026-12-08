#!/usr/bin/env python3
"""Re-corrida con enfoque más macro (`M5` y `M15`) bajo `HOLDOUT-A5` (`2018-01 .. 2026-09`).

Evalúa familias que en `M1` sufrieron fricción relativa (`fric/R > 0,08`) o micro-ruido intrabarra:
  1. MAC_1A / 1B : `tori_trend_toque3` (`NQ` M5 y M15)
  2. MAC_2A / 2B : `zonas_gaps` (`NQ` M5 y M15, `usar_fast_m1` desactivado para conservar `tstart` M1)
  3. MAC_3       : `cvgap2` cruzado (`NQ -> ES` M5)
  4. MAC_4A / 4B : `doble_retroceso` (`NQ` M5 y M15)
  5. MAC_5       : `confluencia_cvgap_racimos` (`NQ` M5)
  6. MAC_6A / 6B : `espejo_regla` (`NQ` M5 y M15)
  7. MAC_7       : `segundo_intento` (`NQ` M5)

Agrega M1 NT8 causalmente dentro de cada sesión CME en velas `tf_min` (`5m` o `15m`) conservando los 4 ticks
conservadores de cada vela M1 constituyente (`tpx` / `tstart`) para resolución exacta de ambigüedad SL/TP.
Cero sesiones `HOLDOUT A5`, `EMBARGO` ni `TERMINAL >= 2026-10-01`.

Salidas:
  - docs/research/rescate_macro_tf_a5_20261208/INFORME_MACRO_TF_A5.md
  - docs/research/rescate_macro_tf_a5_20261208/RESULTADOS_MACRO_TF_A5.json
  - docs/research/rescate_macro_tf_a5_20261208/OPS_FINALISTAS_MACRO_TF_A5.csv.gz
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.research import (  # noqa: E402
    confluencia_cvgap_racimos,
    cvgap2,
    doble_retroceso,
    espejo_regla,
    regimen_meseta as RG,
    segundo_intento,
    tori_trend_toque3,
    zonas_gaps,
)
from tools import rescate_tier1a_a5 as RT1A  # noqa: E402
from tools import rescate_tier1b_a5 as RT1B  # noqa: E402
from tools import rescate_tier2_3_a5 as RT23  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "rescate_macro_tf_a5_20261208"
DATA_M1 = ROOT / "data" / "m1nt8"
DESDE_A5 = 20180102
DESDE_ZGAP = 20200102
HASTA_A5 = 20260930


def cargar_ctx_macro(sym: str, tick: float, tf_min: int, d0: int = DESDE_A5, d1: int = HASTA_A5) -> dict[str, Any]:
    """Construye contexto de velas `tf_min` minutos desde M1 NT8 conservando secuencia intrabarra M1."""
    if int(d1) >= holdout.HOLDOUT_PRIMERA_SESION_INT:
        raise ValueError(f"d1={d1} toca TERMINAL >= {holdout.HOLDOUT_PRIMERA_SESION}")
    if int(tf_min) not in (5, 15, 30, 60):
        raise ValueError(f"tf_min no soportado: {tf_min}")

    pq_path = DATA_M1 / f"{sym}_M1_nonadj_utc.parquet"
    if not pq_path.exists():
        raise FileNotFoundError(f"Falta {pq_path}")
    D = pq.read_table(pq_path).to_pandas()
    t0 = (D.index.to_numpy() if "datetime" not in D else D["datetime"].to_numpy()).astype("datetime64[ns]").astype(np.int64)
    ok = t0 < holdout.HOLDOUT_APERTURA_UTC_NS
    D, t0 = D[ok], t0[ok]

    ny = pd.to_datetime(t0).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    td = (ny + pd.Timedelta(hours=6)).strftime("%Y%m%d").astype(np.int64).to_numpy()
    wk = pd.to_datetime(td.astype(str), format="%Y%m%d").dayofweek.to_numpy() < 5
    rng_ok = wk & (td >= int(d0)) & (td <= int(d1))
    D, t0, td = D[rng_ok], t0[rng_ok], td[rng_ok]

    t0_s = (t0 // 1_000_000_000).astype(np.int64)
    step = int(tf_min) * 60
    bin_s = (t0_s // step) * step

    o_1 = D["open"].to_numpy(dtype=float)
    h_1 = D["high"].to_numpy(dtype=float)
    l_1 = D["low"].to_numpy(dtype=float)
    c_1 = D["close"].to_numpy(dtype=float)
    v_1 = D["volume"].to_numpy(dtype=float)

    ord_idx = np.argsort(t0_s, kind="mergesort")
    t0_s, bin_s, td = t0_s[ord_idx], bin_s[ord_idx], td[ord_idx]
    o_1, h_1, l_1, c_1, v_1 = o_1[ord_idx], h_1[ord_idx], l_1[ord_idx], c_1[ord_idx], v_1[ord_idx]

    df_m1 = pd.DataFrame({"ses": td, "bin_s": bin_s, "o": o_1, "h": h_1, "l": l_1, "c": c_1, "v": v_1})
    grp = df_m1.groupby(["ses", "bin_s"], sort=True)
    M = grp.agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), v=("v", "sum"), n_m1=("o", "count")).reset_index()
    M["t"] = (M["bin_s"] + step).astype(np.int64)
    M = M.sort_values("t", kind="mergesort").reset_index(drop=True)

    # Mapeo de cada vela M1 a su barra macro correspondiente (solo 4 ticks por M1)
    m_keys = pd.MultiIndex.from_arrays([M["ses"], M["bin_s"]])
    m1_keys = pd.MultiIndex.from_arrays([td, bin_s])
    m_idx = m_keys.get_indexer(m1_keys).astype(np.int64)

    sube = c_1 >= o_1
    p1 = np.where(sube, l_1, h_1)
    p2 = np.where(sube, h_1, l_1)
    tpx = np.round(np.column_stack([o_1, p1, p2, c_1]).ravel() / float(tick)) * float(tick)
    vv = np.repeat(v_1 / 4.0, 4)
    t_m1_idx = np.repeat(m_idx, 4)

    n_barras = len(M)
    cnt_ticks = M["n_m1"].to_numpy(dtype=np.int64) * 4
    tstart = np.concatenate([np.array([0], dtype=np.int64), np.cumsum(cnt_ticks, dtype=np.int64)])

    # Perfil de volumen por barra macro (compatible con `u1_indaga` y `segundo_intento`)
    vp_df = pd.DataFrame({"m": t_m1_idx, "p": tpx, "v": vv}).groupby(["m", "p"], sort=True)["v"].sum().reset_index()
    vp_m = vp_df["m"].to_numpy(dtype=np.int64)
    vp_start = np.searchsorted(vp_m, np.arange(n_barras + 1, dtype=np.int64))

    return {
        "m1_sintetico": True,
        "tf_min": int(tf_min),
        "t": M["t"].to_numpy(dtype=np.int64),
        "o": M["o"].to_numpy(dtype=float),
        "h": M["h"].to_numpy(dtype=float),
        "l": M["l"].to_numpy(dtype=float),
        "c": M["c"].to_numpy(dtype=float),
        "v": M["v"].to_numpy(dtype=float),
        "ses": M["ses"].to_numpy(dtype=np.int64),
        "seg": np.zeros(n_barras, dtype=np.int64),
        "vp_px": vp_df["p"].to_numpy(dtype=float),
        "vp_vol": vp_df["v"].to_numpy(dtype=float),
        "vp_start": vp_start.astype(np.int64),
        "tpx": tpx.astype(float),
        "tstart": tstart.astype(np.int64),
        "tick": float(tick),
        "ticks_por_barra": None,
    }


def main() -> None:
    t_ini = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    parcial_path = OUT_DIR / "PARCIAL_MACRO_TF_A5.json"
    tab_reg = RG.cargar_tabla_regimenes_causales()
    res: dict[str, Any] = {"fecha": "2026-12-08", "particion": "HOLDOUT-A5 (DESC+REP)", "familias": []}
    ops_frames: list[pd.DataFrame] = []

    def _ckpt(item: dict[str, Any], tf_lbl: str) -> None:
        ops_df = item.pop("_ops_df", None)
        if ops_df is not None and len(ops_df):
            ops_frames.append(ops_df.assign(tf=tf_lbl))
        item["tf"] = tf_lbl
        res["familias"].append(item)
        parcial_path.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")

    print("[1/2] Cargando NQ y ES en M5 (2018-01 .. 2026-09)...", flush=True)
    ctx_nq_m5 = cargar_ctx_macro("NQ", 0.25, 5, DESDE_A5, HASTA_A5)
    ctx_es_m5 = cargar_ctx_macro("ES", 0.25, 5, DESDE_A5, HASTA_A5)

    _ckpt(RT1B.evaluar_familia_1b_a5("MAC_1A_TORI_NQ_M5", tori_trend_toque3, ctx_nq_m5, "NQ", RT1A._construir_celdas_tori, tab_reg), "M5")
    _ckpt(RT1B.evaluar_familia_1b_a5("MAC_2A_ZGAP_NQ_M5", zonas_gaps, ctx_nq_m5, "NQ", RT1A._construir_celdas_zgap, tab_reg), "M5")
    _ckpt(RT1B.evaluar_familia_1b_a5("MAC_3_CVGAP2_NQ_A_ES_M5", cvgap2, ctx_nq_m5, "ES", RT1A._construir_celdas_cvgap2, tab_reg, cx_ej=ctx_es_m5), "M5")
    _ckpt(RT1B.evaluar_familia_1b_a5("MAC_4A_DOBLE_RETRO_NQ_M5", doble_retroceso, ctx_nq_m5, "NQ", RT23._construir_celdas_doble_retroceso, tab_reg), "M5")
    _ckpt(RT1B.evaluar_familia_1b_a5("MAC_5_CONF_CVR_NQ_M5", confluencia_cvgap_racimos, ctx_nq_m5, "NQ", RT1B._construir_celdas_conf_cvr, tab_reg), "M5")
    _ckpt(RT1B.evaluar_familia_1b_a5("MAC_6A_ESPEJO_REGLA_NQ_M5", espejo_regla, ctx_nq_m5, "NQ", RT23._construir_celdas_espejo_regla, tab_reg), "M5")
    _ckpt(RT1B.evaluar_familia_1b_a5("MAC_7_SEGUNDO_INTENTO_NQ_M5", segundo_intento, ctx_nq_m5, "NQ", RT23._construir_celdas_segundo_intento, tab_reg), "M5")
    del ctx_nq_m5, ctx_es_m5

    print("[2/2] Cargando NQ en M15 (2018-01 .. 2026-09)...", flush=True)
    ctx_nq_m15 = cargar_ctx_macro("NQ", 0.25, 15, DESDE_A5, HASTA_A5)
    _ckpt(RT1B.evaluar_familia_1b_a5("MAC_1B_TORI_NQ_M15", tori_trend_toque3, ctx_nq_m15, "NQ", RT1A._construir_celdas_tori, tab_reg), "M15")
    _ckpt(RT1B.evaluar_familia_1b_a5("MAC_2B_ZGAP_NQ_M15", zonas_gaps, ctx_nq_m15, "NQ", RT1A._construir_celdas_zgap, tab_reg), "M15")
    _ckpt(RT1B.evaluar_familia_1b_a5("MAC_4B_DOBLE_RETRO_NQ_M15", doble_retroceso, ctx_nq_m15, "NQ", RT23._construir_celdas_doble_retroceso, tab_reg), "M15")
    _ckpt(RT1B.evaluar_familia_1b_a5("MAC_6B_ESPEJO_REGLA_NQ_M15", espejo_regla, ctx_nq_m15, "NQ", RT23._construir_celdas_espejo_regla, tab_reg), "M15")
    del ctx_nq_m15

    (OUT_DIR / "RESULTADOS_MACRO_TF_A5.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )
    if ops_frames:
        pd.concat(ops_frames, ignore_index=True).to_csv(OUT_DIR / "OPS_FINALISTAS_MACRO_TF_A5.csv.gz", index=False, compression="gzip")
    if parcial_path.exists():
        parcial_path.unlink()

    md = [
        "# Re-corrida con Enfoque Macro (`M5` y `M15`) bajo `HOLDOUT-A5` (`2018-01 .. 2026-09`)",
        "",
        f"Fecha: `2026-12-08` | Script: `tools/rescate_macro_tf_a5.py` | Tiempo total: `{time.perf_counter()-t_ini:.1f}s`",
        "Gobernanza: **0 sesiones `HOLDOUT`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; estándar `R` vs puntos, regímenes causales, E-process y pares decorrelacionados intra-familia.",
        "",
        "| TF | Familia | Vecindad DESC (`<=0,08R`) | Eleg. `18-26`/`22-26` | `p_Simes` REP | Mejor finalista (`n`, neto `R`, `PF_R/pts`, `p_ses`, `q_BH`) | Pares decorr. | Veredicto A5 |",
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
            f"| {f['tf']} | **{f['nombre']}** | {f['vecindad_desc_ok_pos']}/{f['vecindad_desc_ok_eval']} | "
            f"{f['elegibles_desc_18_26']}/{f['elegibles_desc_22_26']} | {f['p_simes_lote']:.4f} | {b_txt} | "
            f"{len(f['pares_decorrelacionados'])} | {verd} |"
        )

    md.extend(["", "---", "", "## Detalle por familia (`R` vs Puntos, Regímenes, E-Process y Pares Decorrelacionados)", ""])
    for f in res["familias"]:
        md.append(f"### {f['nombre']} (`{f['tf']}`, `sym={f['sym_ejecucion']}`, `p_Simes={f['p_simes_lote']:.4f}`, `tiempo={f['tiempo_s']}s`)")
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

    md_path = OUT_DIR / "INFORME_MACRO_TF_A5.md"
    md_path.write_text("\n".join(md), encoding="utf-8")
    print(f"\nOK -> {md_path}")


if __name__ == "__main__":
    main()
