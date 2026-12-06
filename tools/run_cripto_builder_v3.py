#!/usr/bin/env python3
"""Runner EF2/EF3 de CRIPTO_BUILDER_V3 (1D+4H con AroonOsc + -NATR20 + Signal Netting y Spot 2018-2020).

Pre-registro: docs/research/cripto_builder_v3_20261206/PREREGISTRO.md (3 pruebas BH, q <= 0.10).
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

from edgelab.cripto_builder_4h import cargar_paneles_4h_pit  # noqa: E402
from edgelab.cripto_builder_v2 import cargar_paneles_ohlc_flujo  # noqa: E402
from edgelab.cripto_builder_v3 import evaluar_cripto_v3_dr, evaluar_cripto_v3_spot_pre2021  # noqa: E402
from edgelab.holdout import exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402
from run_cripto_builder_flujo import _bh_qvalues  # noqa: E402

PRE = "docs/research/cripto_builder_v3_20261206/PREREGISTRO.md"
OUT = ROOT / "docs/research/cripto_builder_v3_20261206"
OUT.mkdir(parents=True, exist_ok=True)


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()

    p1d = cargar_paneles_ohlc_flujo()
    p4h = cargar_paneles_4h_pit()
    ev_dr = evaluar_cripto_v3_dr(p1d, p4h)

    mask_dr = ev_dr["mask_dr"]
    fechas_dr = ev_dr["idx_eval"][mask_dr].strftime("%Y%m%d").astype(int).tolist()
    exigir_sin_holdout_no_abierto(fechas_dr, "CRIPTO_BUILDER_V3")

    spot_res = evaluar_cripto_v3_spot_pre2021()

    tk = ev_dr["por_perfil"]["binance_taker"]
    pruebas = ("V3_1D_AROON_NATR_NET", "V3_4H_AROON_SQZ_NET", "V3_COMBO_1D_4H")
    p_raws = [float(tk[k]["DESC_REP"]["p_una_cola"]) for k in pruebas]
    q_vals = _bh_qvalues(p_raws)
    bh_map = {k: round(float(q), 6) for k, q in zip(pruebas, q_vals)}

    sh_v3_dr = float(tk["V3_COMBO_1D_4H"]["DESC_REP"]["sharpe"])
    sh_v2_dr = float(tk["V2_COMBO_1D_4H"]["DESC_REP"]["sharpe"])
    mdd_v3_dr = abs(float(tk["V3_COMBO_1D_4H"]["DESC_REP"].get("caida_max", 1e9)))
    mdd_v2_dr = abs(float(tk["V2_COMBO_1D_4H"]["DESC_REP"].get("caida_max", 1e9)))

    sp_combo = spot_res["reglas"]["V3_COMBO_1D_4H_PRE2021"]["LS_32m_20bps"]
    ok_dr = bh_map["V3_COMBO_1D_4H"] <= 0.10 and (sh_v3_dr >= sh_v2_dr or mdd_v3_dr < mdd_v2_dr)
    ok_spot = float(sp_combo["sharpe"]) >= 1.0 and float(sp_combo["t_mes"]) >= 1.65
    veredicto = "CONFIRMA" if (ok_dr and ok_spot) else "NO_CONFIRMA"

    ev_dr["series_export"].to_csv(OUT / "SERIES_DESC_REP.csv.gz")
    spot_res["series_pre"].to_csv(OUT / "SERIES_PRE2021.csv.gz")

    out_json = {
        "veredicto": veredicto,
        "bh_q_binance_taker": bh_map,
        "ok_dr": ok_dr,
        "ok_spot": ok_spot,
        "netting_ahorro": ev_dr["netting_ahorro"],
        "por_perfil": ev_dr["por_perfil"],
        "capacidad": ev_dr["capacidad"],
        "spot_pre2021": {k: v for k, v in spot_res.items() if k != "series_pre"},
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# CRIPTO_BUILDER_V3: Cripto v3 (`1D + 4H + AroonOsc + -NATR20 + Signal Netting`) (resultado, 2026-12-06)",
        "",
        f"Estado: RESULTADO — EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`3` pruebas BH `q <= 0,10`, veredicto **`{veredicto}`**, corrida `{time.time() - t0:.1f}s`). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS.**",
        "",
        "## 1. Perps PIT `DESC+REP` (`51m`, `binance_taker`, `$10k`): `V3` vs Baseline `V2`",
        "",
        "| Modelo | Sh `DESC` | Sh `REP` | Sh `DESC+REP` (`t`) | `q_BH` | `MDD USD` (`Intra`) | `Turn/m` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for k in ("V3_1D_AROON_NATR_NET", "V3_1D_AROON_ONLY_NET", "V2_1D_BASE", "V3_4H_AROON_SQZ_NET", "V2_4H_SQZ_BASE", "V3_COMBO_1D_4H", "V2_COMBO_1D_4H"):
        d = tk[k]
        dr = d["DESC_REP"]
        q_s = str(bh_map.get(k, "-"))
        turn_s = f"{d['turnover_x_mes']}x" if "turnover_x_mes" in d else "-"
        md.append(
            f"| **`{k}`** | `{d['DESC']['sharpe']}` | `{d['REP']['sharpe']}` | "
            f"**`{dr['sharpe']}` (`{dr['t_mes']}`)** | `{q_s}` | "
            f"`{round(float(dr.get('caida_max', 0.0)), 1)}` (`{d.get('mdd_intradia_usd', '-')}`) | `{turn_s}` |"
        )

    na = ev_dr["netting_ahorro"]
    md.extend([
        "",
        f"- **Ahorro `Signal Netting`:** `1D` `{na['turn_1d_sin_net']}x → {na['turn_1d_con_net']}x/m`; `4H` `{na['turn_4h_sin_net']}x → {na['turn_4h_con_net']}x/m`.",
        "",
        "## 2. Perfiles de Ejecución (`Re-Peg 60m` / `40 bps`) y Capacidad `V3_COMBO_1D_4H` vs `V2_COMBO`",
        "",
        "| Perfil (`$10k`) | `V3_COMBO` Sh DR (`t`) | `V2_COMBO` Sh DR (`t`) | `V3_1D` Costo `bps RT` | `V3_4H` Costo `bps RT` |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    for pf in ("binance_taker", "binance_bnb_po_60m", "lighter_po_60m", "stress_40bps"):
        p_d = ev_dr["por_perfil"][pf]
        v3d = p_d["V3_COMBO_1D_4H"]["DESC_REP"]
        v2d = p_d["V2_COMBO_1D_4H"]["DESC_REP"]
        md.append(
            f"| `{pf}` | **`{v3d['sharpe']}` (`{v3d['t_mes']}`)** | `{v2d['sharpe']}` (`{v2d['t_mes']}`) | "
            f"`{p_d['V3_1D_AROON_NATR_NET']['avg_cost_bps_rt']}` | `{p_d['V3_4H_AROON_SQZ_NET']['avg_cost_bps_rt']}` |"
        )

    md.extend([
        "",
        "## 3. Muestra Externa Virgen Binance Spot `2018-05 → 2020-12` (`32m`, sin re-optimizar)",
        "",
        "| Modelo (`Spot 2018–2020`) | `L/S 32m (20 bps)` (`t`) | `L/S 40 bps` | `L_only exceso` | `Post-Margen 17m` |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    sr = spot_res["reglas"]
    for k in ("V3_1D_PRE2021", "V3_4H_PRE2021", "V3_COMBO_1D_4H_PRE2021", "V2_COMBO_1D_4H_PRE2021"):
        rk = sr[k]
        ls20 = rk["LS_32m_20bps"]
        ls40 = rk["LS_32m_40bps"]["sharpe"] if "LS_32m_40bps" in rk else "-"
        lex = rk["L_only_exceso_32m"]["sharpe"] if "L_only_exceso_32m" in rk else "-"
        pm = rk["LS_post_margen_17m"]["sharpe"]
        md.append(f"| **`{k}`** | **`{ls20['sharpe']}` (`{ls20['t_mes']}`)** | `{ls40}` | `{lex}` | `{pm}` |")

    md.extend([
        "",
        f"**Aporte al referente:** evalúa la evolución `CRIPTO_BUILDER_V3` (`CM4 + XSMOM + AroonOsc + -NATR20`) con `Signal Netting` en `1D+4H` tanto en perps `2021–2026` como en Spot virgen `2018–2020` (`veredicto={veredicto}`).",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Listo CRIPTO_BUILDER_V3 [{veredicto}] en {time.time() - t0:.1f}s")
    print(f"  DR taker: V3_COMBO={sh_v3_dr} (mdd={mdd_v3_dr:.1f}) vs V2_COMBO={sh_v2_dr} (mdd={mdd_v2_dr:.1f}) | q={bh_map['V3_COMBO_1D_4H']}")
    print(f"  DR bnb_po_60m: V3_COMBO={ev_dr['por_perfil']['binance_bnb_po_60m']['V3_COMBO_1D_4H']['DESC_REP']['sharpe']} | lighter_po_60m={ev_dr['por_perfil']['lighter_po_60m']['V3_COMBO_1D_4H']['DESC_REP']['sharpe']}")
    print(f"  Spot 32m: V3_COMBO={sp_combo['sharpe']} (t={sp_combo['t_mes']}) vs V2_COMBO={sr['V2_COMBO_1D_4H_PRE2021']['LS_32m_20bps']['sharpe']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
