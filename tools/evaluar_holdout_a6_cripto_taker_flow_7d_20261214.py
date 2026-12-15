#!/usr/bin/env python3
"""Lectura única HOLDOUT A5 (A6-2) de `XS_TAKER_FLOW_7D_DB` estrictamente causal (`CRIPTO_MN_BAJA_ROTACION_20261214`)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
if str(REPO / "tools") not in sys.path:
    sys.path.insert(0, str(REPO / "tools"))

import registro_global as RG  # noqa: E402
from edgelab.sdk.gobernanza import registrar_apertura_segura  # noqa: E402
from edgelab.sdk.stats import bootstrap_p_mensual, neff_correlacion, sharpe_ic90_bloques  # noqa: E402
from tools.evaluar_cripto_mn_4h1d_20261214 import cargar_paneles_diarios  # noqa: E402
from tools.evaluar_cripto_mn_baja_rotacion_20261214 import (  # noqa: E402
    COMBO_PATH,
    construir_senales_y_universo,
    evaluar_bloque_factor,
)
from tools.evaluar_holdout_a6_prefomc_no_equity_20261214 import _cargar_nucleo_3p_ho  # noqa: E402

OUT_DIR = REPO / "docs" / "research" / "holdout_a6_cripto_taker_flow_7d_20261214"
PREREG = OUT_DIR / "PREREGISTRO.md"


def main() -> None:
    RG.exigir_contada(PREREG)

    registrar_apertura_segura(
        "CRIPTO_MN_BAJA_ROTACION_20261214",
        "XS_TAKER_FLOW_7D_DB_A5",
        20201001,
        540,
        efecto_desc=0.877,
        fuente_efecto="docs/research/auditoria_sesgos_20261214/AUDITORIA_SESGOS.md",
        sd_op=1.0,
        informativa=True,
    )

    pan = cargar_paneles_diarios()
    datos = construir_senales_y_universo(pan)
    ho = evaluar_bloque_factor(
        datos,
        "XS_TAKER_FLOW_7D_DB",
        bloque="HOLDOUT",
        retornar_mensual=True,
        permitir_holdout=True,
    )
    series_m = ho.pop("series_mensuales")

    # Correlación y combinación 50/50 sobre CRIPTO_COMBO y sobre el Núcleo 3P en HOLDOUT A5
    combo_ho = {}
    if COMBO_PATH.exists():
        cb = pd.read_csv(COMBO_PATH)
        cb = cb[cb["bloque"] == "HOLDOUT"].copy()
        cb["mes_int"] = pd.to_datetime(cb["dt"]).dt.strftime("%Y%m").astype(int)
        cb["mes_str"] = pd.to_datetime(cb["dt"]).dt.strftime("%Y-%m")
        s_cb_str = cb.groupby("mes_str")["combo_50_50_lighter_postonly"].sum().sort_index()
        s_10_str = series_m["10bps"].reindex(s_cb_str.index).fillna(0.0)
        s_0_str = series_m["0bps"].reindex(s_cb_str.index).fillna(0.0)

        # Correlación y métricas exactas sobre meses comunes HOLDOUT A5
        corr_m_10 = round(float(s_10_str.corr(s_cb_str)), 4) if s_10_str.std() > 0 else 0.0
        sh_cb, ic_cb = sharpe_ic90_bloques(s_cb_str.to_numpy(float), seed=20261214)
        z_cb = s_cb_str / max(float(s_cb_str.std(ddof=1)), 1e-6)
        z_10 = s_10_str / max(float(s_10_str.std(ddof=1)), 1e-6)
        z_0 = s_0_str / max(float(s_0_str.std(ddof=1)), 1e-6)

        mix_10 = 0.5 * (z_cb + z_10)
        mix_0 = 0.5 * (z_cb + z_0)
        sh_m10, ic_m10 = sharpe_ic90_bloques(mix_10.to_numpy(float), seed=20261214)
        sh_m0, ic_m0 = sharpe_ic90_bloques(mix_0.to_numpy(float), seed=20261214)

        # Efecto sobre Núcleo 3P completo (sustituyendo o combinando dentro del pilar CRIPTO)
        meses_ho_int = sorted(int(m.replace("-", "")) for m in s_cb_str.index)
        z3, _ = _cargar_nucleo_3p_ho(meses_ho_int)
        m_comun = z3.dropna().index.tolist()
        z3_c = z3.loc[m_comun]
        sh_3p, _ = sharpe_ic90_bloques(z3_c.mean(axis=1).to_numpy(float), reps=2000, bloque=3, seed=20261214)
        neff_3p = neff_correlacion(z3_c.corr().to_numpy())

        s_10_int = series_m["10bps"].copy()
        s_10_int.index = [int(str(m).replace("-", "")) for m in s_10_int.index]
        s_10_c = s_10_int.reindex(m_comun).fillna(0.0)
        z_tk = s_10_c / max(float(s_10_c.std(ddof=1)), 1e-6)
        z_cr_mix = 0.5 * (z3_c["CRIPTO_COMBO"] + z_tk)
        z3_mix = pd.DataFrame(
            {
                "IBS_US2": z3_c["IBS_US2"],
                "TEMPORADA_INTL4": z3_c["TEMPORADA_INTL4"],
                "CRIPTO_PILAR_BLEND": z_cr_mix / max(float(z_cr_mix.std(ddof=1)), 1e-6),
            },
            index=m_comun,
        )
        sh_3p_cr_blend, _ = sharpe_ic90_bloques(z3_mix.mean(axis=1).to_numpy(float), reps=2000, bloque=3, seed=20261214)
        z4 = z3_c.copy()
        z4["XS_TAKER_FLOW_7D_DB"] = z_tk
        sh_4p, _ = sharpe_ic90_bloques(z4.mean(axis=1).to_numpy(float), reps=2000, bloque=3, seed=20261214)
        neff_4p = neff_correlacion(z4.corr().to_numpy())

        combo_ho = {
            "meses_comunes": int(len(s_cb_str)),
            "corr_mensual_combo": corr_m_10,
            "sh_combo_solo": round(float(sh_cb), 3),
            "ic90_combo_solo": [round(float(x), 3) for x in ic_cb],
            "sh_mix_50_50_10bps": round(float(sh_m10), 3),
            "ic90_mix_50_50_10bps": [round(float(x), 3) for x in ic_m10],
            "delta_sh_10bps": round(float(sh_m10 - sh_cb), 3),
            "sh_mix_50_50_0bps": round(float(sh_m0), 3),
            "ic90_mix_50_50_0bps": [round(float(x), 3) for x in ic_m0],
            "delta_sh_0bps": round(float(sh_m0 - sh_cb), 3),
            "p_boot_mix_10bps": round(float(bootstrap_p_mensual(mix_10.to_numpy(float), seed=20261214)), 4),
            "nucleo_3p_sh": round(float(sh_3p), 3),
            "nucleo_3p_cripto_blend_sh": round(float(sh_3p_cr_blend), 3),
            "nucleo_4p_sh": round(float(sh_4p), 3),
            "neff_3p": round(float(neff_3p), 2),
            "neff_4p": round(float(neff_4p), 2),
        }

    pasa_10 = ho["sharpe_10bps"] > 0 and ho["p_boot_10bps"] < 0.10 and ho["p_plac_10bps"] < 0.05
    pasa_0 = ho["sharpe_0bps"] > 0 and ho["p_boot_0bps"] < 0.10 and ho["p_plac_10bps"] < 0.05
    veredicto = (
        "CONFIRMADO_HOLDOUT_A5"
        if pasa_10
        else ("CONFIRMADO_HOLDOUT_SOLO_0BPS" if pasa_0 else ("POSITIVO_INFORMATIVO" if (ho["sharpe_10bps"] > 0 and ho["p_plac_10bps"] < 0.10) else "REFUTADO_HOLDOUT_A5"))
    )

    ho["corr_mensual_combo"] = combo_ho.get("corr_mensual_combo", ho.get("corr_mensual_combo"))
    ho["veredicto"] = veredicto
    ho["combo_holdout"] = combo_ho
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "RESUMEN.json").write_text(json.dumps(ho, indent=2, ensure_ascii=False), encoding="utf-8")

    md = (
        "# Lectura Única `HOLDOUT A5` (`A6-2`): `XS_TAKER_FLOW_7D_DB`\n\n"
        "Estado: MEDIDO EN `HOLDOUT A5` (apertura única A6-2 con motor causal auditado; `TERMINAL >= 2026-10-01` intacto sellado).\n"
        "Pre-registro: `docs/research/holdout_a6_cripto_taker_flow_7d_20261214/PREREGISTRO.md`.\n\n"
        f"{ho['frecuencia']}\n\n"
        "## Lectura en dos preguntas\n\n"
        "Lectura en dos preguntas:\n"
        f"- **Pregunta 1 (neto en `HOLDOUT A5` `0/10/40 bps`):** `{ho['n_dias']}` días (`{ho['n_meses']}` meses), turnover `{ho['turnover_diario_med']:.3f}/día`; `0 bps` (`Lighter Post-Only`) = `Sh {ho['sharpe_0bps']:+.3f}` (`IC90 {ho['ic90_0bps']}`, `{ho['ret_anual_0bps_pct']:+.2f}%/a`, `p_boot = {ho['p_boot_0bps']:.4f}`); `10 bps` (`fallback`) = `Sh {ho['sharpe_10bps']:+.3f}` (`IC90 {ho['ic90_10bps']}`, `{ho['ret_anual_10bps_pct']:+.2f}%/a`, `p_boot = {ho['p_boot_10bps']:.4f}`, `MDD = {ho['mdd_10bps_pct']:.2f}%`); `40 bps` = `Sh {ho['sharpe_40bps']:+.3f}` (`{ho['ret_anual_40bps_pct']:+.2f}%/a`) -> **{veredicto}**.\n"
        f"- **Pregunta 2 (placebo con banda muerta `B=400` y aporte a `CRIPTO_COMBO` / Núcleo 3P):** `p_plac = {ho['p_plac_10bps']:.4f}` (media placebo `{ho['plac_media_sh']:+.3f}`), corr mensual vs `CRIPTO_COMBO = {combo_ho.get('corr_mensual_combo')}`. En `{combo_ho.get('meses_comunes')}m` de `HOLDOUT A5`: `CRIPTO_COMBO` solo `Sh = {combo_ho.get('sh_combo_solo')}` -> blend `50/50` con `TAKER_7D_DB`: `10 bps Sh = {combo_ho.get('sh_mix_50_50_10bps')}` (`ΔSh = {combo_ho.get('delta_sh_10bps', 0):+.3f}`), `0 bps Sh = {combo_ho.get('sh_mix_50_50_0bps')}` (`ΔSh = {combo_ho.get('delta_sh_0bps', 0):+.3f}`); en el **Núcleo**: `3P = {combo_ho.get('nucleo_3p_sh')}` -> blend pilar cripto `= {combo_ho.get('nucleo_3p_cripto_blend_sh')}` / 4ª pata `= {combo_ho.get('nucleo_4p_sh')}` (`N_eff {combo_ho.get('neff_3p')} -> {combo_ho.get('neff_4p')}`).\n\n"
        "## Episodios (`HOLDOUT A5`, `10 bps`)\n\n"
        f"{ho['episodios']}\n"
    )
    (OUT_DIR / "RESULTADO.md").write_text(md, encoding="utf-8")
    print(json.dumps({"ok": True, "veredicto": veredicto, "sh_0bps": ho["sharpe_0bps"], "sh_10bps": ho["sharpe_10bps"], "sh_40bps": ho["sharpe_40bps"], "p_plac": ho["p_plac_10bps"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
