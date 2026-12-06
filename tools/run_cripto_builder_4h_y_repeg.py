#!/usr/bin/env python3
"""Runner pre-registrado de CRIPTO_BUILDER_FLUJO_4H (EF2) + auditoria Re-Peg Dinamico 15m.

Pre-registro: docs/research/cripto_builder_4h_20261205/PREREGISTRO.md (2 pruebas BH).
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
from edgelab.cripto_builder_4h import (  # noqa: E402
    FAMILIAS_4H,
    cargar_paneles_4h_pit,
    ejecutar_builder_4h,
)
from edgelab.cripto_builder_flujo import _top5_share  # noqa: E402
from edgelab.cripto_ejecucion_intradia import (  # noqa: E402
    auditar_repeg_postonly_15m,
    cargar_klines_15m_calib,
)
from edgelab.holdout import exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402
from run_cripto_builder_flujo import _corr_mensual  # noqa: E402
from run_mini_builder_stop_v4 import _bh_q  # noqa: E402

PRE = "docs/research/cripto_builder_4h_20261205/PREREGISTRO.md"
OUT = ROOT / "docs/research/cripto_builder_4h_20261205"
OUT.mkdir(parents=True, exist_ok=True)


def _strip(d: dict) -> dict:
    return {k: v for k, v in d.items() if k != "pnl_dr"}


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()

    bars_15m = cargar_klines_15m_calib()
    repeg_15m = auditar_repeg_postonly_15m(bars_15m, caps_bps=(10.0, 15.0, 25.0))

    paneles = cargar_paneles_4h_pit()
    res = ejecutar_builder_4h(paneles, min_train_m=12, min_sh=0.20, n_placebo=20, seed=42)

    idx_eval = res["idx_eval"]
    blq = res["blq"]
    mask_dr = res["mask_dr"]

    exigir_sin_holdout_no_abierto(
        idx_eval[mask_dr].strftime("%Y%m%d").astype(int).tolist(),
        "CRIPTO_BUILDER_FLUJO_4H",
    )

    p_1d = ROOT / "docs/research/cripto_builder_v2_20261205/SERIES_DESC_REP.csv.gz"
    s1d_df = pd.read_csv(p_1d, index_col=0, parse_dates=True).reindex(idx_eval) if p_1d.exists() else pd.DataFrame(index=idx_eval)
    ref_1d = s1d_df["V2_ENS_FAMILIA_NET_taker"] if "V2_ENS_FAMILIA_NET_taker" in s1d_df else None
    ref_1d_m = ref_1d.dropna().groupby(ref_1d.dropna().index.to_period("M")).sum() if ref_1d is not None else None

    evals = res["evals"]
    primarias = ("H4_WF_FAMILIA_NET", "H4_ENS_FAMILIA_NET")
    pvals = [evals[n]["binance_taker"]["DESC_REP"]["p_una_cola"] for n in primarias]
    qvals = _bh_q(pvals)

    series_export = pd.DataFrame(index=idx_eval)
    pruebas_res = {}
    for idx_n, pname in enumerate(primarias):
        bt = evals[pname]["binance_taker"]
        s_dr = bt["pnl_dr"]
        series_export[f"{pname}_taker"] = s_dr.where(mask_dr, np.nan)
        series_export[f"{pname}_bnb_po"] = evals[pname]["binance_bnb_postonly"]["pnl_dr"].where(mask_dr, np.nan)

        combo_50 = {}
        if ref_1d is not None:
            comb = (0.5 * ref_1d + 0.5 * s_dr).where(mask_dr, np.nan)
            combo_50 = {
                "DESC": stats_serie(comb[blq == "DESC"]),
                "REP": stats_serie(comb[blq == "REP"]),
                "DESC_REP": stats_serie(comb[mask_dr]),
            }

        pruebas_res[pname] = {
            "q_BH_taker": round(float(qvals[idx_n]), 4),
            "top5_days_share_DESC": round(_top5_share(s_dr[blq == "DESC"]), 3),
            "corr_mensual_1D_V2_ENS": _corr_mensual(s_dr[mask_dr], ref_1d_m),
            "combo_50_1D_50_4H": combo_50,
            "por_perfil": {pf: _strip(d) for pf, d in evals[pname].items()},
        }

    series_export.loc[~mask_dr] = np.nan
    series_export.to_csv(OUT / "SERIES_DESC_REP.csv.gz")

    wf_t = evals["H4_WF_FAMILIA_NET"]["binance_taker"]
    ens_t = evals["H4_ENS_FAMILIA_NET"]["binance_taker"]
    confirma = any(
        pruebas_res[n]["q_BH_taker"] <= 0.10
        and evals[n]["binance_taker"]["REP"]["sharpe"] > 0.0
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
            "corr_mensual_1D_V2_ENS": _corr_mensual(s_c[mask_dr], ref_1d_m),
        }

    out_json = {
        "n_coins": paneles["n_coins"],
        "n_bars_4h": len(paneles["C"]),
        "veredicto": veredicto,
        "p_placebo_wf": res["p_placebo_wf"],
        "placebo_wf_sh_dr": res["placebo_wf_sh_dr"],
        "ens_pesos_desc": res["ens_pesos_desc"],
        "repeg_15m": repeg_15m,
        "pruebas": pruebas_res,
        "candidatos": cand_json,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# CRIPTO_BUILDER_FLUJO_4H: Builder Cripto 4H PIT + Re-Peg Dinámico 15m (resultado, 2026-12-05)",
        "",
        f"Estado: RESULTADO — EF2 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH en `TRIAL_REGISTRY_GLOBAL.jsonl`, veredicto **`{veredicto}`**). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS (`NaN`).**",
        "",
        f"- Universo `4H` PIT: `{paneles['n_coins']}` perpetuos × `{len(paneles['C'])}` barras (`{time.time() - t0:.1f}s`).",
        f"- **`p_placebo_wf` (`20` semillas WF 4H):** `{res['p_placebo_wf']}` (mediana placebo DR Sharpe `{round(float(np.median(res['placebo_wf_sh_dr'])), 3)}`).",
        f"- **Pesos congelados `H4_ENS_FAMILIA_NET` en `DESC`:** `{res['ens_pesos_desc']}`.",
        "",
        "## 1. Pruebas primarias `4H` (`binance_taker`, BH `2` pruebas) y diversificación vs `1D`",
        "",
        "| Proceso (`4H`, `binance_taker`) | Rot/m | `bps RT` | `DESC Sh/t` | `REP Sh/t` | `DR Sh/t` | `q_BH` | `corr 1D V2_ENS` | `50% 1D + 50% 4H DR` | `top5 D` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for pname in primarias:
        pr = pruebas_res[pname]
        bt = pr["por_perfil"]["binance_taker"]
        c50 = pr["combo_50_1D_50_4H"].get("DESC_REP", {})
        c50_str = f"`{c50.get('sharpe', '—')} / {c50.get('t_mes', '—')}`" if c50 else "`—`"
        md.append(
            f"| **`{pname}`** | `{bt['turnover_x_mes']}x` | `{bt['avg_cost_bps_rt']}` | "
            f"`{bt['DESC']['sharpe']} / {bt['DESC']['t_mes']}` | `{bt['REP']['sharpe']} / {bt['REP']['t_mes']}` | "
            f"**`{bt['DESC_REP']['sharpe']} / {bt['DESC_REP']['t_mes']}`** | `{pr['q_BH_taker']}` | "
            f"`{pr['corr_mensual_1D_V2_ENS']}` | {c50_str} | `{pr['top5_days_share_DESC']}` |"
        )

    md.extend([
        "",
        "## 2. Sensibilidad por Venue en `4H` (`$10k`)",
        "",
        "| Proceso `4H` | `binance_taker` (Sh / bps) | `binance_bnb_po` (Sh / bps) | `lighter_po` (Sh / bps) | `stress_40bps` (Sh / bps) |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    for pname in primarias:
        pp = pruebas_res[pname]["por_perfil"]
        md.append(
            f"| **`{pname}`** | `{pp['binance_taker']['DESC_REP']['sharpe']}` / `{pp['binance_taker']['avg_cost_bps_rt']}` | "
            f"`{pp['binance_bnb_postonly']['DESC_REP']['sharpe']}` / `{pp['binance_bnb_postonly']['avg_cost_bps_rt']}` | "
            f"`{pp['lighter_postonly']['DESC_REP']['sharpe']}` / `{pp['lighter_postonly']['avg_cost_bps_rt']}` | "
            f"`{pp['stress_40bps']['DESC_REP']['sharpe']}` / `{pp['stress_40bps']['avg_cost_bps_rt']}` |"
        )

    md.extend([
        "",
        "## 3. Catálogo de 8 candidatos `4H` (`binance_taker`, `$10k`)",
        "",
        "| Familia | Candidato `4H` | Rot/m | `DESC Sh` | `REP Sh` | `DR Sh / t` | `MDD intra` | `corr 1D` | `top5 D` |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for fam, miembros in FAMILIAS_4H.items():
        for c in miembros:
            d = cand_json[c]
            md.append(
                f"| `{fam}` | `{c}` | `{d['turnover_x_mes']}x` | `{d['DESC']['sharpe']}` | `{d['REP']['sharpe']}` | "
                f"`{d['DESC_REP']['sharpe']} / {d['DESC_REP']['t_mes']}` | `${d['mdd_intradia_usd']}` | "
                f"`{d['corr_mensual_1D_V2_ENS']}` | `{d['top5_days_share_DESC']}` |"
            )

    md.extend([
        "",
        f"## 4. Auditoría Re-Peg Dinámico `15m` en ventana `60m` (`{repeg_15m['_meta']['n_dias_simbolo']}` días-símbolo `DESC+REP`)",
        "",
        "| Tope `chase` | `% Fill Maker` | `% Corte Temprano` | `Drift Maker (bps)` | `Sel. Adversa 1h (bps)` | `Chase Fallback (bps)` | `Binance BNB RT (bps)` | `Hyperliquid RT (bps)` | `Lighter RT (bps)` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for cap in (10, 15, 25):
        dr = repeg_15m[f"repeg_60m_cap_{cap}bps"]
        md.append(
            f"| **`cap <= {cap} bps`** | `{round(dr['maker_fill_rate']*100, 1)}%` | `{round(dr['pct_cut_early']*100, 1)}%` | "
            f"`{dr['drift_maker_bps']}` | `{dr['adverse_bps_1h']}` | `{dr['chase_fallback_bps']}` | "
            f"`{dr['rt_binance_bnb_bps']}` | `{dr['rt_hyperliquid_bps']}` | `{dr['rt_lighter_bps']}` |"
        )

    md.extend([
        "",
        "Diagnóstico de grilla: `8` candidatos `4H` agrupados en `2` familias (`H4_EFF_ACTIVITY`, `H4_XSMOM_OFI`), `2` pruebas primarias BH con `Signal Netting` y `20` placebos.",
        "Episodios: evaluado estrictamente en `DESC` (`39m`) + `REP` (`12m`); `HOLDOUT A5` (`18m`) sellado en `NaN`.",
        "",
        "**Aporte al referente:** mide si el flujo en marco `4H` supera su mayor rotación y aporta diversificación frente al ensamble `1D`, junto con la eficacia real del `Re-Peg Dinámico 15m` para acotar el *chase*.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Listo CRIPTO_BUILDER_FLUJO_4H [{veredicto}] en {time.time() - t0:.1f}s -> p_placebo={res['p_placebo_wf']}")
    print("H4_WF:", json.dumps(pruebas_res["H4_WF_FAMILIA_NET"]["por_perfil"]["binance_taker"]))
    print("H4_ENS:", json.dumps(pruebas_res["H4_ENS_FAMILIA_NET"]["por_perfil"]["binance_taker"]))
    print("REPEG_15M:", json.dumps({k: v for k, v in repeg_15m.items() if k != "_meta"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
