#!/usr/bin/env python3
"""Campaña COBERTURA_COLA_IBS_20261214: IBS U20 en 6 ETFs no-equity + sizing dinámico VIX causal sobre IBS_11ETF."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
if str(REPO / "tools") not in sys.path:
    sys.path.insert(0, str(REPO / "tools"))

import registro_global as RG  # noqa: E402
from edgelab.research import diagnostico_grilla as DG  # noqa: E402
from edgelab.sdk.cartera import correlacion_cola_izquierda  # noqa: E402
from edgelab.sdk.datos import cargar_vix_dtb3_causal, vix_dtb3_previo_para_fechas  # noqa: E402
from edgelab.sdk.stats import bh_fdr, bloques_contiguos, bootstrap_p_mensual, mdd_acumulado, sharpe_ic90_bloques  # noqa: E402
from tools.evaluar_ibs_global_sectores_20261214 import (  # noqa: E402
    _cargar_etf_bloque,
    _dias_entre,
    _eval_ibs_u20_sectores_11etf,
    _resumir_prueba,
)

CAMPANA_DIR = REPO / "docs" / "research" / "cobertura_cola_y_ibs_no_equity_20261214"
PREREG = CAMPANA_DIR / "PREREGISTRO.md"
ETFS_NO_EQ_6 = ("IEF", "TLT", "LQD", "HYG", "GLD", "DBC")


def _eval_ibs_bonos_oro_6etf(vdf: pd.DataFrame, bloque: str, b_plac: int = 400, seed: int = 20261214) -> dict[str, Any]:
    """Prueba 1: IBS <= 0.20 -> primer cierre > 0.50 en IEF, TLT, LQD, HYG, GLD, DBC (K66 + 2/5 bps)."""
    ops: list[dict[str, Any]] = []
    pool_no_ibs: list[float] = []
    series_act: dict[str, pd.Series] = {}
    series_adv: dict[str, pd.Series] = {}
    por_act: dict[str, dict[str, Any]] = {}
    ibs_tope = 5

    for sym in ETFS_NO_EQ_6:
        s = _cargar_etf_bloque(sym, vdf, (bloque,))
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        h, l, c = s["h"].to_numpy(float), s["l"].to_numpy(float), s["c"].to_numpy(float)
        atr, rf = s["atr"].to_numpy(float), s["rf"].to_numpy(float)
        ibs = np.where((h - l) > 0, (c - l) / (h - l), np.nan)
        ms = sorted({int(fe[i] // 100) for i in range(len(fe)) if np.isfinite(atr[i]) and atr[i] > 0})

        act_ops = []
        d = 0
        while d < len(fe) - 1:
            if np.isfinite(ibs[d]) and ibs[d] <= 0.20 and np.isfinite(atr[d]) and atr[d] > 0:
                e = next(
                    (j for j in range(d + 1, min(d + ibs_tope, len(fe) - 1) + 1) if np.isfinite(ibs[j]) and ibs[j] > 0.50),
                    min(d + ibs_tope, len(fe) - 1),
                )
                if e > d and bid[e] == bid[d] and np.isfinite(c[d]) and np.isfinite(c[e]):
                    k_cal = max(_dias_entre(int(fe[d]), int(fe[e])), 1)
                    rf_r = (rf[d] * k_cal / 365.0) * c[d] / atr[d]
                    rb = (c[e] - c[d]) / atr[d]
                    rn = rb - rf_r - (0.0002 * c[d]) / atr[d]
                    ra = rb - rf_r - (0.0005 * c[d]) / atr[d]
                    rec = {"act": sym, "entrada": int(fe[d]), "mes": int(fe[d] // 100), "R_bruto": rb, "R": rn, "R_adv": ra}
                    ops.append(rec)
                    act_ops.append(rec)
                    d = e + 1
                    continue
            if np.isfinite(ibs[d]) and ibs[d] > 0.20 and d + 2 < len(fe) and bid[d + 2] == bid[d] and np.isfinite(atr[d]) and atr[d] > 0:
                k_cal = max(_dias_entre(int(fe[d]), int(fe[d + 2])), 1)
                rf_r = (rf[d] * k_cal / 365.0) * c[d] / atr[d]
                pool_no_ibs.append((c[d + 2] - c[d]) / atr[d] - rf_r - (0.0002 * c[d]) / atr[d])
            d += 1

        df_a = pd.DataFrame(act_ops)
        s_a = df_a.groupby("mes")["R"].sum().reindex(ms).fillna(0.0) if len(df_a) else pd.Series(0.0, index=ms)
        s_aa = df_a.groupby("mes")["R_adv"].sum().reindex(ms).fillna(0.0) if len(df_a) else pd.Series(0.0, index=ms)
        series_act[sym] = s_a
        series_adv[sym] = s_aa
        sh_a, _ = sharpe_ic90_bloques(s_a.to_numpy(float), seed=seed)
        por_act[sym] = {
            "n": int(len(df_a)),
            "r_neto": round(float(df_a["R"].mean()) if len(df_a) else 0.0, 4),
            "r_adv": round(float(df_a["R_adv"].mean()) if len(df_a) else 0.0, 4),
            "sh": round(float(sh_a), 2),
        }

    df_ops = pd.DataFrame(ops)
    s_can = pd.concat(series_act.values(), axis=1).fillna(0.0).mean(axis=1).sort_index()
    s_can_adv = pd.concat(series_adv.values(), axis=1).fillna(0.0).mean(axis=1).sort_index()

    rng = np.random.default_rng(seed + 501)
    p_plac, plac_med = 1.0, 0.0
    if len(pool_no_ibs) >= len(df_ops) >= 20:
        arr_p = np.asarray(pool_no_ibs, dtype=np.float64)
        obs = float(df_ops["R"].mean())
        sims = np.array([rng.choice(arr_p, size=len(df_ops), replace=True).mean() for _ in range(b_plac)])
        plac_med = float(sims.mean())
        p_plac = float((np.sum(sims >= obs) + 1) / (b_plac + 1))

    return _resumir_prueba("IBS_U20_BONOS_ORO_6ETF", df_ops, s_can, s_can_adv, p_plac, plac_med, por_act, seed=seed)


def _eval_ibs11_vix_sizing(vdf: pd.DataFrame, base_res: dict[str, Any], b_plac: int = 400, seed: int = 20261214) -> dict[str, Any]:
    """Prueba 2: Escalar IBS_11ETF a 0.5x cuando VIX cierre previo > 1.15 * SMA20 previo (vs 1.0x base)."""
    df_ops = base_res["df_ops"].copy()
    fechas_in = df_ops["entrada"].to_numpy(np.int64)
    vc, sma20, _, _ = vix_dtb3_previo_para_fechas(fechas_in, vdf)
    stress = np.isfinite(vc) & np.isfinite(sma20) & (sma20 > 0) & (vc > 1.15 * sma20)
    scales = np.where(stress, 0.5, 1.0)
    frac_stress = float(stress.mean())
    mean_scale = float(scales.mean())

    df_ops["R_scaled"] = df_ops["R"] * scales
    df_ops["R_adv_scaled"] = df_ops["R_adv"] * scales
    df_ops["R_exceso"] = df_ops["R_scaled"] - mean_scale * df_ops["R"]

    meses_ord = sorted(int(m) for m in base_res["serie"].index)
    n_act = 11.0
    m_base = df_ops.groupby("mes")["R"].sum().reindex(meses_ord).fillna(0.0) / n_act
    m_scaled = df_ops.groupby("mes")["R_scaled"].sum().reindex(meses_ord).fillna(0.0) / n_act
    m_adv_sc = df_ops.groupby("mes")["R_adv_scaled"].sum().reindex(meses_ord).fillna(0.0) / n_act
    m_exc = m_scaled - mean_scale * m_base

    sh_base, _ = sharpe_ic90_bloques(m_base.to_numpy(float), seed=seed)
    sh_sc, ic_sc = sharpe_ic90_bloques(m_scaled.to_numpy(float), seed=seed)
    sh_adv_sc, _ = sharpe_ic90_bloques(m_adv_sc.to_numpy(float), seed=seed)
    mdd_base = mdd_acumulado(m_base.to_numpy(float))
    mdd_sc = mdd_acumulado(m_scaled.to_numpy(float))
    ret_mdd_base = float(m_base.sum() / max(mdd_base, 1e-6))
    ret_mdd_sc = float(m_scaled.sum() / max(mdd_sc, 1e-6))
    delta_sh_obs = float(sh_sc - sh_base)

    # Boot sobre exceso neto respecto a exposición constante equivalente (timing real)
    p_boot_exc = bootstrap_p_mensual(m_exc.to_numpy(float), reps=5000, seed=seed)

    # Placebo B=400: permutar qué días reciben escala 0.5x manteniendo la misma proporción
    rng = np.random.default_rng(seed + 707)
    r_arr = df_ops["R"].to_numpy(float)
    mes_arr = df_ops["mes"].to_numpy(np.int64)
    mes_pos = {m: i for i, m in enumerate(meses_ord)}
    op_m = np.array([mes_pos[int(m)] for m in mes_arr], dtype=np.int64)
    n_m = len(meses_ord)
    delta_sh_sims = np.empty(b_plac, dtype=float)
    for b in range(b_plac):
        sc_p = rng.permutation(scales)
        m_p = np.bincount(op_m, weights=r_arr * sc_p, minlength=n_m) / n_act
        sd_p = m_p.std(ddof=1) if n_m > 1 else 0.0
        sh_p = float(m_p.mean() / sd_p * np.sqrt(12.0)) if sd_p > 0 else 0.0
        delta_sh_sims[b] = sh_p - sh_base

    p_plac = float((np.sum(delta_sh_sims >= delta_sh_obs) + 1) / (b_plac + 1))

    df_ep = df_ops[["mes"]].copy()
    df_ep["mes"] = df_ep["mes"].astype(str)
    df_ep["R"] = df_ops["R_scaled"]
    ep = DG.episodios(df_ep, valor="R", mes="mes", k=3)
    frec = DG.frecuencia(df_ep, meses_totales=max(n_m, 1))

    return {
        "nombre": "IBS11_VIX_REGIMEN_SIZING",
        "n_ops": int(len(df_ops)),
        "meses": n_m,
        "ops_mes": round(float(len(df_ops) / max(n_m, 1)), 2),
        "pct_ops_escaladas_05x": round(frac_stress * 100.0, 2),
        "escala_media": round(mean_scale, 4),
        "r_neto_op": round(float(df_ops["R_scaled"].mean()), 4),
        "r_adv_op": round(float(df_ops["R_adv_scaled"].mean()), 4),
        "r_exceso_timing_op": round(float(df_ops["R_exceso"].mean()), 4),
        "sharpe_base": round(float(sh_base), 3),
        "sharpe": round(float(sh_sc), 3),
        "ic90": [round(float(x), 3) for x in ic_sc],
        "sharpe_adv": round(float(sh_adv_sc), 3),
        "delta_sharpe": round(delta_sh_obs, 4),
        "mdd_base_R": round(float(mdd_base), 2),
        "mdd_R": round(float(mdd_sc), 2),
        "ret_mdd_base": round(ret_mdd_base, 2),
        "ret_mdd_scaled": round(ret_mdd_sc, 2),
        "p_boot": round(float(p_boot_exc), 4),
        "p_plac": round(float(p_plac), 4),
        "plac_delta_sh_med": round(float(delta_sh_sims.mean()), 4),
        "frecuencia": frec["linea"],
        "episodios": ep["linea"],
        "serie": m_scaled,
    }


def main() -> None:
    t0 = time.perf_counter()
    RG.exigir_contada(PREREG)
    vdf = cargar_vix_dtb3_causal()

    ibs11_desc = _eval_ibs_u20_sectores_11etf(vdf, "DESC", b_plac=20, seed=20261214, retornar_ops=True)
    p1 = _eval_ibs_bonos_oro_6etf(vdf, "DESC")
    p2 = _eval_ibs11_vix_sizing(vdf, ibs11_desc)

    pruebas = [p1, p2]
    bh_pass, bh_q = bh_fdr([p["p_boot"] for p in pruebas], q=0.10)

    # Correlación y cola izquierda frente a IBS_11ETF base en DESC
    s_11 = ibs11_desc["serie"]
    com1 = p1["serie"].index.intersection(s_11.index)
    p1["corr_m_ibs11"] = round(float(p1["serie"].reindex(com1).corr(s_11.reindex(com1))), 4) if len(com1) >= 12 else None
    p1["corr_cola20_ibs11"] = round(float(correlacion_cola_izquierda(p1["serie"].reindex(com1), s_11.reindex(com1), 0.20)), 4) if len(com1) >= 15 else None

    res_rep = []
    for i, p in enumerate(pruebas):
        p["bh_pass"] = bool(bh_pass[i])
        p["bh_q"] = round(float(bh_q[i]), 4)
        if p["bh_pass"] and p["p_plac"] < 0.05:
            if p["nombre"] == "IBS_U20_BONOS_ORO_6ETF":
                rep = _eval_ibs_bonos_oro_6etf(vdf, "REP")
                com_r = rep["serie"].index
                s11_rep = _eval_ibs_u20_sectores_11etf(vdf, "REP", b_plac=10, seed=20261214)
                rep["corr_m_ibs11"] = round(float(rep["serie"].corr(s11_rep["serie"].reindex(com_r).fillna(0.0))), 4)
                rep["corr_cola20_ibs11"] = round(float(correlacion_cola_izquierda(rep["serie"], s11_rep["serie"].reindex(com_r).fillna(0.0), 0.20)), 4)
                p["veredicto"] = "NOMINADA_Y_REPLICADA" if (rep["sharpe"] > 0 and rep["r_adv_op"] > 0 and rep["p_plac"] < 0.10) else "NOMINADA_DESC_FALLO_REP"
            else:
                ibs11_rep = _eval_ibs_u20_sectores_11etf(vdf, "REP", b_plac=10, seed=20261214, retornar_ops=True)
                rep = _eval_ibs11_vix_sizing(vdf, ibs11_rep)
                p["veredicto"] = "NOMINADA_Y_REPLICADA" if (rep["delta_sharpe"] > 0 and rep["p_plac"] < 0.10) else "NOMINADA_DESC_FALLO_REP"
            res_rep.append({k: v for k, v in rep.items() if k != "serie"})
        else:
            p["veredicto"] = "DESCARTADA_EN_DESC"

    res_desc_json = [{k: v for k, v in p.items() if k != "serie"} for p in pruebas]
    resumen = {
        "campana": "cobertura_cola_y_ibs_no_equity_20261214",
        "familia": "COBERTURA_COLA_IBS_20261214",
        "duracion_s": round(time.perf_counter() - t0, 2),
        "desc": res_desc_json,
        "rep_condicional": res_rep,
        "holdout_leido": False,
    }
    (CAMPANA_DIR / "RESUMEN.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")

    rep_txt = (
        "\n## Lectura única congelada en `REP` (A5)\n\n"
        + "\n".join(f"- `{r['nombre']}`: Sh `{r['sharpe']:+.3f}` (adv `{r['sharpe_adv']:+.3f}`), `p_boot = {r['p_boot']:.4f}`, `p_plac = {r['p_plac']:.4f}`" for r in res_rep)
        if res_rep
        else "\n## Lectura en `REP`\n\nNo se abrió `REP` porque ninguna hipótesis superó simultáneamente `BH q <= 0,10` y `p_plac < 0,05` en `DESC`.\n"
    )
    md = (
        "# Resultado: `cobertura_cola_y_ibs_no_equity_20261214` (`COBERTURA_COLA_IBS_20261214`)\n\n"
        "- **Alcance:** Evaluación en `DESC` (+ `REP` condicional) de cobertura de cola izquierda para el pilar IBS (`HOLDOUT` y `TERMINAL` sellados).\n"
        f"- **Frecuencia:** {p1['frecuencia']} (`IBS_U20_BONOS_ORO_6ETF`).\n"
        "- **Lectura en dos preguntas:**\n"
        f"  1. `IBS_U20_BONOS_ORO_6ETF` (K66 + `2/5 bps`): `{p1['n_ops']}` ops (`{p1['ops_mes']}/m`, `{p1['activos_pos']}/{p1['n_activos']}+`), `R neto = {p1['r_neto_op']:+.4f}` (`adv = {p1['r_adv_op']:+.4f}`), `Sh = {p1['sharpe']:+.3f}` (`IC90 {p1['ic90']}`), `p_boot = {p1['p_boot']:.4f}`, `q_BH = {p1['bh_q']:.4f}`, `p_plac = {p1['p_plac']:.4f}`, corr M / cola20% vs `IBS_11ETF = {p1['corr_m_ibs11']} / {p1['corr_cola20_ibs11']}` -> **{p1['veredicto']}**.\n"
        f"  2. `IBS11_VIX_REGIMEN_SIZING` (`VIX > 1,15*SMA20 -> 0,5x`, `{p2['pct_ops_escaladas_05x']}%` ops): `Sh {p2['sharpe_base']:+.3f} -> {p2['sharpe']:+.3f}` (`ΔSh = {p2['delta_sharpe']:+.4f}`), `MDD {p2['mdd_base_R']} -> {p2['mdd_R']} R` (`Ret/MDD {p2['ret_mdd_base']} -> {p2['ret_mdd_scaled']}`), exceso sobre exposición constante `p_boot = {p2['p_boot']:.4f}`, `q_BH = {p2['bh_q']:.4f}`, `p_plac = {p2['p_plac']:.4f}` -> **{p2['veredicto']}**.\n"
        "- **Episodios:** ver líneas abajo.\n"
        f"{rep_txt}\n"
        "## Episodios (`DESC`)\n\n"
        f"- `IBS_U20_BONOS_ORO_6ETF` — {p1['episodios']}\n"
        f"- `IBS11_VIX_REGIMEN_SIZING` — {p2['episodios']}\n"
    )
    (CAMPANA_DIR / "RESULTADO.md").write_text(md, encoding="utf-8")
    print(json.dumps({"ok": True, "v1": p1["veredicto"], "sh1": p1["sharpe"], "v2": p2["veredicto"], "dsh2": p2["delta_sharpe"], "n_rep": len(res_rep)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
