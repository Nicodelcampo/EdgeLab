#!/usr/bin/env python3
"""Runner pre-registrado de CRIPTO_BUILDER_FLUJO_V2 sobre el Simulador Cripto Realista K28 (EF2).

Pre-registro: docs/research/cripto_builder_v2_20261205/PREREGISTRO.md (`2` pruebas BH en binance_taker).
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

from edgelab.cripto_builder_flujo import _top5_share  # noqa: E402
from edgelab.cripto_builder_v2 import (  # noqa: E402
    FAMILIAS_V2,
    REFERENCIAS_V2,
    cargar_paneles_ohlc_flujo,
    ejecutar_builder_v2,
)
from edgelab.cripto_simulador import PERFILES_VENUE  # noqa: E402
from edgelab.holdout import exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402
from run_cripto_builder_flujo import _beta_btc, _cargar_refs_mensuales, _corr_mensual  # noqa: E402
from run_mini_builder_stop_v4 import _bh_q  # noqa: E402

PRE = "docs/research/cripto_builder_v2_20261205/PREREGISTRO.md"
OUT = ROOT / "docs/research/cripto_builder_v2_20261205"
OUT.mkdir(parents=True, exist_ok=True)


def _strip_series(d: dict) -> dict:
    return {k: v for k, v in d.items() if k not in ("pnl_dr", "stress_dr")}


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()
    paneles = cargar_paneles_ohlc_flujo()
    res = ejecutar_builder_v2(paneles, min_train_m=12, min_sh=0.20, n_placebo=20, seed=42)

    idx_eval = res["idx_eval"]
    blq = res["blq"]
    mask_dr = res["mask_dr"]

    exigir_sin_holdout_no_abierto(
        idx_eval[mask_dr].strftime("%Y%m%d").astype(int).tolist(),
        "CRIPTO_BUILDER_FLUJO_V2",
    )

    refs = _cargar_refs_mensuales()
    btc_eval = paneles["r_safe"]["BTCUSDT"].reindex(idx_eval).where(mask_dr, np.nan) if "BTCUSDT" in paneles["r_safe"] else pd.Series(np.nan, index=idx_eval)

    evals = res["evals"]
    primarias = ("V2_WF_FAMILIA_NET", "V2_ENS_FAMILIA_NET")
    pvals = [evals[n]["por_perfil"]["binance_taker"]["DESC_REP"]["p_una_cola"] for n in primarias]
    qvals = _bh_q(pvals)

    series_export = pd.DataFrame(index=idx_eval)
    pruebas_res = {}
    for idx_n, pname in enumerate(primarias):
        ev_t = evals[pname]["por_perfil"]["binance_taker"]
        s_dr = ev_t["pnl_dr"]
        series_export[f"{pname}_taker"] = s_dr.where(mask_dr, np.nan)
        series_export[f"{pname}_bnb_po"] = evals[pname]["por_perfil"]["binance_bnb_postonly"]["pnl_dr"].where(mask_dr, np.nan)
        series_export[f"{pname}_lighter_po"] = evals[pname]["por_perfil"]["lighter_postonly"]["pnl_dr"].where(mask_dr, np.nan)

        turn_nonet = res["turn_wf_nonet"] if pname == "V2_WF_FAMILIA_NET" else res["turn_ens_nonet"]
        turn_net = ev_t["turnover_x_mes"]
        pruebas_res[pname] = {
            "q_BH_taker": round(float(qvals[idx_n]), 4),
            "top5_days_share_DESC": round(_top5_share(s_dr[blq == "DESC"]), 3),
            "beta_BTC": _beta_btc(s_dr[mask_dr], btc_eval[mask_dr]),
            "corr_CM4": _corr_mensual(s_dr[mask_dr], refs.get("CM4")),
            "corr_OFI1": _corr_mensual(s_dr[mask_dr], refs.get("OFI1")),
            "corr_XSMOM": _corr_mensual(s_dr[mask_dr], refs.get("XSMOM")),
            "ahorro_netting_turnover_x": round(max(0.0, turn_nonet - turn_net), 2),
            "sin_netting_DR": res["wf_no_net_DR"] if pname == "V2_WF_FAMILIA_NET" else res["ens_no_net_DR"],
            "por_perfil": {pf: _strip_series(d) for pf, d in evals[pname]["por_perfil"].items()},
            "por_capital": {
                cap: {pf: _strip_series(d) for pf, d in pmap.items()}
                for cap, pmap in evals[pname]["por_capital"].items()
            },
        }

    refs_res = {}
    for ref in REFERENCIAS_V2:
        ev_t = evals[ref]["por_perfil"]["binance_taker"]
        s_dr = ev_t["pnl_dr"]
        series_export[f"{ref}_taker"] = s_dr.where(mask_dr, np.nan)
        refs_res[ref] = {
            "top5_days_share_DESC": round(_top5_share(s_dr[blq == "DESC"]), 3),
            "por_perfil": {pf: _strip_series(d) for pf, d in evals[ref]["por_perfil"].items()},
            "por_capital": {
                cap: {pf: _strip_series(d) for pf, d in pmap.items()}
                for cap, pmap in evals[ref]["por_capital"].items()
            },
        }

    series_export.loc[~mask_dr] = np.nan
    series_export.to_csv(OUT / "SERIES_DESC_REP.csv.gz")

    wf_t = evals["V2_WF_FAMILIA_NET"]["por_perfil"]["binance_taker"]
    ens_t = evals["V2_ENS_FAMILIA_NET"]["por_perfil"]["binance_taker"]
    confirma = any(
        pruebas_res[n]["q_BH_taker"] <= 0.10
        and evals[n]["por_perfil"]["binance_taker"]["REP"]["sharpe"] > 0.0
        and pruebas_res[n]["top5_days_share_DESC"] < 0.65
        for n in primarias
    ) and res["p_placebo_wf"] <= 0.10
    veredicto = "CONFIRMA" if confirma else (
        "EN_SEGUIMIENTO"
        if (ens_t["DESC_REP"]["sharpe"] > 0.5 and ens_t["REP"]["sharpe"] > 0.0)
        or (wf_t["DESC_REP"]["sharpe"] > 0.5 and wf_t["REP"]["sharpe"] > 0.0)
        else "NO_CONFIRMA"
    )

    cand_json = {}
    for cname, cm in res["cand_meta"].items():
        s_c = res["cand_d_taker"][cname]
        cand_json[cname] = {
            **cm,
            "top5_days_share_DESC": round(_top5_share(s_c[blq == "DESC"]), 3),
            "corr_CM4": _corr_mensual(s_c[mask_dr], refs.get("CM4")),
            "corr_OFI1": _corr_mensual(s_c[mask_dr], refs.get("OFI1")),
        }

    out_json = {
        "n_coins": paneles["n_coins"],
        "n_ofi": paneles["n_ofi"],
        "veredicto": veredicto,
        "p_placebo_wf": res["p_placebo_wf"],
        "placebo_wf_sh_dr": res["placebo_wf_sh_dr"],
        "ens_pesos_desc": res["ens_pesos_desc"],
        "wf_seleccion_mensual": res["wf_seleccion_mensual"],
        "pruebas": pruebas_res,
        "referencias": refs_res,
        "candidatos": cand_json,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# CRIPTO_BUILDER_FLUJO_V2: Builder v2 + Simulador Realista K28 (resultado, 2026-12-05)",
        "",
        f"Estado: RESULTADO — EF2 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH en `TRIAL_REGISTRY_GLOBAL.jsonl`, veredicto **`{veredicto}`**). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS (`NaN`).**",
        "",
        f"- Universo cargado: `{paneles['n_coins']}` perpetuos PIT OHLVC + `{paneles['n_ofi']}` con flujo (`{time.time() - t0:.1f}s`).",
        f"- **`p_placebo_wf` (`20` semillas WF por familias):** `{res['p_placebo_wf']}` (mediana placebo DR Sharpe `{round(float(np.median(res['placebo_wf_sh_dr'])), 3)}`).",
        f"- **Pesos congelados `V2_ENS_FAMILIA_NET` en `DESC`:** `{res['ens_pesos_desc']}`.",
        "",
        "## 1. Pruebas primarias (`binance_taker`, BH `2` pruebas) + Ahorro de Signal Netting",
        "",
        "| Proceso (`binance_taker`) | Rot net vs sin-net | `bps RT` | `DESC Sh/t` | `REP Sh/t` | `DR Sh/t` | `Sin-Net Sh` | `p` / `q_BH` | `MDD intra` / `MaxSqueeze` | `top5 D` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for pname in primarias:
        pr = pruebas_res[pname]
        bt = pr["por_perfil"]["binance_taker"]
        turn_nonet = res["turn_wf_nonet"] if pname == "V2_WF_FAMILIA_NET" else res["turn_ens_nonet"]
        md.append(
            f"| **`{pname}`** | `{bt['turnover_x_mes']}x` vs `{turn_nonet}x` | `{bt['avg_cost_bps_rt']}` | "
            f"`{bt['DESC']['sharpe']} / {bt['DESC']['t_mes']}` | `{bt['REP']['sharpe']} / {bt['REP']['t_mes']}` | "
            f"**`{bt['DESC_REP']['sharpe']} / {bt['DESC_REP']['t_mes']}`** | `{pr['sin_netting_DR']['sharpe']}` | "
            f"`{bt['DESC_REP']['p_una_cola']} / {pr['q_BH_taker']}` | `${bt['mdd_intradia_usd']}` / `${bt['max_squeeze_usd']}` | `{pr['top5_days_share_DESC']}` |"
        )

    md.extend([
        "",
        "## 2. Simulación realista por Venue (`Post-Only` atraviesa + fallback TWAP vs `Taker`)",
        "",
        "| Estrategia ($10k) | `binance_taker` (Sh / bps) | `binance_bnb_po` (Sh / %fill / bps) | `hyperliquid_po` (Sh / %fill / bps) | `lighter_po` (Sh / %fill / bps) | `stress_40bps` (Sh / bps) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ])
    for nombre in list(primarias) + list(REFERENCIAS_V2):
        pp = evals[nombre]["por_perfil"]
        def _fmt(pf: str, with_fill: bool = True) -> str:
            d = pp[pf]
            if with_fill:
                return f"`{d['DESC_REP']['sharpe']}` / `{round(d['maker_fill_rate']*100,1)}%` / `{d['avg_cost_bps_rt']}`"
            return f"`{d['DESC_REP']['sharpe']}` / `{d['avg_cost_bps_rt']}`"

        md.append(
            f"| **`{nombre}`** | {_fmt('binance_taker', False)} | {_fmt('binance_bnb_postonly')} | "
            f"{_fmt('hyperliquid_postonly')} | {_fmt('lighter_postonly')} | {_fmt('stress_40bps', False)} |"
        )

    md.extend([
        "",
        "## 3. Curva de Capacidad en Capital (`Sharpe DR / bps RT` según tamaño de cuenta)",
        "",
        "| Estrategia | `$10k` (Taker / BNB PO) | `$100k` (Taker / BNB PO) | `$500k` (Taker / BNB PO) | `$2M` (Taker / BNB PO) |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    for nombre in list(primarias) + list(REFERENCIAS_V2):
        pc = evals[nombre]["por_capital"]
        cols_cap = []
        for cap in ("10000", "100000", "500000", "2000000"):
            dt = pc[cap]["binance_taker"]
            dp = pc[cap]["binance_bnb_postonly"]
            cols_cap.append(f"`{dt['DESC_REP']['sharpe']}` ({dt['avg_cost_bps_rt']}b) / `{dp['DESC_REP']['sharpe']}` ({dp['avg_cost_bps_rt']}b)")
        md.append(f"| **`{nombre}`** | " + " | ".join(cols_cap) + " |")

    md.extend([
        "",
        "## 4. Catálogo limpio de 12 candidatos v2 (`binance_taker`, `$10k`)",
        "",
        "| Familia | Candidato | Rot/m | `DESC Sh` | `REP Sh` | `DR Sh / t` | `MDD intra` | `corr CM4` | `top5 D` |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for fam, miembros in FAMILIAS_V2.items():
        for c in miembros:
            d = cand_json[c]
            md.append(
                f"| `{fam}` | `{c}` | `{d['turnover_x_mes']}x` | `{d['DESC']['sharpe']}` | `{d['REP']['sharpe']}` | "
                f"`{d['DESC_REP']['sharpe']} / {d['DESC_REP']['t_mes']}` | `${d['mdd_intradia_usd']}` | `{d['corr_CM4']}` | `{d['top5_days_share_DESC']}` |"
            )

    md.extend([
        "",
        "Diagnóstico de grilla: `12` candidatos limpios agrupados en `3` familias económicas (`OFI_TAKER`, `EFF_ACTIVITY`, `XSMOM_FLOW`), `2` pruebas primarias BH con Signal Netting en simulador K28 y `20` placebos.",
        "Episodios: evaluado estrictamente en `DESC` (`39m`) + `REP` (`12m`); `HOLDOUT A5` (`18m`) sellado en `NaN`.",
        "",
        "**Aporte al referente:** integra por primera vez un Simulador Cripto K28 realista (spread ADV20, impacto `sqrt`, fills `Post-Only` conservadores, riesgo `H/L`) con un Builder v2 libre de inversión de signo y con Signal Netting real.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Listo CRIPTO_BUILDER_FLUJO_V2 [{veredicto}] en {time.time() - t0:.1f}s -> p_placebo={res['p_placebo_wf']}")
    print("V2_WF_FAMILIA_NET:", json.dumps(pruebas_res["V2_WF_FAMILIA_NET"]["por_perfil"]["binance_taker"]))
    print("V2_ENS_FAMILIA_NET:", json.dumps(pruebas_res["V2_ENS_FAMILIA_NET"]["por_perfil"]["binance_taker"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
