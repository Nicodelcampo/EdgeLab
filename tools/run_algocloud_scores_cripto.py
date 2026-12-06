#!/usr/bin/env python3
"""Runner EF2 de ALGOCLOUD_SCORES_CRIPTO (6 arquetipos SCORES AlgoCloud en Cripto PIT 1D).

Pre-registro: docs/research/algocloud_scores_cripto_20261206/PREREGISTRO.md (6 pruebas BH, q <= 0.10).
Evalua unicamente `DESC` (39m) y `REP` (12m) en `binance_taker` ($10k); `HOLDOUT A5` y >= 2026-10-01 sellados.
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
from edgelab.cripto_algocloud_scores import NOMBRES_SCORES_ALGOCLOUD, evaluar_scores_algocloud  # noqa: E402
from edgelab.cripto_builder_v2 import cargar_paneles_ohlc_flujo  # noqa: E402
from edgelab.holdout import exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402
from run_cripto_builder_flujo import _bh_qvalues  # noqa: E402

PRE = "docs/research/algocloud_scores_cripto_20261206/PREREGISTRO.md"
OUT = ROOT / "docs/research/algocloud_scores_cripto_20261206"
OUT.mkdir(parents=True, exist_ok=True)


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()

    paneles = cargar_paneles_ohlc_flujo()
    ev = evaluar_scores_algocloud(paneles, fecha_inicio="2021-01-01", perfil="binance_taker", capital_usd=10_000.0)
    mask_dr = ev["mask_dr"]
    fechas_dr = ev["idx_eval"][mask_dr].strftime("%Y%m%d").astype(int).tolist()
    exigir_sin_holdout_no_abierto(fechas_dr, "ALGOCLOUD_SCORES_CRIPTO")

    s_dr = ev["series_dr"].loc[mask_dr]

    # Referencias confirmadas V2_ENS (1D) y H4_ENS (4H) en DESC+REP
    df_v2 = pd.read_csv(ROOT / "docs/research/cripto_builder_v2_20261205/SERIES_DESC_REP.csv.gz", index_col=0, parse_dates=True)
    df_h4 = pd.read_csv(ROOT / "docs/research/cripto_builder_4h_20261205/SERIES_DESC_REP.csv.gz", index_col=0, parse_dates=True)
    v2_ref = df_v2["V2_ENS_FAMILIA_NET_taker"].reindex(s_dr.index)
    h4_ref = df_h4["H4_ENS_FAMILIA_NET_taker"].reindex(s_dr.index)
    st_v2 = stats_serie(v2_ref)

    p_raws = [float(ev["resultados"][n]["DESC_REP"]["p_una_cola"]) for n in NOMBRES_SCORES_ALGOCLOUD]
    q_vals = _bh_qvalues(p_raws)

    tabla: list[dict] = []
    pasa_list: list[str] = []
    for n, q in zip(NOMBRES_SCORES_ALGOCLOUD, q_vals):
        r = ev["resultados"][n]
        sc_ser = s_dr[n]
        corr_d_v2 = round(float(sc_ser.corr(v2_ref)), 3)
        corr_d_h4 = round(float(sc_ser.corr(h4_ref)), 3)
        m_sc = sc_ser.groupby(sc_ser.index.to_period("M")).sum()
        m_v2 = v2_ref.groupby(v2_ref.index.to_period("M")).sum()
        corr_m_v2 = round(float(m_sc.corr(m_v2)), 3)

        # Mezcla 75% V2_ENS + 25% score (en retorno diario igualado por USD base)
        combo_75_25 = 0.75 * v2_ref + 0.25 * sc_ser
        st_combo = stats_serie(combo_75_25)
        delta_sh_combo = round(float(st_combo["sharpe"]) - float(st_v2["sharpe"]), 3)

        sh_desc = float(r["DESC"]["sharpe"])
        sh_rep = float(r["REP"]["sharpe"])
        ok = (
            q <= 0.10
            and sh_desc >= 0.70
            and sh_rep >= 0.50
            and (abs(corr_d_v2) < 0.65 or delta_sh_combo > 0.0)
        )
        if ok:
            pasa_list.append(n)
        tabla.append({
            "nombre": n,
            "DESC": r["DESC"],
            "REP": r["REP"],
            "DESC_REP": r["DESC_REP"],
            "q_bh": round(float(q), 6),
            "turnover_x_mes": r["turnover_x_mes"],
            "delist_hits": r["delist_hits"],
            "corr_diaria_V2_ENS": corr_d_v2,
            "corr_mensual_V2_ENS": corr_m_v2,
            "corr_diaria_H4_ENS": corr_d_h4,
            "combo_75V2_25Score_sharpe": round(float(st_combo["sharpe"]), 3),
            "delta_sharpe_sobre_V2_ENS": delta_sh_combo,
            "confirma_individual": ok,
        })

    veredicto = "CONFIRMA" if pasa_list else "NO_CONFIRMA"
    ev["series_dr"].to_csv(OUT / "SERIES_DESC_REP.csv.gz")

    out_json = {
        "veredicto": veredicto,
        "confirmados": pasa_list,
        "referencia_V2_ENS_DR": st_v2,
        "scores": tabla,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# ALGOCLOUD_SCORES_CRIPTO: 6 Arquetipos Ortogonales `AlgoCloud SCORES` en Cripto PIT 1D (resultado, 2026-12-06)",
        "",
        f"Estado: RESULTADO — EF2 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`6` pruebas BH `q <= 0,10`, veredicto **`{veredicto}`**, corrida `{time.time() - t0:.1f}s`). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS.**",
        "",
        f"- Referencia `V2_ENS_FAMILIA_NET` (`binance_taker`, `$10k`, `DESC+REP 51m`): Sharpe **`{st_v2['sharpe']}`**, `t = {st_v2['t_mes']}`, `MDD = {round(float(st_v2.get('caida_max', 0.0)), 1)} USD`.",
        "",
        "## 1. Resultados Netos en Simulador K28 (`binance_taker`, `DESC+REP 51m`)",
        "",
        "| Score AlgoCloud | Sh `DESC` | Sh `REP` | Sh `DESC+REP` (`t`) | `q_BH` | Turn/m | Corr `1D V2` (`M`) | Corr `4H` | Sh `75%V2+25%S` (Δ vs V2) | Pasa? |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for row in tabla:
        dr = row["DESC_REP"]
        md.append(
            f"| **`{row['nombre']}`** | `{row['DESC']['sharpe']}` | `{row['REP']['sharpe']}` | "
            f"**`{dr['sharpe']}` (`{dr['t_mes']}`)** | `{row['q_bh']}` | `{row['turnover_x_mes']}x` | "
            f"`{row['corr_diaria_V2_ENS']}` (`{row['corr_mensual_V2_ENS']}`) | `{row['corr_diaria_H4_ENS']}` | "
            f"`{row['combo_75V2_25Score_sharpe']}` (`{row['delta_sharpe_sobre_V2_ENS']:+.3f}`) | `{'SI' if row['confirma_individual'] else 'NO'}` |"
        )

    md.extend([
        "",
        f"**Aporte al referente:** evalúa de un solo tiro los `6` arquetipos ortogonales extraídos de los `22` bloques `SCORES` de `AlgoCloud` sobre el universo PIT Cripto `1D` en el simulador realista K28 (`veredicto={veredicto}`).",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Listo ALGOCLOUD_SCORES_CRIPTO [{veredicto}] en {time.time() - t0:.1f}s (V2_ENS ref={st_v2['sharpe']})")
    for row in tabla:
        print(
            f"  {row['nombre']}: DESC={row['DESC']['sharpe']} REP={row['REP']['sharpe']} DR={row['DESC_REP']['sharpe']} "
            f"q={row['q_bh']} | corrV2={row['corr_diaria_V2_ENS']} | combo75/25={row['combo_75V2_25Score_sharpe']} ({row['delta_sharpe_sobre_V2_ENS']:+.3f}) [{row['confirma_individual']}]"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
