#!/usr/bin/env python3
"""MVC1_HOLDOUT_A6: lectura informativa (HOLDOUT-A6 §A6-2) del HOLDOUT A5 de MVC1 (`MACRO_CTA_VRP_20Y`), en exceso de caja (K66).

Pre-registro: docs/research/mvc1_holdout_a6_20261209/PREREGISTRO.md. Regla congelada: `macro_cta_vrp_20261127.compute_mvc_daily`
(MVC1_CTA_NonEq_MultiHorizon, 5 bps, escalonada 5 días) con la resta de caja de `k66_remedicion_etf_20261130._eval_exceso`.
Reutiliza esas dos funciones sin cambiarlas; `potencia` sólo mira DESC+REP; `leer` registra la apertura y recién después calcula.

Uso:
  python tools/mvc1_holdout_a6.py potencia
  python tools/mvc1_holdout_a6.py leer
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from statistics import NormalDist

import pandas as pd

N01 = NormalDist()

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import k66_remedicion_etf_20261130 as K66  # noqa: E402
import macro_cta_vrp_20261127 as MCV  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

OUT = ROOT / "docs/research/mvc1_holdout_a6_20261209"
PRE = OUT / "PREREGISTRO.md"
FAMILIA = "MACRO_CTA_VRP_20Y"
CID = "MACRO_CTA_VRP_20Y::holdout_A5_informativa_A6_20261209"
REGLA = "MVC1_CTA_NonEq_MultiHorizon"
ALFA = 0.05


def serie_exceso() -> pd.Series:
    """Retorno diario neto en exceso de caja de MVC1, todos los bloques (el TERMINAL ya lo corta compute_mvc_daily)."""
    MCV.MRP._eval_weights = K66._eval_exceso
    try:
        mv = MCV.compute_mvc_daily()
    finally:
        MCV.MRP._eval_weights = K66._ORIG
    return mv["raw_1x"][REGLA]


def _mensual(s: pd.Series, bloques: tuple[str, ...]) -> pd.Series:
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in s.index], index=s.index)
    x = s[blq.isin(bloques)]
    return x.groupby(x.index.to_period("M")).sum()


def potencia() -> None:
    m = _mensual(serie_exceso(), ("DESC", "REP"))
    st = K66._stats(m)
    se = math.sqrt(12 / 63)
    z = N01.inv_cdf(1 - ALFA)
    pot = {f: round(float(N01.cdf(st["sh"] * f / se - z)), 3) for f in (1.0, 0.5)}
    res = dict(desc_rep=st, meses_holdout_previstos=63, se_sh_holdout=round(se, 3), potencia_efecto_completo=pot[1.0],
               potencia_mitad=pot[0.5], mde_sh_p80=round((z + N01.inv_cdf(0.8)) * se, 3))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "POTENCIA.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


def leer() -> None:
    from registro_global import exigir_contada
    from edgelab.research import holdout_ventanas as HV
    exigir_contada(str(PRE))
    pot = json.loads((OUT / "POTENCIA.json").read_text(encoding="utf-8"))
    plan = dict(tipo="fijo", efecto=pot["desc_rep"]["sh"], alfa=ALFA, unidad="Sharpe anual mensual en exceso de caja",
                n=63, potencia=pot["potencia_efecto_completo"], fuente_efecto="DESC+REP 186 m en exceso de caja (K66)",
                problemas=[f"potencia {pot['potencia_efecto_completo']} < 0,8: lectura informativa (A6-2)"])
    HV.registrar_apertura_a6(FAMILIA, CID, 20060101, 63, plan=plan, informativa=True)
    s = serie_exceso()
    h = _mensual(s, ("HOLDOUT",))
    n = len(h)
    mu, sd = float(h.mean()), float(h.std(ddof=1))
    t = mu / (sd / math.sqrt(n))
    sh = math.sqrt(12) * mu / sd
    se = math.sqrt(12 / n)
    z90 = N01.inv_cdf(0.95)
    anual = h.groupby(h.index.year).sum()
    res = dict(familia=FAMILIA, cid=CID, regla=REGLA, meses=n, sharpe=round(sh, 3), t=round(t, 2),
               p_unilateral=round(float(1 - N01.cdf(t)), 4), ic90_sh=[round(sh - z90 * se, 3), round(sh + z90 * se, 3)],
               mde_sh_p80=pot["mde_sh_p80"], media_mensual_pct=round(100 * mu, 3), meses_positivos=f"{int((h > 0).sum())}/{n}",
               por_anio_pct={int(k): round(100 * float(v), 2) for k, v in anual.items()},
               meses_por_anio={int(k): int(v) for k, v in h.groupby(h.index.year).size().items()},
               desc_rep=pot["desc_rep"], informativa=True, alfa=ALFA)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    h.rename("ret_exceso").to_csv(OUT / "SERIE_HOLDOUT_MENSUAL.csv")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"potencia": potencia, "leer": leer}[sys.argv[1]]()
