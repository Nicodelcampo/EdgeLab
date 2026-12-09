#!/usr/bin/env python3
"""PRE_FOMC_HOLDOUT_A6: lectura informativa (HOLDOUT-A6 §A6-2) del HOLDOUT A5 de PRE_FOMC_LIMPIO_20Y (núcleo ES/NQ/YM), roll ajustado.

Pre-registro: docs/research/pre_fomc_holdout_a6_20261209/PREREGISTRO.md. Regla congelada: la del núcleo de `pre_fomc_limpio_20261127`
(compra al cierre de la vela 14:00 ET del día hábil previo al comunicado programado, sale 5 min antes del comunicado; peso
clip(0,10 / vol20, 0,25, 2); costo Mini canónico; promedio de ES, NQ y YM por evento; 0 los días sin evento; suma mensual). Reutiliza el
calendario limpio y `_extract_cme_snaps` del runner original; sólo le envuelve el lector M1 con el roll ajustado por razón (K68).

Uso:
  python tools/pre_fomc_holdout_a6.py potencia   # DESC+REP: reproduce el original sin ajuste y mide la sensibilidad al ajuste
  python tools/pre_fomc_holdout_a6.py leer       # registra la apertura y recién después calcula el HOLDOUT
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import pre_fomc_limpio_20261127 as P  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from marco_sin_forward import stats_monthly_10vol  # noqa: E402

N01 = NormalDist()
OUT = ROOT / "docs/research/pre_fomc_holdout_a6_20261209"
PRE = OUT / "PREREGISTRO.md"
FAMILIA = "PRE_FOMC_LIMPIO_20Y"
CID = "PRE_FOMC_LIMPIO_20Y::holdout_A5_informativa_A6_20261209"
ALFA = 0.05
_LEER_ORIG = P.leer_m1nt8


def _lector_con_roll(path, *a, **k):
    from edgelab.metasimu.roll_nt8 import ajustar, detectar_rolls
    D = _LEER_ORIG(path, *a, **k)
    simbolo = Path(path).name.split("_")[0]
    return ajustar(D, detectar_rolls(D, simbolo), "razon")


def snaps(ajuste_roll: str) -> dict:
    P.leer_m1nt8 = _lector_con_roll if ajuste_roll == "razon" else _LEER_ORIG
    try:
        return {s: P._extract_cme_snaps(s) for s in P.CORE3}
    finally:
        P.leer_m1nt8 = _LEER_ORIG


def serie_mensual(bloques: tuple[str, ...], ajuste_roll: str) -> tuple[pd.Series, int]:
    """Serie mensual del núcleo (Mini neto, escalado por vol) en los días cuyo bloque A5 está en `bloques` (entrada y salida)."""
    cal = P.build_clean_fomc_calendar()
    feats = snaps(ajuste_roll)
    with costos.estimados_permitidos(P.PRE):
        fric = {s: float(costos.friccion_rt_puntos(s)) for s in P.CORE3}
    filas = []
    for sym, df in feats.items():
        d_list = df.index[(df.index >= "2008-01-01") & (df.index < "2026-10-01")]
        for pos in range(1, len(d_list)):
            d_ent, d_ext = d_list[pos - 1], d_list[pos]
            if d_ext not in cal.index:
                continue
            if not (a5_bloque(int(d_ent.strftime("%Y%m%d"))) in bloques and a5_bloque(int(d_ext.strftime("%Y%m%d"))) in bloques):
                continue
            p_in, v_lag = df.at[d_ent, "px_1400"], df.at[d_ent, "vol20"]
            if not (np.isfinite(p_in) and p_in > 0 and np.isfinite(v_lag) and v_lag > 0):
                continue
            p_out = df.at[d_ext, f"px_{int(cal.at[d_ext, 'exit_hhmm'])}"]
            if not (np.isfinite(p_out) and p_out > 0):
                continue
            w = float(np.clip(0.10 / v_lag, 0.25, 2.0))
            filas.append(dict(sym=sym, d=d_ext, r=w * (float(p_out / p_in - 1.0) - fric[sym] / float(p_in))))
    E = pd.DataFrame(filas)
    idx = feats["ES"].index.intersection(feats["NQ"].index).intersection(feats["YM"].index)
    idx = idx[(idx >= "2008-01-01") & (idx < "2026-10-01")]
    idx = idx[[a5_bloque(int(d.strftime("%Y%m%d"))) in bloques for d in idx]]
    diaria = E.groupby("d").r.mean().reindex(idx).fillna(0.0)
    return diaria.groupby(diaria.index.to_period("M")).sum(), int(E.d.nunique())


def potencia() -> None:
    m0, n0 = serie_mensual(("DESC", "REP"), "ninguno")
    m1, n1 = serie_mensual(("DESC", "REP"), "razon")
    cal = P.build_clean_fomc_calendar()
    ev_h = int(((cal.index >= "2008-01-01") & (cal["blq"] == "HOLDOUT")).sum())
    dias = pd.bdate_range("2008-01-01", "2026-09-30")
    meses_h = len({d.to_period("M") for d in dias if a5_bloque(int(d.strftime("%Y%m%d"))) == "HOLDOUT"})
    st1 = stats_monthly_10vol(m1)
    se = math.sqrt(12 / meses_h)
    z = N01.inv_cdf(1 - ALFA)
    res = dict(desc_rep_sin_ajuste=dict(stats_monthly_10vol(m0), eventos=n0), desc_rep_con_roll=dict(st1, eventos=n1),
               original_publicado=dict(sharpe=0.387, t=1.45, eventos=122), eventos_holdout=ev_h, meses_holdout=meses_h,
               se_sh_holdout=round(se, 3), potencia_efecto_completo=round(N01.cdf(st1["sharpe"] / se - z), 3),
               potencia_mitad=round(N01.cdf(0.5 * st1["sharpe"] / se - z), 3), mde_sh_p80=round((z + N01.inv_cdf(0.8)) * se, 3))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "POTENCIA.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


def leer() -> None:
    from registro_global import exigir_contada
    from edgelab.research import holdout_ventanas as HV
    exigir_contada(str(PRE))
    pot = json.loads((OUT / "POTENCIA.json").read_text(encoding="utf-8"))
    plan = dict(tipo="fijo", efecto=pot["desc_rep_con_roll"]["sharpe"], alfa=ALFA, n=pot["meses_holdout"],
                unidad="Sharpe anual de la serie mensual del núcleo (Mini neto)", potencia=pot["potencia_efecto_completo"],
                fuente_efecto="DESC+REP con el roll ajustado (POTENCIA.json)",
                problemas=[f"potencia {pot['potencia_efecto_completo']} < 0,8: lectura informativa (A6-2)"])
    HV.registrar_apertura_a6(FAMILIA, CID, 20080101, pot["meses_holdout"], plan=plan, informativa=True)
    m, n_ev = serie_mensual(("HOLDOUT",), "razon")
    st = stats_monthly_10vol(m)
    se = math.sqrt(12 / st["meses"])
    z90 = N01.inv_cdf(0.95)
    res = dict(familia=FAMILIA, cid=CID, eventos=n_ev, **st, ic90_sh=[round(st["sharpe"] - z90 * se, 3), round(st["sharpe"] + z90 * se, 3)],
               mde_sh_p80=pot["mde_sh_p80"], por_anio_pct={str(k): round(100 * float(v), 2) for k, v in m.groupby(m.index.year).sum().items()},
               desc_rep=pot["desc_rep_con_roll"], informativa=True, alfa=ALFA)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    m.rename("r_mes").to_csv(OUT / "SERIE_HOLDOUT_MENSUAL.csv")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"potencia": potencia, "leer": leer}[sys.argv[1]]()
