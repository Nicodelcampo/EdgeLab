#!/usr/bin/env python3
"""Campaña CRIPTO_MN_4H1D_20261214: evaluación causal DESC (+ REP condicional) de 3 factores cross-sectional dollar-neutral."""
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

from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.research.diagnostico_grilla import episodios, frecuencia  # noqa: E402
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, mdd_acumulado, sharpe_ic90_bloques  # noqa: E402
from tools import registro_global as RG  # noqa: E402

CAMPANA_DIR = REPO / "docs" / "research" / "cripto_mn_4h1d_20261214"
PREREG = CAMPANA_DIR / "PREREGISTRO.md"
DATA_DIR = REPO / "data" / "crypto_binance_pit_4h"
COMBO_PATH = REPO / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"
STABLECOINS = {"USDCUSDT", "BUSDUSDT", "TUSDUSDT", "FDUSDUSDT", "USDPUSDT", "EURUSDT", "AEURUSDT"}
FACTORES = ("XS_TAKER_IMBALANCE_24H", "XS_SHORT_REVERSAL_VOL_ADJ_24H", "XS_MOM_7D_SKIP24H")


def cargar_paneles_diarios() -> dict[str, pd.DataFrame]:
    """Carga barras 4H PIT (< 2026-10-01) y las agrega causalmente a cubetas diarias 00:00 UTC."""
    archivos = sorted(DATA_DIR.glob("*_4h.parquet"))
    corte = pd.Timestamp("2026-10-01")
    cols_op, cols_cl, cols_qv, cols_tq = {}, {}, {}, {}
    for p in archivos:
        sym = p.stem.replace("_4h", "")
        if sym in STABLECOINS or not sym.endswith("USDT"):
            continue
        df = pd.read_parquet(p, columns=["open", "close", "qvol", "taker_qvol"])
        if df.index.tz is not None:
            df.index = df.index.tz_convert("UTC").tz_localize(None)
        df = df.loc[df.index < corte].sort_index()
        if len(df) < 180:
            continue
        dias = df.index.floor("D")
        g = df.groupby(dias)
        cnt = g["close"].count()
        valid = cnt[cnt == 6].index
        if len(valid) < 35:
            continue
        agg = g.agg(
            open=("open", "first"),
            close=("close", "last"),
            qvol=("qvol", "sum"),
            taker_qvol=("taker_qvol", "sum"),
        ).loc[valid]
        cols_op[sym] = agg["open"]
        cols_cl[sym] = agg["close"]
        cols_qv[sym] = agg["qvol"]
        cols_tq[sym] = agg["taker_qvol"]

    idx = pd.date_range("2020-10-01", "2026-09-30", freq="D")
    return {
        "open": pd.DataFrame(cols_op).reindex(idx).astype(np.float64),
        "close": pd.DataFrame(cols_cl).reindex(idx).astype(np.float64),
        "qvol": pd.DataFrame(cols_qv).reindex(idx).astype(np.float64),
        "taker_qvol": pd.DataFrame(cols_tq).reindex(idx).astype(np.float64),
    }


def construir_senales_y_universo(pan: dict[str, pd.DataFrame]) -> dict[str, object]:
    """Construye retornos forward 24h y señales causales (sólo barras <= D-1 20:00 UTC)."""
    op = pan["open"]
    cl = pan["close"]
    qv = pan["qvol"]
    tq = pan["taker_qvol"]

    # Retorno realizable de rebalanceo al open D 00:00 -> open D+1 00:00
    ret_fwd = op.shift(-1) / op - 1.0
    ret_fwd = ret_fwd.where((op > 0.0) & (op.shift(-1) > 0.0) & (ret_fwd > -0.95) & (ret_fwd < 5.0))

    # Señales estrictamente observadas al cierre de D-1 (<= D-1 20:00 UTC)
    ret_cl = cl / cl.shift(1) - 1.0
    vol20 = ret_cl.shift(1).rolling(20, min_periods=15).std()
    qvol_30d = qv.shift(1).rolling(30, min_periods=25).sum()

    imb = (2.0 * (tq / qv.replace(0.0, np.nan)) - 1.0).shift(1)
    rev = (-ret_cl.shift(1)) / vol20.where(vol20 > 1e-6)
    mom7 = ((cl.shift(2) / cl.shift(8)) - 1.0) / vol20.where(vol20 > 1e-6)

    fechas_str = [d.strftime("%Y%m%d") for d in op.index]
    bloques = np.array([a5_bloque(f) for f in fechas_str], dtype=object)

    return {
        "fechas": op.index,
        "fechas_str": fechas_str,
        "bloques": bloques,
        "ret_fwd": ret_fwd,
        "qvol_30d": qvol_30d,
        "senales": {
            "XS_TAKER_IMBALANCE_24H": imb,
            "XS_SHORT_REVERSAL_VOL_ADJ_24H": rev,
            "XS_MOM_7D_SKIP24H": mom7,
        },
    }


def evaluar_bloque_factor(
    datos: dict[str, object],
    nombre_factor: str,
    bloque: str,
    top_n_univ: int = 30,
    k_patas: int = 6,
    b_plac: int = 400,
    seed: int = 20261214,
) -> dict[str, object]:
    """Evalúa un factor dollar-neutral en un bloque A5 concreto ('DESC' o 'REP' tras pase)."""
    if bloque not in ("DESC", "REP"):
        raise ValueError(f"Bloque no permitido en evaluación sin apertura holdout: {bloque}")

    bloques = datos["bloques"]
    idx_blq = np.flatnonzero(bloques == bloque)
    fechas = datos["fechas"]
    ret_mat = datos["ret_fwd"].to_numpy(dtype=np.float64)
    qv_mat = datos["qvol_30d"].to_numpy(dtype=np.float64)
    sig_mat = datos["senales"][nombre_factor].to_numpy(dtype=np.float64)
    n_syms = ret_mat.shape[1]

    elegibles_por_dia = []
    sigs_por_dia = []
    rets_por_dia = []
    dias_usados = []

    for i in idx_blq:
        r_row = ret_mat[i]
        q_row = qv_mat[i]
        s_row = sig_mat[i]
        mask = np.isfinite(r_row) & np.isfinite(q_row) & (q_row > 0.0) & np.isfinite(s_row)
        cand = np.flatnonzero(mask)
        if len(cand) < 2 * k_patas:
            continue
        if len(cand) > top_n_univ:
            top_idx = np.argpartition(q_row[cand], -top_n_univ)[-top_n_univ:]
            cand = cand[top_idx]
        elegibles_por_dia.append(cand)
        sigs_por_dia.append(s_row[cand])
        rets_por_dia.append(r_row[cand])
        dias_usados.append(fechas[i])

    n_dias = len(dias_usados)
    r_bruto = np.zeros(n_dias, dtype=np.float64)
    turnover = np.zeros(n_dias, dtype=np.float64)

    w_prev = np.zeros(n_syms, dtype=np.float64)
    d_prev = None
    w_leg = 0.5 / k_patas

    for t in range(n_dias):
        cand = elegibles_por_dia[t]
        s_val = sigs_por_dia[t]
        r_val = rets_por_dia[t]
        ord_i = np.argsort(s_val, kind="mergesort")
        short_idx = cand[ord_i[:k_patas]]
        long_idx = cand[ord_i[-k_patas:]]

        w_curr = np.zeros(n_syms, dtype=np.float64)
        w_curr[long_idx] = w_leg
        w_curr[short_idx] = -w_leg

        d_curr = dias_usados[t]
        if d_prev is None or (d_curr - d_prev).days != 1:
            w_prev = np.zeros(n_syms, dtype=np.float64)
        turnover[t] = float(np.sum(np.abs(w_curr - w_prev)))
        r_bruto[t] = float(np.sum(r_val[ord_i[-k_patas:]] * w_leg) - np.sum(r_val[ord_i[:k_patas]] * w_leg))
        w_prev = w_curr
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

    m_0 = df_d.groupby("mes")["R_0bps"].sum().to_numpy(dtype=np.float64)
    m_10 = df_d.groupby("mes")["R"].sum().to_numpy(dtype=np.float64)
    m_40 = df_d.groupby("mes")["R_40bps"].sum().to_numpy(dtype=np.float64)
    meses_idx = df_d.groupby("mes")["R"].sum().index

    sh_0, ic_0 = sharpe_ic90_bloques(m_0, seed=seed)
    sh_10, ic_10 = sharpe_ic90_bloques(m_10, seed=seed)
    sh_40, ic_40 = sharpe_ic90_bloques(m_40, seed=seed)
    p_boot_10 = bootstrap_p_mensual(m_10, seed=seed)
    p_boot_0 = bootstrap_p_mensual(m_0, seed=seed)

    # Placebo cross-sectional (B permutaciones manteniendo universo, volatilidad y turnover)
    rng = np.random.default_rng(seed + FACTORES.index(nombre_factor) * 101)
    sh_perm = np.zeros(b_plac, dtype=np.float64)
    mes_arr = df_d["mes"].to_numpy()
    mes_unicos = sorted(set(mes_arr))
    mes_pos = {m: i for i, m in enumerate(mes_unicos)}
    dia_a_mes = np.array([mes_pos[m] for m in mes_arr], dtype=np.int64)
    n_meses = len(mes_unicos)

    for b in range(b_plac):
        w_prev_p = np.zeros(n_syms, dtype=np.float64)
        d_prev_p = None
        m_sum = np.zeros(n_meses, dtype=np.float64)
        for t in range(n_dias):
            cand = elegibles_por_dia[t]
            r_val = rets_por_dia[t]
            perm = rng.permutation(len(cand))
            short_p = perm[:k_patas]
            long_p = perm[-k_patas:]
            w_curr_p = np.zeros(n_syms, dtype=np.float64)
            w_curr_p[cand[long_p]] = w_leg
            w_curr_p[cand[short_p]] = -w_leg
            d_curr = dias_usados[t]
            if d_prev_p is None or (d_curr - d_prev_p).days != 1:
                w_prev_p = np.zeros(n_syms, dtype=np.float64)
            to_p = float(np.sum(np.abs(w_curr_p - w_prev_p)))
            ret_p = float(np.sum(r_val[long_p] * w_leg) - np.sum(r_val[short_p] * w_leg) - to_p * 0.0010)
            m_sum[dia_a_mes[t]] += ret_p
            w_prev_p = w_curr_p
            d_prev_p = d_curr
        sd_p = m_sum.std(ddof=1) if n_meses > 1 else 0.0
        sh_perm[b] = float(m_sum.mean() / sd_p * math.sqrt(12.0)) if sd_p > 0 else 0.0

    p_plac = float((np.sum(sh_perm >= sh_10) + 1) / (b_plac + 1))

    ep = episodios(df_d[["mes", "R"]], valor="R", mes="mes", k=3)
    frec = frecuencia(df_d[["mes", "R"]], meses_totales=n_meses)

    # Correlación con CRIPTO_COMBO en el mismo bloque (sin leer HOLDOUT/EMBARGO)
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
        "meses": [str(m) for m in meses_idx],
    }


def main() -> None:
    RG.exigir_contada(PREREG)
    pan = cargar_paneles_diarios()
    datos = construir_senales_y_universo(pan)

    res_desc = [evaluar_bloque_factor(datos, f, bloque="DESC") for f in FACTORES]
    p_vals_10 = [r["p_boot_10bps"] for r in res_desc]
    p_vals_0 = [r["p_boot_0bps"] for r in res_desc]
    bh_pass_10, bh_q_10 = bh_fdr(p_vals_10, q=0.10)
    bh_pass_0, bh_q_0 = bh_fdr(p_vals_0, q=0.10)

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
        "campana": "cripto_mn_4h1d_20261214",
        "familia": "CRIPTO_MN_4H1D_20261214",
        "n_simbolos_cargados": int(pan["close"].shape[1]),
        "desc": res_desc,
        "rep_condicional": res_rep,
        "holdout_leido": False,
    }
    (CAMPANA_DIR / "RESUMEN.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")

    filas_desc = "\n".join(
        f"| `{r['factor']}` | {r['n_dias']} | {r['turnover_diario_med']:.2f} | "
        f"{r['sharpe_0bps']:+.3f} (q={r['bh_q_0bps']:.3f}) | "
        f"{r['sharpe_10bps']:+.3f} [{r['ic90_10bps'][0]:+.2f}, {r['ic90_10bps'][1]:+.2f}] | "
        f"{r['sharpe_40bps']:+.3f} | {r['p_boot_10bps']:.4f} | {r['bh_q_10bps']:.4f} | {r['p_plac_10bps']:.4f} | "
        f"{r['corr_mensual_combo']} | **{r['veredicto']}** |"
        for r in res_desc
    )
    rep_sec = ""
    if res_rep:
        filas_rep = "\n".join(
            f"| `{r['factor']}` | {r['n_dias']} ({r['n_meses']}m) | {r['sharpe_0bps']:+.3f} | {r['sharpe_10bps']:+.3f} | "
            f"{r['sharpe_40bps']:+.3f} | {r['p_boot_10bps']:.4f} | {r['p_plac_10bps']:.4f} | {r['corr_mensual_combo']} |"
            for r in res_rep
        )
        rep_sec = (
            "\n## Lectura única congelada en `REP`\n\n"
            "| Factor | Días (Meses) | Sh 0bps | Sh 10bps | Sh 40bps | p_boot 10bps | p_plac 10bps | Corr M vs CRIPTO_COMBO |\n"
            "|---|---:|---:|---:|---:|---:|---:|---:|\n"
            f"{filas_rep}\n"
        )
    else:
        rep_sec = "\n## Lectura en `REP`\n\nNo se abrió `REP` porque 0/3 factores superaron simultáneamente `BH q <= 0,10` y `p_plac < 0,05` bajo `10 bps` en `DESC`.\n"

    mejor = max(res_desc, key=lambda x: x["sharpe_10bps"])
    ep_lines = "\n".join(f"- `{r['factor']}` — {r['episodios']}" for r in res_desc)
    md = (
        "# Resultado: `cripto_mn_4h1d_20261214` (`CRIPTO_MN_4H1D_20261214`)\n\n"
        f"- **Universo causal:** top-30 líquido por volumen USD 30d entre `{resumen['n_simbolos_cargados']}` pares USDT perpetuos PIT (`data/crypto_binance_pit_4h`, `< 2026-10-01`).\n"
        "- **Exposición:** 100 % dollar-neutral (top-6 largos `+1/12` vs bottom-6 cortos `-1/12`, `1,0x` bruto / `0,0x` neto), rebalanceo diario `00:00 UTC`.\n"
        f"- **Frecuencia:** {mejor['frecuencia']} (en `DESC` sobre el factor líder `{mejor['factor']}`, unidades = retorno neto mensual tras `10 bps`).\n"
        f"- **Lectura en dos preguntas:**\n"
        f"  1. ¿Gana neto en `DESC` bajo `10 bps` fallback tras BH (`q = 0,10`) sobre 3 pruebas? Mejor: `{mejor['factor']}` con Sharpe `{mejor['sharpe_10bps']:+.3f}`, `p_boot = {mejor['p_boot_10bps']:.4f}`, `q_BH = {mejor['bh_q_10bps']:.4f}`.\n"
        f"  2. ¿Supera el placebo cross-sectional permutado (`B = 400`) y aporta descorrelación a `CRIPTO_COMBO`? `p_plac = {mejor['p_plac_10bps']:.4f}`, corr mensual vs `CRIPTO_COMBO = {mejor['corr_mensual_combo']}`.\n"
        "- **Episodios:** ver desglose por factor abajo (`HOLDOUT` y `TERMINAL` no tocados).\n\n"
        "## Resultados en `DESC` (A5, `< 2026-04-01`)\n\n"
        "| Factor | Días | Turnover/día | Sh 0bps (q) | Sh 10bps [IC90] | Sh 40bps | p_boot 10bps | q_BH 10bps | p_plac | Corr M COMBO | Veredicto |\n"
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|\n"
        f"{filas_desc}\n"
        f"{rep_sec}\n"
        "## Episodios y retención por factor (`DESC`, `10 bps`)\n\n"
        f"{ep_lines}\n"
    )
    (CAMPANA_DIR / "RESULTADO.md").write_text(md, encoding="utf-8")
    print(json.dumps({"ok": True, "mejor": mejor["factor"], "sh_10bps": mejor["sharpe_10bps"], "n_rep": len(res_rep)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
