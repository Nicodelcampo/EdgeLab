#!/usr/bin/env python3
"""Runner EF2/EF3 de MOTOR_PROP_RETIROS (motor unificado intradia sin_overnight + retiros Lucid).

Pre-registro: docs/research/motor_prop_retiros_20261206/PREREGISTRO.md (2 pruebas BH, q <= 0.10).
Evalua estrictamente DESC+REP A5 (HOLDOUT A5 y >= 2026-10-01 sellados).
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

import cartera_lucid as CL  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from edgelab.motor_prop_retiros import (  # noqa: E402
    FAMILIAS_PROP,
    INSTRUMENTOS_PROP,
    construir_panel_prop_m1,
    correr_wf_motor_prop,
)
from registro_global import exigir_contada  # noqa: E402
from run_cripto_builder_flujo import _bh_qvalues  # noqa: E402

PRE = "docs/research/motor_prop_retiros_20261206/PREREGISTRO.md"
OUT = ROOT / "docs/research/motor_prop_retiros_20261206"
OUT.mkdir(parents=True, exist_ok=True)


def _metricas_r_diaria(s: pd.Series) -> dict:
    ok = s.dropna()
    n = int(len(ok))
    if n < 20:
        return {"dias": n, "sharpe": 0.0, "t": 0.0, "p_1c": 0.5, "pct_meses_pos": 0.0, "max_racha_meses_no_pos": 0, "mdd_u": 0.0}
    arr = ok.to_numpy(dtype=np.float64)
    mu = float(np.mean(arr))
    sd = float(np.std(arr, ddof=1))
    sh = (mu / sd) * math.sqrt(252.0) if sd > 1e-12 else 0.0
    t_st = mu / (sd / math.sqrt(n)) if sd > 1e-12 else 0.0
    p1 = 0.5 * math.erfc(t_st / math.sqrt(2.0))
    eq = np.cumsum(arr)
    pk = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    mdd = float(np.min(eq - pk))

    mens = ok.groupby(ok.index.to_period("M")).sum()
    pct_m = float((mens > 0.0).mean()) * 100.0 if len(mens) else 0.0
    racha = 0
    max_racha = 0
    for val in mens:
        if val <= 0.0:
            racha += 1
            max_racha = max(max_racha, racha)
        else:
            racha = 0

    return {
        "dias": n,
        "sharpe": round(sh, 3),
        "t": round(t_st, 2),
        "p_1c": round(float(p1), 6),
        "pct_meses_pos": round(pct_m, 1),
        "max_racha_meses_no_pos": int(max_racha),
        "mdd_u": round(mdd, 3),
    }


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()

    panel = construir_panel_prop_m1(INSTRUMENTOS_PROP, fecha_ini="2008-01-01", fecha_fin="2026-09-29")
    idx = panel["idx"]
    blq = panel["blq"]
    mask_dr = blq.isin(["DESC", "REP"])
    exigir_sin_holdout_no_abierto(idx[mask_dr].strftime("%Y%m%d").astype(int).tolist(), "MOTOR_PROP_RETIROS")

    # 1. Censo de las 30 celdas (5 arquetipos x 6 instrumentos) en 2012-2026 DESC+REP
    mask_12_26_dr = mask_dr & (idx >= "2012-01-01")
    celdas_tabla: list[dict] = []
    n_pasan_fric = 0
    for cid, cmeta in sorted(panel["celdas"].items()):
        if cmeta["fric_r_med"] <= 0.08:
            n_pasan_fric += 1
        s_n = panel["panel_net"].loc[mask_12_26_dr, cid]
        s_b = panel["panel_br"].loc[mask_12_26_dr, cid]
        # exact R/op over trades in DESC+REP 2012-2026
        in_dr = cmeta["tr_dates"].isin(idx[mask_12_26_dr]) if len(cmeta["tr_dates"]) else np.zeros(0, dtype=bool)
        r_op_net = float(np.mean(cmeta["tr_r_net"][in_dr])) if in_dr.any() else 0.0
        st_n = _metricas_r_diaria(s_n)
        st_b = _metricas_r_diaria(s_b)
        celdas_tabla.append({
            "celda": cid,
            "familia": cmeta["familia"],
            "inst": cmeta["inst"],
            "n_ops_tot": cmeta["n_ops"],
            "n_ops_12_26_dr": int(in_dr.sum()),
            "fric_r_med": cmeta["fric_r_med"],
            "pasa_fric_008": cmeta["fric_r_med"] <= 0.08,
            "r_op_net": round(r_op_net, 4),
            "sh_net_dr": st_n["sharpe"],
            "sh_br_dr": st_b["sharpe"],
            "t_net_dr": st_n["t"],
        })
    celdas_tabla.sort(key=lambda x: x["sh_net_dr"], reverse=True)

    # 2. Walk-Forward Anual Causal (MOTOR_PROP_NUEVO_WF, OOS 2016-2026 DESC+REP)
    wf = correr_wf_motor_prop(panel, origenes=tuple(range(2016, 2027)), n_placebos=50, seed=20261206)
    s_wf_dr = wf["wf_net_r"].dropna()
    s_wf_min = wf["wf_min_r"].reindex(s_wf_dr.index).fillna(0.0)
    st_wf_dr = _metricas_r_diaria(s_wf_dr)
    st_wf_desc = _metricas_r_diaria(wf["wf_net_r"][blq == "DESC"].dropna())
    st_wf_rep = _metricas_r_diaria(wf["wf_net_r"][blq == "REP"].dropna())

    # Evaluacion Lucid (_sim_cuenta) de MOTOR_PROP_NUEVO_WF sobre 50K y 150K
    # Escalamos a riesgo diario target B USD por unidad R diaria
    sd_wf = max(float(s_wf_dr.std(ddof=1)), 1e-6)
    lucid_nuevo: dict[str, dict] = {}
    for cta, b_list in (("50K", (200.0, 300.0, 400.0)), ("150K", (400.0, 600.0))):
        lucid_nuevo[cta] = {}
        for B in b_list:
            mult = B / sd_wf  # hace que 1 sigma diario del portafolio = B USD
            x_usd = (s_wf_dr * mult).to_numpy(dtype=np.float64)
            xm_usd = (s_wf_min * mult).to_numpy(dtype=np.float64)
            lucid_nuevo[cta][f"sd_{int(B)}"] = {
                "dev_10x": CL._sim_cuenta(x_usd, float(x_usd.mean()), 5000, 7, cta, xmin=xm_usd),
                "contraida_05x": CL._sim_cuenta(x_usd, float(x_usd.mean() * 0.5), 5000, 7, cta, xmin=xm_usd),
                "cero_00x": CL._sim_cuenta(x_usd, 0.0, 5000, 7, cta, xmin=xm_usd),
            }

    # 3. Cruce con DIVERSIFICADA10 (cartera_lucid) en 2020-2026-09 (DESC+REP)
    ops_d10 = CL.cargar(CL.UNIVERSOS["DIVERSIFICADA10"])
    x_d10, _ = CL.serie(ops_d10, B=300.0, esquema="INV_VOL", desde="2020-01-01", hasta="2026-09-29", tope=40)
    blq_d10 = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in x_d10.index], index=x_d10.index)
    idx_20_dr = x_d10.index[blq_d10.isin(["DESC", "REP"]) & x_d10.index.isin(s_wf_dr.index)]

    s_d10_dr = x_d10.reindex(idx_20_dr).fillna(0.0)
    s_new_dr = s_wf_dr.reindex(idx_20_dr).fillna(0.0)
    corr_new_vs_d10 = round(float(s_new_dr.corr(s_d10_dr)), 4)

    # Normalizamos ambos al desvio diario de DIVERSIFICADA10 (para comparar a igual riesgo total)
    sd_d10 = max(float(s_d10_dr.std(ddof=1)), 1e-6)
    sd_new = max(float(s_new_dr.std(ddof=1)), 1e-6)
    s_new_scaled = s_new_dr * (sd_d10 / sd_new)
    s_unif_dr = 0.5 * s_d10_dr + 0.5 * s_new_scaled
    # Re-escalar combo al mismo sigma que DIVERSIFICADA10 para comparacion limpia de Sharpe y retiros
    sd_unif = max(float(s_unif_dr.std(ddof=1)), 1e-6)
    s_unif_eqvol = s_unif_dr * (sd_d10 / sd_unif)

    st_d10 = _metricas_r_diaria(s_d10_dr)
    st_unif = _metricas_r_diaria(s_unif_eqvol)

    lucid_cruce: dict[str, dict] = {}
    for cta in ("50K", "150K"):
        xd = s_d10_dr.to_numpy(dtype=np.float64)
        xu = s_unif_eqvol.to_numpy(dtype=np.float64)
        lucid_cruce[cta] = {
            "DIVERSIFICADA10_05x": CL._sim_cuenta(xd, float(xd.mean() * 0.5), 5000, 7, cta, xmin=None),
            "UNIFICADO_50_50_05x": CL._sim_cuenta(xu, float(xu.mean() * 0.5), 5000, 7, cta, xmin=None),
        }

    # 4. Veredicto BH (m = 2)
    q_vals = _bh_qvalues([float(st_wf_dr["p_1c"]), float(st_unif["p_1c"])])
    q_nuevo, q_unif = round(float(q_vals[0]), 6), round(float(q_vals[1]), 6)

    best_50k_05 = max(lucid_nuevo["50K"].values(), key=lambda x: x["contraida_05x"]["ev_por_mes"])["contraida_05x"]
    ok_nuevo = (
        q_nuevo <= 0.10
        and st_wf_dr["sharpe"] >= 0.70
        and wf["p_placebo_wf"] <= 0.10
        and best_50k_05["ev_por_mes"] > 0
        and best_50k_05["p_ganar"] >= 0.55
    )
    ok_unif = (
        q_unif <= 0.10
        and abs(corr_new_vs_d10) < 0.35
        and lucid_cruce["50K"]["UNIFICADO_50_50_05x"]["ev_por_mes"] > lucid_cruce["50K"]["DIVERSIFICADA10_05x"]["ev_por_mes"]
        and st_unif["pct_meses_pos"] >= st_d10["pct_meses_pos"]
    )
    veredicto = "CONFIRMA" if (ok_nuevo or ok_unif) else "NO_CONFIRMA"

    pd.DataFrame({
        "MOTOR_PROP_NUEVO_WF_R": wf["wf_net_r"].where(mask_dr, np.nan),
        "DIVERSIFICADA10_USD": x_d10.reindex(idx).where(mask_dr, np.nan),
        "UNIFICADO_EQVOL_USD": s_unif_eqvol.reindex(idx).where(mask_dr, np.nan),
    }, index=idx).to_csv(OUT / "SERIES_DESC_REP.csv.gz")

    out_json = {
        "veredicto": veredicto,
        "ok_nuevo": ok_nuevo,
        "ok_unif": ok_unif,
        "n_celdas_total": len(celdas_tabla),
        "n_pasan_fric_008": n_pasan_fric,
        "censo_celdas": celdas_tabla,
        "motor_prop_nuevo_wf": {
            "OOS_DR": st_wf_dr,
            "OOS_DESC": st_wf_desc,
            "OOS_REP": st_wf_rep,
            "q_bh": q_nuevo,
            "p_placebo_wf": wf["p_placebo_wf"],
            "placebo_med_sh": wf["placebo_med_sh"],
            "historial_anual": wf["historial_anual"],
            "lucid_payout": lucid_nuevo,
        },
        "cruce_diversificada10": {
            "corr_diaria": corr_new_vs_d10,
            "DIVERSIFICADA10": st_d10,
            "UNIFICADO_50_50_EQVOL": st_unif,
            "q_bh": q_unif,
            "lucid_payout_05x": lucid_cruce,
        },
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# MOTOR_PROP_RETIROS: Motor Unificado Intradía `sin_overnight` para Retiros de Props (resultado, 2026-12-06)",
        "",
        f"Estado: RESULTADO — EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, veredicto **`{veredicto}`**, corrida `{time.time() - t0:.1f}s`). **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**",
        "",
        f"- Celdas evaluadas en M1 real: **`{len(celdas_tabla)}`** (`5` arquetipos × `6` instrumentos CME) → **`{n_pasan_fric}/{len(celdas_tabla)}`** cumplen `friccion/R <= 0,08`.",
        "",
        "## 1. Censo de Materia Prima (`2012–2026 DESC+REP`, Top 10 por Sharpe Neto)",
        "",
        "| Celda (`Regla__Inst`) | `Ops` DR | `Fric/R` | `R/op Neto` | Sh Neto | Sh Bruto | `t` Neto |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in celdas_tabla[:10]:
        md.append(
            f"| **`{r['celda']}`** | `{r['n_ops_12_26_dr']}` | `{r['fric_r_med']}` | `{r['r_op_net']:+.4f}` | "
            f"**`{r['sh_net_dr']}`** | `{r['sh_br_dr']}` | `{r['t_net_dr']}` |"
        )

    md.extend([
        "",
        "## 2. Prueba 1: `MOTOR_PROP_NUEVO_WF` (`2016–2026-09` OOS Causal `DESC+REP`)",
        "",
        f"- **Sharpe OOS (`DESC+REP`):** **`{st_wf_dr['sharpe']}` (`t = {st_wf_dr['t']}`, `q_BH = {q_nuevo}`)** | `DESC={st_wf_desc['sharpe']}` | `REP={st_wf_rep['sharpe']}`.",
        f"- **Estabilidad mensual:** **`{st_wf_dr['pct_meses_pos']}%` meses positivos**, peor racha sin ganar `{st_wf_dr['max_racha_meses_no_pos']}` meses | **`p_placebo_wf = {wf['p_placebo_wf']}`** (`med_nulo = {wf['placebo_med_sh']}`).",
        "",
        "| Cuenta / Riesgo diario `σ` | `pasa (0,5x)` | `p_ganar (0,5x)` | `retiros` | `EV total` | `EV / mes` | `días` | `p_ganar (1,0x)` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for cta in ("50K", "150K"):
        for k, d in lucid_nuevo[cta].items():
            c05 = d["contraida_05x"]
            c10 = d["dev_10x"]
            md.append(
                f"| `{cta}` (`{k}`) | `{c05['pasa']:.3f}` | **`{c05['p_ganar']:.3f}`** | `{c05['retiros']:.2f}` | "
                f"`${c05['ev']:.0f}` | **`${c05['ev_por_mes']:.0f}/m`** | `{c05['dias']:.0f}` | `{c10['p_ganar']:.3f}` |"
            )

    md.extend([
        "",
        "## 3. Prueba 2: Cruce `MOTOR_PROP_NUEVO_WF` + `DIVERSIFICADA10` (`2020–2026 DESC+REP`, igual vol)",
        "",
        f"- **Correlación diaria `MOTOR_PROP_NUEVO_WF` vs `DIVERSIFICADA10`:** **`{corr_new_vs_d10}`**.",
        f"- **`DIVERSIFICADA10` sola (`0,5x`):** Sh **`{st_d10['sharpe']}`**, `{st_d10['pct_meses_pos']}%` meses + (racha `{st_d10['max_racha_meses_no_pos']}m`) | `50K EV/mes = ${lucid_cruce['50K']['DIVERSIFICADA10_05x']['ev_por_mes']:.0f}`, `p_ganar = {lucid_cruce['50K']['DIVERSIFICADA10_05x']['p_ganar']:.3f}`.",
        f"- **`UNIFICADO_50_50_EQVOL` (`0,5x`):** Sh **`{st_unif['sharpe']}` (`q_BH = {q_unif}`)**, `{st_unif['pct_meses_pos']}%` meses + (racha `{st_unif['max_racha_meses_no_pos']}m`) | `50K EV/mes = ${lucid_cruce['50K']['UNIFICADO_50_50_05x']['ev_por_mes']:.0f}`, `p_ganar = {lucid_cruce['50K']['UNIFICADO_50_50_05x']['p_ganar']:.3f}`.",
        "",
        f"**Aporte al referente:** une los bloques intradía de mayor stop-frente-a-fricción (`Gap ATR`, `ORB30`, `NR7 STOP`, `C2VZ Globex`) bajo selección decorrelacionada causal y los mide directamente por probabilidad de pase, EV mensual y rachas en simulador K28 de prop (`veredicto={veredicto}`).",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Listo MOTOR_PROP_RETIROS [{veredicto}] en {time.time() - t0:.1f}s ({n_pasan_fric}/{len(celdas_tabla)} celdas fric<=0.08)")
    print(f"  NUEVO_WF OOS DR: Sh={st_wf_dr['sharpe']} (t={st_wf_dr['t']}, q={q_nuevo}) | meses+={st_wf_dr['pct_meses_pos']}% | p_placebo={wf['p_placebo_wf']}")
    print(f"  50K best EV/m (0.5x): ${best_50k_05['ev_por_mes']:.0f}/m p_ganar={best_50k_05['p_ganar']:.3f}")
    print(f"  Cruce ESTR10: corr={corr_new_vs_d10} | D10 Sh={st_d10['sharpe']} (EV/m=${lucid_cruce['50K']['DIVERSIFICADA10_05x']['ev_por_mes']:.0f}) -> UNIF Sh={st_unif['sharpe']} (EV/m=${lucid_cruce['50K']['UNIFICADO_50_50_05x']['ev_por_mes']:.0f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
