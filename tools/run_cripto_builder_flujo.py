#!/usr/bin/env python3
"""Runner pre-registrado de CRIPTO_BUILDER_FLUJO (EF2).

Pre-registro: docs/research/cripto_builder_flujo_20261205/PREREGISTRO.md (`2` pruebas BH).
Evalua ESTRICTAMENTE sobre DESC (39m) y REP (12m); HOLDOUT A5 (18m) y >=2026-10-01 SELLADOS (`NaN`).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from cripto_pit_v2 import stats_serie  # noqa: E402
from edgelab.cripto_builder_flujo import (  # noqa: E402
    _top5_share,
    cargar_paneles_flujo,
    ejecutar_builder_proceso,
    generar_candidatos_flujo,
)
from edgelab.holdout import exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402

PRE = "docs/research/cripto_builder_flujo_20261205/PREREGISTRO.md"
OUT = ROOT / "docs/research/cripto_builder_flujo_20261205"
OUT.mkdir(parents=True, exist_ok=True)


def _bh_qvalues(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    q_sorted = [0.0] * m
    prev = 1.0
    for rank_rev in range(m - 1, -1, -1):
        idx = order[rank_rev]
        rank = rank_rev + 1
        q = min(prev, pvals[idx] * m / rank)
        q_sorted[rank_rev] = round(float(q), 4)
        prev = q
    out = [0.0] * m
    for r, idx in enumerate(order):
        out[idx] = q_sorted[r]
    return out


def _corr_mensual(s: pd.Series, ref_m: pd.Series | None) -> float | None:
    if ref_m is None:
        return None
    s_ok = s.dropna()
    if len(s_ok) < 20:
        return None
    m_s = s_ok.groupby(s_ok.index.to_period("M")).sum()
    both = pd.concat([m_s, ref_m], axis=1).dropna()
    if len(both) < 6:
        return None
    return round(float(both.iloc[:, 0].corr(both.iloc[:, 1])), 3)


def _beta_btc(s: pd.Series, btc_r: pd.Series) -> float | None:
    both = pd.concat([s / 10_000.0, btc_r], axis=1).dropna()
    if len(both) < 30:
        return None
    v = float(both.iloc[:, 1].var())
    if v <= 1e-12:
        return None
    return round(float(both.iloc[:, 0].cov(both.iloc[:, 1]) / v), 3)


def _cargar_refs_mensuales() -> dict[str, pd.Series]:
    refs = {}
    p_cr3 = ROOT / "docs/research/cripto_pit_v3_20261127/SERIES_CRIPTO_PIT_V3_DR.csv.gz"
    if p_cr3.exists():
        df = pd.read_csv(p_cr3, index_col=0, parse_dates=True)
        if "CR3_XSMOM_21d_Stag5d" in df:
            x = df["CR3_XSMOM_21d_Stag5d"].dropna()
            refs["XSMOM"] = x.groupby(x.index.to_period("M")).sum()
    p_ofi = ROOT / "docs/research/cripto_ofi_20261127/SERIES_CRIPTO_OFI_DR.csv.gz"
    if p_ofi.exists():
        df = pd.read_csv(p_ofi, index_col=0, parse_dates=True)
        if "OFI1_TakerFlow_21d_Stag5d" in df:
            x = df["OFI1_TakerFlow_21d_Stag5d"].dropna()
            refs["OFI1"] = x.groupby(x.index.to_period("M")).sum()
    p_cm = ROOT / "docs/research/cripto_microestructura_20261128/SERIES_DESC_REP.csv.gz"
    if p_cm.exists():
        df = pd.read_csv(p_cm, index_col=0, parse_dates=True)
        if "CM4_Flow_Efficiency_14d" in df:
            x = df["CM4_Flow_Efficiency_14d"].dropna()
            refs["CM4"] = x.groupby(x.index.to_period("M")).sum()
    return refs


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()
    paneles = cargar_paneles_flujo()
    cand_out = generar_candidatos_flujo(paneles, bps_grid=(0, 5, 10, 20, 40), fecha_inicio="2021-01-01")
    idx_eval = cand_out["idx_eval"]
    blq = cand_out["blq"]
    mask_dr = cand_out["mask_dr"]
    daily_by_bps = cand_out["daily_by_bps"]
    meta_cands = cand_out["meta_cands"]
    btc_eval = cand_out["btc_eval"]

    exigir_sin_holdout_no_abierto(
        idx_eval[mask_dr].strftime("%Y%m%d").astype(int).tolist(),
        "CRIPTO_BUILDER_FLUJO",
    )

    proc = ejecutar_builder_proceso(
        daily_by_bps,
        blq,
        base_bps=20,
        min_train_m=12,
        k_max=4,
        corr_max=0.70,
        n_placebo=20,
        seed=42,
    )

    refs = _cargar_refs_mensuales()
    series_export = pd.DataFrame(index=idx_eval)
    pruebas = {}

    for pname, s_by_bps in (("WF_BUILDER_FLUJO", proc["wf_by_bps"]), ("ENS_DESC_FLUJO", proc["ens_by_bps"])):
        bps_stats = {}
        for bps in (0, 5, 10, 20, 40):
            s = s_by_bps[bps]
            bps_stats[f"bps_{bps}"] = {
                "DESC": stats_serie(s[blq == "DESC"]),
                "REP": stats_serie(s[blq == "REP"]),
                "DESC_REP": stats_serie(s[mask_dr]),
            }
        s20 = s_by_bps[20]
        series_export[pname] = s20.where(mask_dr, np.nan)
        series_export[f"{pname}_bps5"] = s_by_bps[5].where(mask_dr, np.nan)
        series_export[f"{pname}_bps0"] = s_by_bps[0].where(mask_dr, np.nan)

        if pname == "ENS_DESC_FLUJO":
            w_d = proc["ens_pesos_desc"]
            turn_m = round(sum(wt * meta_cands[c]["turnover_x_mes"] for c, wt in w_d.items()), 2) if w_d else 0.0
        else:
            sel_act = [x["elegidos"] for x in proc["wf_seleccion_mensual"] if x["elegidos"]]
            turn_m = round(float(np.mean([sum(wt * meta_cands[c]["turnover_x_mes"] for c, wt in w.items()) for w in sel_act])), 2) if sel_act else 0.0

        pruebas[pname] = {
            "turnover_x_mes": turn_m,
            "top5_days_share_DESC": round(_top5_share(s20[blq == "DESC"]), 3),
            "beta_BTC": _beta_btc(s20[mask_dr], btc_eval[mask_dr]),
            "corr_XSMOM": _corr_mensual(s20[mask_dr], refs.get("XSMOM")),
            "corr_OFI1": _corr_mensual(s20[mask_dr], refs.get("OFI1")),
            "corr_CM4": _corr_mensual(s20[mask_dr], refs.get("CM4")),
            "por_costo": bps_stats,
        }

    nombres_p = ["WF_BUILDER_FLUJO", "ENS_DESC_FLUJO"]
    pvals = [pruebas[n]["por_costo"]["bps_20"]["DESC_REP"]["p_una_cola"] for n in nombres_p]
    qvals = _bh_qvalues(pvals)
    for n, qv in zip(nombres_p, qvals):
        pruebas[n]["q_BH_bps20"] = qv

    # Resumen diagnostico de los 18 candidatos (20 bps) sin filtrar ni inflar N
    cand_res = {}
    for c in sorted(daily_by_bps[20].columns):
        s20 = daily_by_bps[20][c]
        s5 = daily_by_bps[5][c]
        s0 = daily_by_bps[0][c]
        cand_res[c] = {
            "turnover_x_mes": meta_cands[c]["turnover_x_mes"],
            "delist_hits": meta_cands[c]["delist_hits"],
            "top5_days_share_DESC": round(_top5_share(s20[blq == "DESC"]), 3),
            "DESC_20": stats_serie(s20[blq == "DESC"]),
            "REP_20": stats_serie(s20[blq == "REP"]),
            "DR_20": stats_serie(s20[mask_dr]),
            "DR_5": stats_serie(s5[mask_dr]),
            "DR_0": stats_serie(s0[mask_dr]),
            "corr_OFI1": _corr_mensual(s20[mask_dr], refs.get("OFI1")),
            "corr_CM4": _corr_mensual(s20[mask_dr], refs.get("CM4")),
            "corr_XSMOM": _corr_mensual(s20[mask_dr], refs.get("XSMOM")),
        }

    # Custodia estricta: todo fuera de DESC/REP va como NaN al exportar
    series_export.loc[~mask_dr] = np.nan
    series_export.to_csv(OUT / "SERIES_DESC_REP.csv.gz")

    wf20 = pruebas["WF_BUILDER_FLUJO"]["por_costo"]["bps_20"]
    ens20 = pruebas["ENS_DESC_FLUJO"]["por_costo"]["bps_20"]
    confirma = any(
        pruebas[n]["q_BH_bps20"] <= 0.10
        and pruebas[n]["por_costo"]["bps_20"]["REP"]["sharpe"] > 0.0
        and pruebas[n]["top5_days_share_DESC"] < 0.65
        for n in nombres_p
    ) and proc["p_placebo_wf"] <= 0.10

    veredicto = "CONFIRMA" if confirma else (
        "EN_SEGUIMIENTO"
        if (ens20["DESC_REP"]["sharpe"] > 0.5 and ens20["REP"]["sharpe"] > 0.0)
        or (wf20["DESC_REP"]["sharpe"] > 0.5 and wf20["REP"]["sharpe"] > 0.0)
        else "NO_CONFIRMA"
    )

    out_json = {
        "n_coins": paneles["n_coins"],
        "n_ofi": paneles["n_ofi"],
        "veredicto": veredicto,
        "p_placebo_wf": proc["p_placebo_wf"],
        "placebo_wf_sh_dr": proc["placebo_wf_sh_dr"],
        "ens_pesos_desc": proc["ens_pesos_desc"],
        "wf_seleccion_mensual": proc["wf_seleccion_mensual"],
        "pruebas": pruebas,
        "candidatos": cand_res,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# CRIPTO_BUILDER_FLUJO: Mini-Builder Causal de Flujo de Órdenes No-OHLC (resultado, 2026-12-05)",
        "",
        f"Estado: RESULTADO — EF2 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH en `TRIAL_REGISTRY_GLOBAL.jsonl`, veredicto **`{veredicto}`**). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS (`NaN`).**",
        "",
        f"- Universo cargado: `{paneles['n_coins']}` perpetuos PIT + `{paneles['n_ofi']}` con flujo `klines/1d` (`{time.time() - t0:.1f}s`).",
        f"- **`p_placebo_wf` (`20` semillas de inversión mensual):** `{proc['p_placebo_wf']}` (mediana placebo DR Sharpe `{round(float(np.median(proc['placebo_wf_sh_dr'])), 3)}`).",
        f"- **Pesos congelados `ENS_DESC_FLUJO` (entrenados solo en `DESC`):** `{proc['ens_pesos_desc']}`.",
        "",
        "## 1. Pruebas primarias (`20 bps RT + funding`, BH `2` pruebas)",
        "",
        "| Proceso (`20 bps + funding`) | Rot/m | `DESC Sh / t` | `REP Sh / t` | `DR Sh / t` | `p` / `q_BH` | `corr OFI1` | `corr CM4` | `corr XSMOM` | `top5 D` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for n in nombres_p:
        p = pruebas[n]
        b20 = p["por_costo"]["bps_20"]
        md.append(
            f"| **`{n}`** | `{p['turnover_x_mes']}x` | `{b20['DESC']['sharpe']} / {b20['DESC']['t_mes']}` | "
            f"`{b20['REP']['sharpe']} / {b20['REP']['t_mes']}` | **`{b20['DESC_REP']['sharpe']} / {b20['DESC_REP']['t_mes']}`** | "
            f"`{b20['DESC_REP']['p_una_cola']} / {p['q_BH_bps20']}` | `{p['corr_OFI1']}` | `{p['corr_CM4']}` | `{p['corr_XSMOM']}` | `{p['top5_days_share_DESC']}` |"
        )

    md.extend([
        "",
        "## 2. Sensibilidad a costos / ejecución límite vs mercado (`DESC+REP` Sharpe / USD mes)",
        "",
        "| Proceso | `0 bps` (límite teórico) | `5 bps` (Lighter / Post-Only) | `10 bps` (Binance BNB / HL maker) | `20 bps` (Taker base) | `40 bps` (Estrés) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ])
    for n in nombres_p:
        c = pruebas[n]["por_costo"]
        md.append(
            "| **`{n}`** | `{s0} / ${u0}` | `{s5} / ${u5}` | `{s10} / ${u10}` | `{s20} / ${u20}` | `{s40} / ${u40}` |".format(
                n=n,
                s0=c["bps_0"]["DESC_REP"]["sharpe"], u0=c["bps_0"]["DESC_REP"]["usd_mes"],
                s5=c["bps_5"]["DESC_REP"]["sharpe"], u5=c["bps_5"]["DESC_REP"]["usd_mes"],
                s10=c["bps_10"]["DESC_REP"]["sharpe"], u10=c["bps_10"]["DESC_REP"]["usd_mes"],
                s20=c["bps_20"]["DESC_REP"]["sharpe"], u20=c["bps_20"]["DESC_REP"]["usd_mes"],
                s40=c["bps_40"]["DESC_REP"]["sharpe"], u40=c["bps_40"]["DESC_REP"]["usd_mes"],
            )
        )

    md.extend([
        "",
        "## 3. Catálogo de 18 candidatos del builder (diagnóstico a `20 bps` vs `5 bps`)",
        "",
        "| Candidato | Rot/m | `DESC 20bps` | `REP 20bps` | `DR 20bps` | `DR 5bps` | `DR 0bps` | `corr OFI1` | `corr CM4` | `top5 D` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    ranked_c = sorted(cand_res.items(), key=lambda kv: kv[1]["DESC_20"]["sharpe"], reverse=True)
    for cname, d in ranked_c:
        md.append(
            f"| `{cname}` | `{d['turnover_x_mes']}x` | `{d['DESC_20']['sharpe']}` | `{d['REP_20']['sharpe']}` | "
            f"`{d['DR_20']['sharpe']}` | `{d['DR_5']['sharpe']}` | `{d['DR_0']['sharpe']}` | "
            f"`{d['corr_OFI1']}` | `{d['corr_CM4']}` | `{d['top5_days_share_DESC']}` |"
        )

    md.extend([
        "",
        "Diagnóstico de grilla: catálogo fijo de `18` combinaciones de bloques atómicos no-OHLC (`2` pruebas primarias con control de selección causal + `20` placebos).",
        f"Episodios: evaluado estrictamente en `DESC` (`39m`) + `REP` (`12m`); `HOLDOUT A5` (`18m`) sellado en `NaN`.",
        "",
        f"**Aporte al referente:** valida si un builder causal de microestructura de flujo supera `20 bps RT` y `5 bps RT` (ejecución maker) con ortogonalidad respecto a `OFI1` y `CM4` antes de comprometer el holdout.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Listo CRIPTO_BUILDER_FLUJO [{veredicto}] en {time.time() - t0:.1f}s -> p_placebo={proc['p_placebo_wf']}")
    print("WF_BUILDER_FLUJO:", json.dumps(pruebas["WF_BUILDER_FLUJO"]["por_costo"]["bps_20"]))
    print("ENS_DESC_FLUJO:", json.dumps(pruebas["ENS_DESC_FLUJO"]["por_costo"]["bps_20"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
