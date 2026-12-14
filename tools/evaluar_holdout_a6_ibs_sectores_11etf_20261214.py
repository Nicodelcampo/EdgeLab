#!/usr/bin/env python3
"""Lectura única HOLDOUT A5 (A6-2) de `IBS_U20_SECTORES_11ETF` (`IBS_GLOBAL_SECTORES_20261214`)."""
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
from edgelab.sdk.cartera import correlacion_cola_izquierda  # noqa: E402
from edgelab.sdk.datos import cargar_vix_dtb3_causal  # noqa: E402
from edgelab.sdk.gobernanza import registrar_apertura_segura  # noqa: E402
from edgelab.sdk.stats import neff_correlacion, sharpe_ic90_bloques  # noqa: E402
from tools.evaluar_holdout_a6_prefomc_no_equity_20261214 import _cargar_nucleo_3p_ho  # noqa: E402
from tools.evaluar_ibs_global_sectores_20261214 import _eval_ibs_u20_sectores_11etf  # noqa: E402

OUT_DIR = REPO / "docs" / "research" / "holdout_a6_ibs_sectores_11etf_20261214"
PREREG = OUT_DIR / "PREREGISTRO.md"


def main() -> None:
    RG.exigir_contada(PREREG)

    # Registrar apertura A6-2 ANTES de leer meses HOLDOUT A5
    registrar_apertura_segura(
        "IBS_GLOBAL_SECTORES_20261214",
        "IBS_U20_SECTORES_11ETF_A5",
        20060101,
        1800,
        efecto_desc=0.1024,
        fuente_efecto="docs/research/ibs_global_sectores_20261214/RESULTADO.md",
        sd_op=1.0,
        informativa=True,
    )

    vdf = cargar_vix_dtb3_causal()
    ho = _eval_ibs_u20_sectores_11etf(vdf, "HOLDOUT", b_plac=400, seed=20261214, retornar_ops=True)
    df_ops = ho.pop("df_ops")
    s_ho = ho.pop("serie")
    meses_ho = sorted(int(m) for m in s_ho.index)

    # Impacto sobre Núcleo 3P y blend 50/50 dentro del pilar IBS
    z3, s_ibs = _cargar_nucleo_3p_ho(meses_ho)
    m_comun = z3.dropna().index.tolist()
    z3_c = z3.loc[m_comun]
    sh_3p, ic_3p = sharpe_ic90_bloques(z3_c.mean(axis=1).to_numpy(float), reps=2000, bloque=3, seed=20261214)
    neff_3p = neff_correlacion(z3_c.corr().to_numpy())

    s_sec_c = s_ho.reindex(m_comun).fillna(0.0)
    z_sec = s_sec_c / max(float(s_sec_c.std(ddof=1)), 1e-6)
    z4 = z3_c.copy()
    z4["IBS_U20_SECTORES_11ETF"] = z_sec
    sh_4p, ic_4p = sharpe_ic90_bloques(z4.mean(axis=1).to_numpy(float), reps=2000, bloque=3, seed=20261214)
    neff_4p = neff_correlacion(z4.corr().to_numpy())

    # Pilar IBS combinado 50/50 (IBS_US2 + IBS_U20_SECTORES_11ETF) + TEMPORADA_INTL4 + CRIPTO_COMBO
    z_ibs_blend = 0.5 * (z3_c["IBS_US2"] + z_sec)
    z3_blend = pd.DataFrame(
        {
            "IBS_PILAR_BLEND": z_ibs_blend / max(float(z_ibs_blend.std(ddof=1)), 1e-6),
            "TEMPORADA_INTL4": z3_c["TEMPORADA_INTL4"],
            "CRIPTO_COMBO": z3_c["CRIPTO_COMBO"],
        },
        index=m_comun,
    )
    sh_blend, ic_blend = sharpe_ic90_bloques(z3_blend.mean(axis=1).to_numpy(float), reps=2000, bloque=3, seed=20261214)

    corr_m_ibs = round(float(s_sec_c.corr(s_ibs.reindex(m_comun).fillna(0.0))), 4) if s_sec_c.std() > 0 else 0.0
    corr_cola_ibs = round(float(correlacion_cola_izquierda(s_sec_c, s_ibs.reindex(m_comun).fillna(0.0), 0.20)), 4)
    corr_m_cripto = round(float(s_sec_c.corr(z3_c["CRIPTO_COMBO"])), 4) if s_sec_c.std() > 0 else 0.0

    veredicto = (
        "CONFIRMADO_HOLDOUT_A5"
        if (ho["r_neto_op"] > 0 and ho["r_adv_op"] > 0 and ho["p_boot"] < 0.10 and ho["p_plac"] < 0.05 and ho["activos_pos"] >= 7)
        else ("POSITIVO_INFORMATIVO" if (ho["r_neto_op"] > 0 and ho["r_adv_op"] > 0 and ho["p_plac"] < 0.10) else "REFUTADO_HOLDOUT_A5")
    )

    ho["veredicto"] = veredicto
    ho["marginal_3p"] = {
        "meses_comunes": len(m_comun),
        "sh_3p": round(float(sh_3p), 3),
        "ic90_3p": [round(float(x), 3) for x in ic_3p],
        "sh_4p": round(float(sh_4p), 3),
        "ic90_4p": [round(float(x), 3) for x in ic_4p],
        "delta_sh_4p": round(float(sh_4p - sh_3p), 3),
        "sh_3p_pilar_blend": round(float(sh_blend), 3),
        "ic90_3p_pilar_blend": [round(float(x), 3) for x in ic_blend],
        "delta_sh_blend": round(float(sh_blend - sh_3p), 3),
        "neff_3p": round(float(neff_3p), 2),
        "neff_4p": round(float(neff_4p), 2),
        "corr_mensual_ibs": corr_m_ibs,
        "corr_cola20_ibs": corr_cola_ibs,
        "corr_mensual_cripto": corr_m_cripto,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df_ops.to_csv(OUT_DIR / "OPS_HOLDOUT_IBS_SECTORES_11ETF.csv.gz", index=False, compression="gzip")
    (OUT_DIR / "RESUMEN.json").write_text(json.dumps(ho, indent=2, ensure_ascii=False), encoding="utf-8")

    filas_act = "\n".join(
        f"| `{sym}` | {v['n']} | {v['r_neto']:+.4f} | {v['r_adv']:+.4f} | {v['sh']:+.2f} |"
        for sym, v in ho["por_activo"].items()
    )
    md = (
        "# Lectura Única `HOLDOUT A5` (`A6-2`): `IBS_U20_SECTORES_11ETF`\n\n"
        "Estado: MEDIDO EN `HOLDOUT A5` (apertura única A6-2; `TERMINAL >= 2026-10-01` intacto sellado).\n"
        "Pre-registro: `docs/research/holdout_a6_ibs_sectores_11etf_20261214/PREREGISTRO.md`.\n\n"
        f"{ho['frecuencia']}\n\n"
        "## Lectura en dos preguntas\n\n"
        "Lectura en dos preguntas:\n"
        f"- **Pregunta 1 (neto + K66 + 2/5 bps contra cero):** `{ho['n_ops']}` ops (`{ho['ops_mes']} ops/m`, `{ho['meses']}` meses), bruto `{ho['r_bruto_op']:+.4f} R`, neto `{ho['r_neto_op']:+.4f} R`, adverso `{ho['r_adv_op']:+.4f} R`, `Sharpe = {ho['sharpe']:+.3f}` (`IC90 {ho['ic90']}`, `Sh adv = {ho['sharpe_adv']:+.3f}`), `p_boot = {ho['p_boot']:.4f}`, activos positivos **`{ho['activos_pos']}/{ho['n_activos']}`** (`{ho['pct_pos']} %` meses+) -> **{veredicto}**.\n"
        f"- **Pregunta 2 (placebo de momento B=400 y aporte al Núcleo 3P):** placebo `pm = {ho['plac_med']:+.4f} R` (`p_plac = {ho['p_plac']:.4f}`). En `{len(m_comun)}m` comunes de `HOLDOUT A5`: Núcleo 3P `Sh = {ho['marginal_3p']['sh_3p']}` -> con `11ETF` como 4ª pata `Sh = {ho['marginal_3p']['sh_4p']}` (`ΔSh = {ho['marginal_3p']['delta_sh_4p']:+.3f}`, `N_eff {ho['marginal_3p']['neff_3p']} -> {ho['marginal_3p']['neff_4p']}`); con blend `50/50` dentro del pilar IBS `Sh = {ho['marginal_3p']['sh_3p_pilar_blend']}` (`ΔSh = {ho['marginal_3p']['delta_sh_blend']:+.3f}`); corr mensual/cola20% vs `IBS_US2 = {corr_m_ibs} / {corr_cola_ibs}`, corr vs `CRIPTO_COMBO = {corr_m_cripto}`.\n\n"
        "## Desglose por ETF en `HOLDOUT A5`\n\n"
        "| ETF | Ops | R neto/op | R adv/op | Sharpe |\n"
        "|---|---:|---:|---:|---:|\n"
        f"{filas_act}\n\n"
        "## Episodios\n\n"
        f"{ho['episodios']}\n"
    )
    (OUT_DIR / "RESULTADO.md").write_text(md, encoding="utf-8")
    print(json.dumps({"ok": True, "veredicto": veredicto, "n_ops": ho["n_ops"], "sharpe": ho["sharpe"], "activos_pos": f"{ho['activos_pos']}/{ho['n_activos']}"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
