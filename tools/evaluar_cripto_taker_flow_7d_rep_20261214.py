#!/usr/bin/env python3
"""Lectura única congelada en `REP` A5 de `XS_TAKER_FLOW_7D_DB` (`CRIPTO_MN_BAJA_ROTACION_20261214`)."""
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
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques  # noqa: E402
from tools.evaluar_cripto_mn_4h1d_20261214 import cargar_paneles_diarios  # noqa: E402
from tools.evaluar_cripto_mn_baja_rotacion_20261214 import (  # noqa: E402
    COMBO_PATH,
    construir_senales_y_universo,
    evaluar_bloque_factor,
)

OUT_DIR = REPO / "docs" / "research" / "cripto_taker_flow_7d_rep_20261214"
PREREG = OUT_DIR / "PREREGISTRO.md"


def main() -> None:
    RG.exigir_contada(PREREG)

    pan = cargar_paneles_diarios()
    datos = construir_senales_y_universo(pan)
    rep = evaluar_bloque_factor(datos, "XS_TAKER_FLOW_7D_DB", bloque="REP", retornar_mensual=True)
    series_m = rep.pop("series_mensuales")

    # Combinación 50/50 ex-ante (inversa de vol) con CRIPTO_COMBO en REP (Lighter 0bps y 10bps)
    combo_info = {}
    if COMBO_PATH.exists():
        cb = pd.read_csv(COMBO_PATH)
        cb = cb[cb["bloque"] == "REP"].copy()
        cb["mes"] = pd.to_datetime(cb["dt"]).dt.strftime("%Y-%m")
        s_cb = cb.groupby("mes")["combo_50_50_lighter_postonly"].sum().sort_index()
        s_10 = series_m["10bps"].reindex(s_cb.index).fillna(0.0)
        s_0 = series_m["0bps"].reindex(s_cb.index).fillna(0.0)

        sh_cb, ic_cb = sharpe_ic90_bloques(s_cb.to_numpy(float), seed=20261214)
        z_cb = s_cb / max(float(s_cb.std(ddof=1)), 1e-6)
        z_10 = s_10 / max(float(s_10.std(ddof=1)), 1e-6)
        z_0 = s_0 / max(float(s_0.std(ddof=1)), 1e-6)

        mix_10 = 0.5 * (z_cb + z_10)
        mix_0 = 0.5 * (z_cb + z_0)
        sh_m10, ic_m10 = sharpe_ic90_bloques(mix_10.to_numpy(float), seed=20261214)
        sh_m0, ic_m0 = sharpe_ic90_bloques(mix_0.to_numpy(float), seed=20261214)
        combo_info = {
            "meses_comunes": int(len(s_cb)),
            "sh_combo_solo": round(float(sh_cb), 3),
            "ic90_combo_solo": [round(float(x), 3) for x in ic_cb],
            "sh_mix_50_50_10bps": round(float(sh_m10), 3),
            "ic90_mix_50_50_10bps": [round(float(x), 3) for x in ic_m10],
            "delta_sh_10bps": round(float(sh_m10 - sh_cb), 3),
            "sh_mix_50_50_0bps": round(float(sh_m0), 3),
            "ic90_mix_50_50_0bps": [round(float(x), 3) for x in ic_m0],
            "delta_sh_0bps": round(float(sh_m0 - sh_cb), 3),
            "p_boot_mix_10bps": round(float(bootstrap_p_mensual(mix_10.to_numpy(float), seed=20261214)), 4),
        }

    pasa_10 = rep["sharpe_10bps"] > 0 and rep["p_boot_10bps"] < 0.10 and rep["p_plac_10bps"] < 0.05
    pasa_0 = rep["sharpe_0bps"] > 0 and rep["p_boot_0bps"] < 0.10 and rep["p_plac_10bps"] < 0.05
    veredicto = "CONFIRMADA_REP" if pasa_10 else ("CONFIRMADA_REP_SOLO_0BPS" if pasa_0 else "REFUTADA_REP")

    rep["veredicto"] = veredicto
    rep["combo_rep"] = combo_info
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "RESUMEN.json").write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")

    md = (
        "# Lectura Única `REP` A5: `XS_TAKER_FLOW_7D_DB`\n\n"
        "Estado: MEDIDO EN `REP` (`HOLDOUT A5` y `TERMINAL >= 2026-10-01` intactos sin abrir).\n"
        "Pre-registro: `docs/research/cripto_taker_flow_7d_rep_20261214/PREREGISTRO.md`.\n\n"
        f"{rep['frecuencia']}\n\n"
        "## Lectura en dos preguntas\n\n"
        "Lectura en dos preguntas:\n"
        f"- **Pregunta 1 (neto en `REP` `0/10/40 bps`):** `{rep['n_dias']}` días (`{rep['n_meses']}` meses), turnover `{rep['turnover_diario_med']:.3f}/día`; `0 bps` (`Lighter Post-Only`) = `Sh {rep['sharpe_0bps']:+.3f}` (`IC90 {rep['ic90_0bps']}`, `{rep['ret_anual_0bps_pct']:+.2f}%/a`, `p_boot = {rep['p_boot_0bps']:.4f}`); `10 bps` (`fallback`) = `Sh {rep['sharpe_10bps']:+.3f}` (`IC90 {rep['ic90_10bps']}`, `{rep['ret_anual_10bps_pct']:+.2f}%/a`, `p_boot = {rep['p_boot_10bps']:.4f}`, `MDD = {rep['mdd_10bps_pct']:.2f}%`); `40 bps` = `Sh {rep['sharpe_40bps']:+.3f}` (`{rep['ret_anual_40bps_pct']:+.2f}%/a`) -> **{veredicto}**.\n"
        f"- **Pregunta 2 (placebo con banda muerta `B=400` y aporte a `CRIPTO_COMBO`):** `p_plac = {rep['p_plac_10bps']:.4f}` (media placebo `{rep['plac_media_sh']:+.3f}`), corr diaria/mensual vs `CRIPTO_COMBO` = `{rep['corr_diaria_combo']} / {rep['corr_mensual_combo']}`. En `{combo_info.get('meses_comunes')}` meses `REP`: `CRIPTO_COMBO` solo `Sh = {combo_info.get('sh_combo_solo')}` -> combo `50/50` con `TAKER_7D_DB`: `10 bps Sh = {combo_info.get('sh_mix_50_50_10bps')}` (`ΔSh = {combo_info.get('delta_sh_10bps', 0):+.3f}`), `0 bps Sh = {combo_info.get('sh_mix_50_50_0bps')}` (`ΔSh = {combo_info.get('delta_sh_0bps', 0):+.3f}`).\n\n"
        "## Episodios (`REP`, `10 bps`)\n\n"
        f"{rep['episodios']}\n"
    )
    (OUT_DIR / "RESULTADO.md").write_text(md, encoding="utf-8")
    print(json.dumps({"ok": True, "veredicto": veredicto, "sh_0bps": rep["sharpe_0bps"], "sh_10bps": rep["sharpe_10bps"], "sh_40bps": rep["sharpe_40bps"], "p_plac": rep["p_plac_10bps"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
