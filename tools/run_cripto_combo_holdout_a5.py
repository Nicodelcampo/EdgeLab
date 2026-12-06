#!/usr/bin/env python3
"""Confirmacion unica EF4 de CRIPTO_COMBO_HOLDOUT_A5 en HOLDOUT A5 (18m) + 32m pre-2021 (50m limpios).

Pre-registro: docs/research/cripto_combo_holdout_a5_20261205/PREREGISTRO.md (K27=0.967, 1 prueba).
Apertura registrada en docs/research/HOLDOUT_VENTANAS.jsonl. TERMINAL >= 2026-10-01 SELLADO.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from cripto_pit_v2 import CORTE, stats_serie  # noqa: E402
from edgelab.cripto_builder_4h import (  # noqa: E402
    aplicar_control_squeeze_4h,
    cargar_paneles_4h_pit,
    generar_pesos_4h,
)
from edgelab.cripto_builder_v2 import cargar_paneles_ohlc_flujo, generar_pesos_v2  # noqa: E402
from edgelab.cripto_simulador import simular_cartera_cripto  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402

PRE = "docs/research/cripto_combo_holdout_a5_20261205/PREREGISTRO.md"
OUT = ROOT / "docs/research/cripto_combo_holdout_a5_20261205"
OUT.mkdir(parents=True, exist_ok=True)


def _norm_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _z_from_t(t_val: float) -> float:
    # Misma convencion normal 1-cola usada en stats_serie y cripto_ofi_pre_2017_2020
    return float(t_val)


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()

    v2_json = json.loads((ROOT / "docs/research/cripto_builder_v2_20261205/RESULTADO.json").read_text(encoding="utf-8"))
    h4_json = json.loads((ROOT / "docs/research/cripto_builder_4h_20261205/RESULTADO.json").read_text(encoding="utf-8"))
    w1d_desc = v2_json["ens_pesos_desc"]
    w4h_desc = h4_json["ens_pesos_desc"]

    p1 = cargar_paneles_ohlc_flujo()
    pesos_1d = generar_pesos_v2(p1["C"], p1["QV"], p1["CNT"], p1["TQV"], p1["E_hyst"], p1["inv_vol"])
    W_1d = sum(float(wt) * pesos_1d[c] for c, wt in w1d_desc.items())

    p4 = cargar_paneles_4h_pit()
    pesos_4h = generar_pesos_4h(p4["C"], p4["QV"], p4["CNT"], p4["TQV"], p4["E_hyst"], p4["inv_vol"])
    W_4h_raw = sum(float(wt) * pesos_4h[c] for c, wt in w4h_desc.items())
    W_4h = aplicar_control_squeeze_4h(W_4h_raw, p4["r_safe"], max_w_short=0.125, target_vol_ann=0.35)

    idx_eval = p1["C"].index[(p1["C"].index >= "2021-01-01") & (p1["C"].index < CORTE)]
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_eval], index=idx_eval)
    assert not blq.isin(["TERMINAL"]).any(), "Brecha TERMINAL detectada!"
    exigir_sin_holdout_no_abierto(idx_eval.strftime("%Y%m%d").astype(int).tolist(), "CRIPTO_COMBO_HOLDOUT_A5")

    perfiles = ("binance_taker", "binance_bnb_postonly", "lighter_postonly", "stress_40bps")
    res_perfiles = {}
    export_df = pd.DataFrame(index=idx_eval)
    export_df["bloque"] = blq

    for pf in perfiles:
        sim1 = simular_cartera_cripto(
            p1["O"], p1["H"], p1["L"], p1["C"], p1["QV"], p1["F"],
            W_1d, perfil=pf, capital_usd=10_000.0, dinamico=True, r_override=p1["r_safe"],
        )
        sim4 = simular_cartera_cripto(
            p4["O"], p4["H"], p4["L"], p4["C"], p4["QV"], p4["F"],
            W_4h, perfil=pf, capital_usd=10_000.0, dinamico=True, r_override=p4["r_safe"],
        )
        d1 = sim1["pnl_neto"].reindex(idx_eval).fillna(0.0)
        d4 = sim4["pnl_neto"].resample("D").sum().reindex(idx_eval).fillna(0.0)
        comb = 0.5 * d1 + 0.5 * d4

        export_df[f"combo_50_50_{pf}"] = comb
        if pf == "binance_taker":
            export_df["pata_1d_taker"] = d1
            export_df["pata_4h_sqz_taker"] = d4

        m_ho = blq == "HOLDOUT"
        m_dr = blq.isin(["DESC", "REP"])
        m_all = blq.isin(["DESC", "REP", "HOLDOUT"])
        res_perfiles[pf] = {
            "combo_HOLDOUT_18m": stats_serie(comb[m_ho]),
            "combo_DESC_REP_51m": stats_serie(comb[m_dr]),
            "combo_COMPLETO_69m": stats_serie(comb[m_all]),
            "pata_1d_HOLDOUT_18m": stats_serie(d1[m_ho]),
            "pata_4h_HOLDOUT_18m": stats_serie(d4[m_ho]),
            "bps_rt_1d": sim1["avg_cost_bps_rt"],
            "bps_rt_4h": sim4["avg_cost_bps_rt"],
            "rot_1d": sim1["turnover_x_mes"],
            "rot_4h": sim4["turnover_x_mes"],
            "max_squeeze_1d": sim1["max_squeeze_usd"],
            "max_squeeze_4h": sim4["max_squeeze_usd"],
        }

    # Stouffer combinado: 32m virgenes Spot 2018-2020 + 18m HOLDOUT A5 = 50m limpios
    s1_pre = pd.read_csv(ROOT / "docs/research/cripto_builder_v2_pre2021_20261205/SERIES_PRE2021.csv.gz", index_col=0, parse_dates=True)["V2_ENS_FAMILIA_NET_LS_20"]
    s4_pre = pd.read_csv(ROOT / "docs/research/cripto_builder_4h_pre2021_20261205/SERIES_PRE2021_4H.csv.gz", index_col=0, parse_dates=True)["H4_ENS_SQUEEZE_CTRL_LS_20"]
    pre_comb = (0.5 * s1_pre + 0.5 * s4_pre).dropna()
    st_pre32 = stats_serie(pre_comb)
    st_ho18 = res_perfiles["binance_taker"]["combo_HOLDOUT_18m"]

    z_pre = _z_from_t(st_pre32["t_mes"])
    z_ho = _z_from_t(st_ho18["t_mes"])
    z_stouffer = math.sqrt(32.0 / 50.0) * z_pre + math.sqrt(18.0 / 50.0) * z_ho
    p_stouffer = 1.0 - _norm_cdf(z_stouffer)

    # Retencion de Sharpe: HOLDOUT A5 vs DESC+REP en binance_taker
    sh_dr = float(res_perfiles["binance_taker"]["combo_DESC_REP_51m"]["sharpe"])
    sh_ho = float(st_ho18["sharpe"])
    retencion = round(sh_ho / sh_dr, 3) if abs(sh_dr) > 1e-9 else 0.0

    veredicto = "CONFIRMA" if (p_stouffer <= 0.05 and sh_ho > 0.0) else "NO_CONFIRMA"
    export_df.to_csv(OUT / "SERIES_HOLDOUT_A5.csv.gz")

    out_json = {
        "veredicto": veredicto,
        "pesos_congelados": {"1d": w1d_desc, "4h_sqz": w4h_desc},
        "pre_2018_2020_32m": st_pre32,
        "holdout_a5_18m_taker": st_ho18,
        "z_stouffer_50m": round(z_stouffer, 3),
        "p_stouffer_50m": round(p_stouffer, 6),
        "retencion_ho_vs_dr": retencion,
        "por_perfil": res_perfiles,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# CRIPTO_COMBO_HOLDOUT_A5: Confirmación Única `HOLDOUT A5` + `32m` Pre-2021 (`50m` limpios, resultado, 2026-12-05)",
        "",
        f"Estado: RESULTADO — EF4 lectura única registrada en `HOLDOUT_VENTANAS.jsonl` (`potencia K27 = 0,967`), veredicto **`{veredicto}`**. **`TERMINAL >= 2026-10-01` SELLADO.**",
        "",
        f"- Cartera congelada: `50% 1D V2_ENS_FAMILIA_NET` (`{w1d_desc}`) + `50% 4H H4_ENS_SQUEEZE_CTRL` (`{w4h_desc}`).",
        f"- **Muestra externa combinada (`50m` limpios = `32m` Spot `2018–2020` + `18m` `HOLDOUT A5` `2021–2026`):** `z_Stouffer = {round(z_stouffer, 3)}`, **`p = {round(p_stouffer, 6)}`** (`t_pre32 = {st_pre32['t_mes']}`, `t_HO18 = {st_ho18['t_mes']}`, retención `HO/DR = {retencion:.1%}`).",
        "",
        "## 1. Desempeño del Combo `50/50` (`DESC+REP 51m`, `HOLDOUT A5 18m` y `Completo 69m`)",
        "",
        "| Perfil de ejecución | `DESC+REP 51m Sh / t` | **`HOLDOUT A5 18m Sh / t (p)`** | `Completo 69m Sh / t` | `1D HO Sh` | `4H HO Sh` | `bps 1D / 4H` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for pf in perfiles:
        r = res_perfiles[pf]
        dr = r["combo_DESC_REP_51m"]
        ho = r["combo_HOLDOUT_18m"]
        al = r["combo_COMPLETO_69m"]
        md.append(
            f"| **`{pf}`** | `{dr['sharpe']} / {dr['t_mes']}` | **`{ho['sharpe']} / {ho['t_mes']} ({ho['p_una_cola']})`** | "
            f"`{al['sharpe']} / {al['t_mes']}` | `{r['pata_1d_HOLDOUT_18m']['sharpe']}` | `{r['pata_4h_HOLDOUT_18m']['sharpe']}` | "
            f"`{r['bps_rt_1d']} / {r['bps_rt_4h']}` |"
        )

    md.extend([
        "",
        "## 2. Resumen de los `50` meses totalmente limpios (`2018–2020` Spot + `HOLDOUT A5` `2021–2026`)",
        "",
        "| Tramo limpio | Meses | `USD / mes` (`$10k`) | `Sharpe` | `t` | `p 1-cola` | `% meses +` | `MDD ($)` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        f"| **Pre-2021 Spot `2018-05..2020-12`** | `32` | `${st_pre32['usd_mes']}` | `{st_pre32['sharpe']}` | `{st_pre32['t_mes']}` | `{st_pre32['p_una_cola']}` | `{round(st_pre32['pct_meses_pos']*100, 1)}%` | `${st_pre32['caida_max']}` |",
        f"| **`HOLDOUT A5` Perp PIT (`binance_taker`)** | `18` | `${st_ho18['usd_mes']}` | `{st_ho18['sharpe']}` | `{st_ho18['t_mes']}` | `{st_ho18['p_una_cola']}` | `{round(st_ho18['pct_meses_pos']*100, 1)}%` | `${st_ho18['caida_max']}` |",
        f"| **Combinado Stouffer (`50m`)** | `50` | — | — | `z={round(z_stouffer, 3)}` | **`{round(p_stouffer, 6)}`** | — | — |",
        "",
        "Diagnóstico de grilla: cero grilla (`1` cartera congelada sin tocar parámetros).",
        "Episodios: `HOLDOUT A5` (`18m` 2021–2026-09) leído una sola vez tras apertura oficial K27; `TERMINAL >= 2026-10-01` intacto.",
        "",
        "**Aporte al referente:** somete a la cartera cripto `50% 1D + 50% 4H` a su confirmación definitiva EF4 (`50m` externos limpios, `potencia = 0,967`) manteniendo sellado el holdout terminal.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Listo CRIPTO_COMBO_HOLDOUT_A5 [{veredicto}] en {time.time() - t0:.1f}s -> z_Stouffer={round(z_stouffer, 3)} (p={round(p_stouffer, 6)})")
    print("HOLDOUT 18m taker:", json.dumps(st_ho18))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
