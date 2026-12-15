#!/usr/bin/env python3
"""Campaña CRIPTO_MN_ORTOGONAL_DB_20261214: 2 factores ortogonales 4H/1D (Ticket Size 7d y Skew 14d) con banda muerta."""
from __future__ import annotations

import json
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
from edgelab.sdk.stats import bh_fdr  # noqa: E402
from tools.evaluar_cripto_mn_4h1d_20261214 import DATA_DIR, STABLECOINS, cargar_paneles_diarios  # noqa: E402
from tools.evaluar_cripto_mn_baja_rotacion_20261214 import (  # noqa: E402
    COMBO_PATH,
    construir_senales_y_universo,
    evaluar_bloque_factor,
)

CAMPANA_DIR = REPO / "docs" / "research" / "cripto_mn_ortogonal_db_20261214"
PREREG = CAMPANA_DIR / "PREREGISTRO.md"
FACTORES_ORT = ("XS_TICKET_SIZE_7D_DB", "XS_NEG_SKEW_14D_DB")


def _construir_senales_microestructura() -> tuple[dict[str, object], pd.DataFrame]:
    """Calcula señales microestructurales causales (Ticket Size 7d/30d y -Skew 14d de barras 4H) en grilla diaria."""
    archivos = sorted(DATA_DIR.glob("*_4h.parquet"))
    corte = pd.Timestamp("2026-10-01")
    cols_op, cols_cl, cols_qv, cols_cnt, cols_skew = {}, {}, {}, {}, {}

    for p in archivos:
        sym = p.stem.replace("_4h", "")
        if sym in STABLECOINS or not sym.endswith("USDT"):
            continue
        df = pd.read_parquet(p, columns=["open", "close", "qvol", "count"])
        if df.index.tz is not None:
            df.index = df.index.tz_convert("UTC").tz_localize(None)
        df = df.loc[df.index < corte].sort_index()
        if len(df) < 180:
            continue

        # Skewness 14d (= 84 barras 4H) sobre log-retornos 4H observada al cierre de cada barra 20:00 UTC
        r4h = np.log(df["close"] / df["close"].shift(1)).replace([np.inf, -np.inf], np.nan)
        sk84 = -r4h.rolling(84, min_periods=48).skew()

        dias = df.index.floor("D")
        g = df.groupby(dias)
        cnt_bars = g["close"].count()
        valid = cnt_bars[cnt_bars == 6].index
        if len(valid) < 35:
            continue

        agg = g.agg(open=("open", "first"), close=("close", "last"), qvol=("qvol", "sum"), count=("count", "sum")).loc[valid]
        sk_d = sk84.groupby(dias).last().loc[valid]
        cols_op[sym] = agg["open"]
        cols_cl[sym] = agg["close"]
        cols_qv[sym] = agg["qvol"]
        cols_cnt[sym] = agg["count"]
        cols_skew[sym] = sk_d

    idx = pd.date_range("2020-10-01", "2026-09-30", freq="D")
    op = pd.DataFrame(cols_op).reindex(idx).astype(np.float64)
    cl = pd.DataFrame(cols_cl).reindex(idx).astype(np.float64)
    qv = pd.DataFrame(cols_qv).reindex(idx).astype(np.float64)
    cnt = pd.DataFrame(cols_cnt).reindex(idx).astype(np.float64)
    neg_sk = pd.DataFrame(cols_skew).reindex(idx).astype(np.float64)

    # Retorno realizado 24h con fallback causal idéntico a la auditoría
    ret_fwd = op.shift(-1) / op - 1.0
    ret_fwd = ret_fwd.where((op > 0.0) & (op.shift(-1) > 0.0) & (ret_fwd > -0.95) & (ret_fwd < 5.0))
    ret_intra = (cl / op - 1.0).where((op > 0.0) & (cl > 0.0), -0.50)
    ret_realizado = ret_fwd.where(ret_fwd.notna(), ret_intra)
    open_valido = (op > 0.0) & op.notna()

    qvol_30d = qv.shift(1).rolling(30, min_periods=25).sum()
    qvol_7d = qv.shift(1).rolling(7, min_periods=5).sum()
    cnt_30d = cnt.shift(1).rolling(30, min_periods=25).sum()
    cnt_7d = cnt.shift(1).rolling(7, min_periods=5).sum()

    tk_7d = qvol_7d / cnt_7d.where(cnt_7d > 10.0)
    tk_30d = qvol_30d / cnt_30d.where(cnt_30d > 50.0)
    ticket_ratio = np.log(tk_7d / tk_30d.where(tk_30d > 0.0)).replace([np.inf, -np.inf], np.nan)
    neg_skew_lag = neg_sk.shift(1)

    fechas_str = [d.strftime("%Y%m%d") for d in op.index]
    bloques = np.array([a5_bloque(f) for f in fechas_str], dtype=object)

    datos = {
        "fechas": op.index,
        "bloques": bloques,
        "ret_fwd": ret_realizado,
        "open_valido": open_valido,
        "qvol_30d": qvol_30d,
        "senales": {
            "XS_TICKET_SIZE_7D_DB": ticket_ratio,
            "XS_NEG_SKEW_14D_DB": neg_skew_lag,
        },
    }
    return datos, cl


def main() -> None:
    RG.exigir_contada(PREREG)
    datos, cl_df = _construir_senales_microestructura()

    # Serie mensual DESC de XS_TAKER_FLOW_7D_DB para medir ortogonalidad real contra la segunda pata cripto
    pan_base = cargar_paneles_diarios()
    dat_base = construir_senales_y_universo(pan_base)
    tk_desc = evaluar_bloque_factor(dat_base, "XS_TAKER_FLOW_7D_DB", "DESC", b_plac=20, retornar_mensual=True)
    s_taker_desc = tk_desc["series_mensuales"]["0bps"]

    res_desc = [evaluar_bloque_factor(datos, f, bloque="DESC", retornar_mensual=True) for f in FACTORES_ORT]
    bh_pass_10, bh_q_10 = bh_fdr([r["p_boot_10bps"] for r in res_desc], q=0.10)
    bh_pass_0, bh_q_0 = bh_fdr([r["p_boot_0bps"] for r in res_desc], q=0.10)

    res_rep = []
    for i, r in enumerate(res_desc):
        s_m = r.pop("series_mensuales")["0bps"]
        com = s_m.index.intersection(s_taker_desc.index)
        r["corr_mensual_taker7d"] = round(float(s_m.reindex(com).corr(s_taker_desc.reindex(com))), 4) if len(com) >= 6 else None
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
        "campana": "cripto_mn_ortogonal_db_20261214",
        "familia": "CRIPTO_MN_ORTOGONAL_DB_20261214",
        "n_simbolos_cargados": int(cl_df.shape[1]),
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
        f"{r['corr_mensual_combo']} / {r['corr_mensual_taker7d']} | **{r['veredicto']}** |"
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
            "| Factor | Días (Meses) | Turnover/día | Sh 0bps | Sh 10bps | Sh 40bps | p_boot 10bps | p_plac 10bps | Corr M COMBO |\n"
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|\n"
            f"{filas_rep}\n"
        )
    else:
        rep_sec = "\n## Lectura en `REP`\n\nNo se abrió `REP` porque 0/2 factores superaron simultáneamente `BH q <= 0,10` y `p_plac < 0,05` bajo `10 bps` en `DESC`.\n"

    mejor = max(res_desc, key=lambda x: x["sharpe_10bps"])
    ep_lines = "\n".join(f"- `{r['factor']}` — {r['episodios']}" for r in res_desc)
    md = (
        "# Resultado: `cripto_mn_ortogonal_db_20261214` (`CRIPTO_MN_ORTOGONAL_DB_20261214`)\n\n"
        f"- **Universo y regla:** top-30 causal (`{resumen['n_simbolos_cargados']}` pares USDT PIT `< 2026-10-01`), 100 % dollar-neutral con banda muerta (`top-6 / hold<=12`) y motor auditado sin look-ahead `D+1`.\n"
        f"- **Frecuencia:** {mejor['frecuencia']} (líder `{mejor['factor']}` en `DESC`, retorno neto mensual tras `10 bps`).\n"
        "- **Lectura en dos preguntas:**\n"
        f"  1. ¿Gana neto en `DESC` bajo `10 bps` fallback tras BH (`q = 0,10`) sobre 2 pruebas? Mejor: `{mejor['factor']}` con Sharpe `{mejor['sharpe_10bps']:+.3f}`, `p_boot = {mejor['p_boot_10bps']:.4f}`, `q_BH = {mejor['bh_q_10bps']:.4f}`, turnover `{mejor['turnover_diario_med']:.3f}/día`.\n"
        f"  2. ¿Supera placebo permutado (`B = 400`) y es ortogonal a `CRIPTO_COMBO` / `TAKER_7D`? `p_plac = {mejor['p_plac_10bps']:.4f}`, corr M = `{mejor['corr_mensual_combo']} / {mejor['corr_mensual_taker7d']}`.\n"
        "- **Episodios:** ver desglose por factor abajo (`HOLDOUT` y `TERMINAL` sellados).\n\n"
        "## Resultados en `DESC` (A5, `< 2026-04-01`)\n\n"
        "| Factor | Días | Turnover/día | Sh 0bps (q) | Sh 10bps [IC90] | Sh 40bps | p_boot 10bps | q_BH 10bps | p_plac | Corr COMBO / TAKER | Veredicto |\n"
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|\n"
        f"{filas_desc}\n"
        f"{rep_sec}\n"
        "## Episodios (`DESC`, `10 bps`)\n\n"
        f"{ep_lines}\n"
    )
    (CAMPANA_DIR / "RESULTADO.md").write_text(md, encoding="utf-8")
    print(json.dumps({"ok": True, "mejor": mejor["factor"], "sh_10bps": mejor["sharpe_10bps"], "sh_0bps": mejor["sharpe_0bps"], "n_rep": len(res_rep)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
