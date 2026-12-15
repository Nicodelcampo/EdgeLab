#!/usr/bin/env python3
"""Campaña CRIPTO_MN_BAJA_ROTACION_20261214: 3 factores 4H/1D dollar-neutral con banda muerta de ranking (top-6 / hold<=12)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
if str(REPO / "tools") not in sys.path:
    sys.path.insert(0, str(REPO / "tools"))

import registro_global as RG  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.research.diagnostico_grilla import episodios, frecuencia  # noqa: E402
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, mdd_acumulado, sharpe_ic90_bloques  # noqa: E402
from tools.evaluar_cripto_mn_4h1d_20261214 import cargar_paneles_diarios  # noqa: E402

CAMPANA_DIR = REPO / "docs" / "research" / "cripto_mn_baja_rotacion_20261214"
PREREG = CAMPANA_DIR / "PREREGISTRO.md"
COMBO_PATH = REPO / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"
FACTORES = ("XS_TAKER_FLOW_7D_DB", "XS_MOM_14D_SKIP24H_DB", "XS_LOW_DOWNSIDE_VOL_20D_DB")


def construir_senales_y_universo(pan: dict[str, pd.DataFrame], fallback_delist: float | None = None) -> dict[str, object]:
    """Construye retornos realizados 24h (con fallback causal) y señales (<= D-1 20:00 UTC)."""
    op, cl, qv, tq = pan["open"], pan["close"], pan["qvol"], pan["taker_qvol"]
    ret_fwd = op.shift(-1) / op - 1.0
    ret_fwd = ret_fwd.where((op > 0.0) & (op.shift(-1) > 0.0) & (ret_fwd > -0.95) & (ret_fwd < 5.0))
    ret_intra = (cl / op - 1.0).where((op > 0.0) & (cl > 0.0), -0.50)
    ret_alt = ret_intra if fallback_delist is None else float(fallback_delist)
    ret_realizado = ret_fwd.where(ret_fwd.notna(), ret_alt)
    open_valido = (op > 0.0) & op.notna()

    ret_cl = cl / cl.shift(1) - 1.0
    vol20 = ret_cl.shift(1).rolling(20, min_periods=15).std()
    qvol_30d = qv.shift(1).rolling(30, min_periods=25).sum()

    # 1) Taker flow acumulado 7d causal
    qv_7 = qv.shift(1).rolling(7, min_periods=5).sum()
    tq_7 = tq.shift(1).rolling(7, min_periods=5).sum()
    flow_7d = 2.0 * (tq_7 / qv_7.replace(0.0, np.nan)) - 1.0

    # 2) Momentum 14d con skip 24h ajustado por volatilidad
    mom_14d = ((cl.shift(2) / cl.shift(15)) - 1.0) / vol20.where(vol20 > 1e-6)

    # 3) Baja volatilidad bajista 20d (negativo de downside semi-deviation para rankear mejor los estables)
    neg_ret = ret_cl.clip(upper=0.0)
    downside_vol_20 = np.sqrt((neg_ret ** 2).shift(1).rolling(20, min_periods=15).mean())
    low_downside = -downside_vol_20.where(downside_vol_20 > 1e-6)

    fechas_str = [d.strftime("%Y%m%d") for d in op.index]
    bloques = np.array([a5_bloque(f) for f in fechas_str], dtype=object)

    return {
        "fechas": op.index,
        "bloques": bloques,
        "ret_fwd": ret_realizado,
        "open_valido": open_valido,
        "qvol_30d": qvol_30d,
        "senales": {
            "XS_TAKER_FLOW_7D_DB": flow_7d,
            "XS_MOM_14D_SKIP24H_DB": mom_14d,
            "XS_LOW_DOWNSIDE_VOL_20D_DB": low_downside,
        },
    }


def _rebalancear_con_banda(
    cand: np.ndarray,
    s_val: np.ndarray,
    longs_prev: list[int],
    shorts_prev: list[int],
    k_patas: int,
    banda: int,
) -> tuple[list[int], list[int]]:
    """Selecciona top-k largos y bottom-k cortos reteniendo posiciones previas dentro de `banda`."""
    ord_desc = np.argsort(-s_val, kind="mergesort")
    ranked_desc = cand[ord_desc]
    n_c = len(ranked_desc)
    rank_desc_map = {int(sym): pos for pos, sym in enumerate(ranked_desc)}
    rank_asc_map = {int(sym): (n_c - 1 - pos) for pos, sym in enumerate(ranked_desc)}

    l_keep = [sym for sym in longs_prev if sym in rank_desc_map and rank_desc_map[sym] < banda][:k_patas]
    l_set = set(l_keep)
    s_keep = [
        sym
        for sym in shorts_prev
        if sym in rank_asc_map and rank_asc_map[sym] < banda and sym not in l_set
    ][:k_patas]

    l_new = list(l_keep)
    ocupados = set(l_new) | set(s_keep)
    for sym in ranked_desc:
        if len(l_new) >= k_patas:
            break
        si = int(sym)
        if si not in ocupados:
            l_new.append(si)
            ocupados.add(si)

    s_new = list(s_keep)
    ocupados = set(l_new) | set(s_new)
    for sym in ranked_desc[::-1]:
        if len(s_new) >= k_patas:
            break
        si = int(sym)
        if si not in ocupados:
            s_new.append(si)
            ocupados.add(si)

    return l_new, s_new


def evaluar_bloque_factor(
    datos: dict[str, object],
    nombre_factor: str,
    bloque: str,
    top_n_univ: int = 30,
    k_patas: int = 6,
    banda: int = 12,
    b_plac: int = 400,
    seed: int = 20261214,
    retornar_mensual: bool = False,
    permitir_holdout: bool = False,
    retornar_pesos: bool = False,
    retornar_diario: bool = False,
) -> dict[str, object]:
    """Evalúa un factor dollar-neutral con banda muerta de ranking sin look-ahead en selección."""
    permitidos = ("DESC", "REP", "HOLDOUT") if permitir_holdout else ("DESC", "REP")
    if bloque not in permitidos:
        raise ValueError(f"Bloque no permitido sin autorización holdout: {bloque}")

    bloques = datos["bloques"]
    idx_blq = np.flatnonzero(bloques == bloque)
    fechas = datos["fechas"]
    ret_mat = datos["ret_fwd"].to_numpy(dtype=np.float64)
    op_ok_mat = datos["open_valido"].to_numpy(dtype=bool)
    qv_mat = datos["qvol_30d"].to_numpy(dtype=np.float64)
    sig_mat = datos["senales"][nombre_factor].to_numpy(dtype=np.float64)
    n_syms = ret_mat.shape[1]

    elegibles_por_dia = []
    sigs_por_dia = []
    ret_rows = []
    dias_usados = []

    for i in idx_blq:
        r_row = ret_mat[i]
        q_row = qv_mat[i]
        s_row = sig_mat[i]
        mask = op_ok_mat[i] & np.isfinite(q_row) & (q_row > 0.0) & np.isfinite(s_row)
        cand = np.flatnonzero(mask)
        if len(cand) < 2 * k_patas:
            continue
        if len(cand) > top_n_univ:
            top_idx = np.argpartition(q_row[cand], -top_n_univ)[-top_n_univ:]
            cand = cand[top_idx]
        elegibles_por_dia.append(cand)
        sigs_por_dia.append(s_row[cand])
        ret_rows.append(r_row)
        dias_usados.append(fechas[i])

    n_dias = len(dias_usados)
    r_bruto = np.zeros(n_dias, dtype=np.float64)
    turnover = np.zeros(n_dias, dtype=np.float64)
    w_hist = np.zeros((n_dias, n_syms), dtype=np.float64) if retornar_pesos else None
    w_prev = np.zeros(n_syms, dtype=np.float64)
    l_prev: list[int] = []
    s_prev: list[int] = []
    d_prev = None
    w_leg = 0.5 / k_patas

    for t in range(n_dias):
        d_curr = dias_usados[t]
        if d_prev is None or (d_curr - d_prev).days != 1:
            w_prev = np.zeros(n_syms, dtype=np.float64)
            l_prev, s_prev = [], []
        l_curr, s_curr = _rebalancear_con_banda(elegibles_por_dia[t], sigs_por_dia[t], l_prev, s_prev, k_patas, banda)
        w_curr = np.zeros(n_syms, dtype=np.float64)
        w_curr[l_curr] = w_leg
        w_curr[s_curr] = -w_leg
        if w_hist is not None:
            w_hist[t] = w_curr
        turnover[t] = float(np.sum(np.abs(w_curr - w_prev)))
        rr = ret_rows[t]
        r_bruto[t] = float(np.sum(rr[l_curr]) * w_leg - np.sum(rr[s_curr]) * w_leg)
        w_prev = w_curr
        l_prev, s_prev = l_curr, s_curr
        d_prev = d_curr

    r_0 = r_bruto
    r_10 = r_bruto - turnover * 0.0010
    r_40 = r_bruto - turnover * 0.0040

    df_d = pd.DataFrame(
        {
            "dt": pd.DatetimeIndex(dias_usados),
            "mes": [d.strftime("%Y-%m") for d in dias_usados],
            "R_0bps": r_0,
            "R": r_10,
            "R_40bps": r_40,
            "turnover": turnover,
        }
    )

    s_0 = df_d.groupby("mes")["R_0bps"].sum()
    s_10 = df_d.groupby("mes")["R"].sum()
    s_40 = df_d.groupby("mes")["R_40bps"].sum()
    m_0 = s_0.to_numpy(dtype=np.float64)
    m_10 = s_10.to_numpy(dtype=np.float64)
    m_40 = s_40.to_numpy(dtype=np.float64)

    sh_0, ic_0 = sharpe_ic90_bloques(m_0, seed=seed)
    sh_10, ic_10 = sharpe_ic90_bloques(m_10, seed=seed)
    sh_40, ic_40 = sharpe_ic90_bloques(m_40, seed=seed)
    p_boot_10 = bootstrap_p_mensual(m_10, seed=seed)
    p_boot_0 = bootstrap_p_mensual(m_0, seed=seed)

    # Placebo cross-sectional con la misma banda muerta de retención
    offset_f = FACTORES.index(nombre_factor) if nombre_factor in FACTORES else sum(ord(c) for c in nombre_factor)
    rng = np.random.default_rng(seed + offset_f * 137)
    sh_perm = np.zeros(b_plac, dtype=np.float64)
    mes_arr = df_d["mes"].to_numpy()
    mes_unicos = sorted(set(mes_arr))
    mes_pos = {m: i for i, m in enumerate(mes_unicos)}
    dia_a_mes = np.array([mes_pos[m] for m in mes_arr], dtype=np.int64)
    n_meses = len(mes_unicos)

    for b in range(b_plac):
        w_p = np.zeros(n_syms, dtype=np.float64)
        l_p: list[int] = []
        s_p: list[int] = []
        d_p = None
        m_sum = np.zeros(n_meses, dtype=np.float64)
        for t in range(n_dias):
            d_curr = dias_usados[t]
            if d_p is None or (d_curr - d_p).days != 1:
                w_p = np.zeros(n_syms, dtype=np.float64)
                l_p, s_p = [], []
            cand = elegibles_por_dia[t]
            rnd_scores = rng.random(len(cand))
            l_c, s_c = _rebalancear_con_banda(cand, rnd_scores, l_p, s_p, k_patas, banda)
            w_c = np.zeros(n_syms, dtype=np.float64)
            w_c[l_c] = w_leg
            w_c[s_c] = -w_leg
            to_p = float(np.sum(np.abs(w_c - w_p)))
            rr = ret_rows[t]
            ret_p = float(np.sum(rr[l_c]) * w_leg - np.sum(rr[s_c]) * w_leg - to_p * 0.0010)
            m_sum[dia_a_mes[t]] += ret_p
            w_p = w_c
            l_p, s_p = l_c, s_c
            d_p = d_curr
        sd_p = m_sum.std(ddof=1) if n_meses > 1 else 0.0
        sh_perm[b] = float(m_sum.mean() / sd_p * math.sqrt(12.0)) if sd_p > 0 else 0.0

    p_plac = float((np.sum(sh_perm >= sh_10) + 1) / (b_plac + 1))
    ep = episodios(df_d[["mes", "R"]], valor="R", mes="mes", k=3)
    frec = frecuencia(df_d[["mes", "R"]], meses_totales=n_meses)

    corr_diaria = None
    corr_mensual = None
    if COMBO_PATH.exists():
        cb = pd.read_csv(COMBO_PATH)
        cb = cb[cb["bloque"] == bloque].copy()
        cb["dt"] = pd.to_datetime(cb["dt"])
        mrg_d = df_d[["dt", "R"]].merge(cb[["dt", "combo_50_50_lighter_postonly"]], on="dt", how="inner")
        if len(mrg_d) >= 30 and mrg_d["R"].std() > 0 and mrg_d["combo_50_50_lighter_postonly"].std() > 0:
            corr_diaria = round(float(mrg_d["R"].corr(mrg_d["combo_50_50_lighter_postonly"])), 4)
            mrg_d["mes"] = mrg_d["dt"].dt.strftime("%Y-%m")
            gm = mrg_d.groupby("mes")[["R", "combo_50_50_lighter_postonly"]].sum()
            if len(gm) >= 6 and gm["R"].std() > 0 and gm["combo_50_50_lighter_postonly"].std() > 0:
                corr_mensual = round(float(gm["R"].corr(gm["combo_50_50_lighter_postonly"])), 4)

    return {
        "factor": nombre_factor,
        "bloque": bloque,
        "n_dias": n_dias,
        "n_meses": n_meses,
        "turnover_diario_med": round(float(turnover.mean()), 4),
        "ret_anual_0bps_pct": round(float(m_0.mean() * 12.0 * 100.0), 2),
        "ret_anual_10bps_pct": round(float(m_10.mean() * 12.0 * 100.0), 2),
        "ret_anual_40bps_pct": round(float(m_40.mean() * 12.0 * 100.0), 2),
        "sharpe_0bps": round(sh_0, 3),
        "ic90_0bps": [round(x, 3) for x in ic_0],
        "p_boot_0bps": round(p_boot_0, 4),
        "sharpe_10bps": round(sh_10, 3),
        "ic90_10bps": [round(x, 3) for x in ic_10],
        "p_boot_10bps": round(p_boot_10, 4),
        "sharpe_40bps": round(sh_40, 3),
        "ic90_40bps": [round(x, 3) for x in ic_40],
        "mdd_10bps_pct": round(float(mdd_acumulado(m_10) * 100.0), 2),
        "p_plac_10bps": round(p_plac, 4),
        "plac_media_sh": round(float(sh_perm.mean()), 3),
        "corr_diaria_combo": corr_diaria,
        "corr_mensual_combo": corr_mensual,
        "episodios": ep["linea"],
        "frecuencia": frec["linea"],
        **({"series_mensuales": {"0bps": s_0, "10bps": s_10, "40bps": s_40}} if retornar_mensual else {}),
        **({"pesos": w_hist, "dias": dias_usados} if retornar_pesos else {}),
        **({"df_diario": df_d[["dt", "R_0bps", "R"]]} if retornar_diario else {}),
    }


def main() -> None:
    RG.exigir_contada(PREREG)
    pan = cargar_paneles_diarios()
    datos = construir_senales_y_universo(pan)

    res_desc = [evaluar_bloque_factor(datos, f, bloque="DESC") for f in FACTORES]
    bh_pass_10, bh_q_10 = bh_fdr([r["p_boot_10bps"] for r in res_desc], q=0.10)
    bh_pass_0, bh_q_0 = bh_fdr([r["p_boot_0bps"] for r in res_desc], q=0.10)

    res_rep = []
    for i, r in enumerate(res_desc):
        r["bh_pass_10bps"] = bool(bh_pass_10[i])
        r["bh_q_10bps"] = round(float(bh_q_10[i]), 4)
        r["bh_pass_0bps"] = bool(bh_pass_0[i])
        r["bh_q_0bps"] = round(float(bh_q_0[i]), 4)
        if r["bh_pass_10bps"] and r["p_plac_10bps"] < 0.05:
            rep = evaluar_bloque_factor(datos, r["factor"], bloque="REP")
            r["veredicto"] = "NOMINADA_Y_REPLICADA" if (rep["sharpe_10bps"] > 0 and rep["p_plac_10bps"] < 0.10) else "NOMINADA_DESC_FALLO_REP"
            res_rep.append(rep)
        else:
            r["veredicto"] = "DESCARTADA_EN_DESC"

    resumen = {
        "campana": "cripto_mn_baja_rotacion_20261214",
        "familia": "CRIPTO_MN_BAJA_ROTACION_20261214",
        "n_simbolos_cargados": int(pan["close"].shape[1]),
        "desc": res_desc,
        "rep_condicional": res_rep,
        "holdout_leido": False,
    }
    (CAMPANA_DIR / "RESUMEN.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")

    filas_desc = "\n".join(
        f"| `{r['factor']}` | {r['n_dias']} | {r['turnover_diario_med']:.3f} | "
        f"{r['sharpe_0bps']:+.3f} (q={r['bh_q_0bps']:.3f}) | "
        f"{r['sharpe_10bps']:+.3f} [{r['ic90_10bps'][0]:+.2f}, {r['ic90_10bps'][1]:+.2f}] | "
        f"{r['sharpe_40bps']:+.3f} | {r['p_boot_10bps']:.4f} | {r['bh_q_10bps']:.4f} | {r['p_plac_10bps']:.4f} | "
        f"{r['corr_mensual_combo']} | **{r['veredicto']}** |"
        for r in res_desc
    )
    if res_rep:
        filas_rep = "\n".join(
            f"| `{r['factor']}` | {r['n_dias']} ({r['n_meses']}m) | {r['turnover_diario_med']:.3f} | {r['sharpe_0bps']:+.3f} | {r['sharpe_10bps']:+.3f} | "
            f"{r['sharpe_40bps']:+.3f} | {r['p_boot_10bps']:.4f} | {r['p_plac_10bps']:.4f} | {r['corr_mensual_combo']} |"
            for r in res_rep
        )
        rep_sec = (
            "\n## Lectura única congelada en `REP`\n\n"
            "| Factor | Días (Meses) | Turnover/día | Sh 0bps | Sh 10bps | Sh 40bps | p_boot 10bps | p_plac 10bps | Corr M CRIPTO_COMBO |\n"
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|\n"
            f"{filas_rep}\n"
        )
    else:
        rep_sec = "\n## Lectura en `REP`\n\nNo se abrió `REP` porque 0/3 factores superaron simultáneamente `BH q <= 0,10` y `p_plac < 0,05` bajo `10 bps` en `DESC`.\n"

    mejor = max(res_desc, key=lambda x: x["sharpe_10bps"])
    ep_lines = "\n".join(f"- `{r['factor']}` — {r['episodios']}" for r in res_desc)
    md = (
        "# Resultado: `cripto_mn_baja_rotacion_20261214` (`CRIPTO_MN_BAJA_ROTACION_20261214`)\n\n"
        f"- **Universo y regla:** top-30 líquido causal (`{resumen['n_simbolos_cargados']}` pares USDT PIT `< 2026-10-01`), **100 % dollar-neutral** con banda muerta de ranking (`entrada top-6 / retención <= 12`).\n"
        f"- **Frecuencia:** {mejor['frecuencia']} (líder `{mejor['factor']}` en `DESC`, retorno neto mensual tras `10 bps`).\n"
        "- **Lectura en dos preguntas:**\n"
        f"  1. ¿Gana neto en `DESC` bajo `10 bps` fallback tras BH (`q = 0,10`) sobre 3 pruebas? Mejor: `{mejor['factor']}` con Sharpe `{mejor['sharpe_10bps']:+.3f}`, `p_boot = {mejor['p_boot_10bps']:.4f}`, `q_BH = {mejor['bh_q_10bps']:.4f}`, turnover `{mejor['turnover_diario_med']:.3f}/día`.\n"
        f"  2. ¿Supera placebo permutado con banda muerta (`B = 400`) y aporta descorrelación a `CRIPTO_COMBO`? `p_plac = {mejor['p_plac_10bps']:.4f}`, corr mensual = `{mejor['corr_mensual_combo']}`.\n"
        "- **Episodios:** ver desglose por factor abajo (`HOLDOUT` y `TERMINAL` sellados).\n\n"
        "## Resultados en `DESC` (A5, `< 2026-04-01`)\n\n"
        "| Factor | Días | Turnover/día | Sh 0bps (q) | Sh 10bps [IC90] | Sh 40bps | p_boot 10bps | q_BH 10bps | p_plac | Corr M COMBO | Veredicto |\n"
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|\n"
        f"{filas_desc}\n"
        f"{rep_sec}\n"
        "## Episodios (`DESC`, `10 bps`)\n\n"
        f"{ep_lines}\n"
    )
    (CAMPANA_DIR / "RESULTADO.md").write_text(md, encoding="utf-8")
    print(json.dumps({"ok": True, "mejor": mejor["factor"], "sh_10bps": mejor["sharpe_10bps"], "n_rep": len(res_rep)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
