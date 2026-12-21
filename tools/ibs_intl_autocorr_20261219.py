#!/usr/bin/env python3
"""IBS_INTL_AUTOCORR_20261219: IBS bajo (< 0,10) en el cierre local → comprar la sesión local siguiente, en la canasta de 6 índices
internacionales CFD, SÓLO cuando la autocorrelación diaria de los 252 días previos del mismo índice es negativa (régimen de reversión).

  python tools/ibs_intl_autocorr_20261219.py --contar   # sólo frecuencia en DESC, no mira ganancias
  python tools/ibs_intl_autocorr_20261219.py            # edgelab.sdk.regla_fija: DESC y REP si nomina

Mecanismo (literatura, `docs/research/SSRN_COMBINACIONES_20261219.md` C5): las reglas de reversión diaria funcionan cuando la
autocorrelación de los retornos diarios es negativa (doc 210, S&P 1950–2016). K61: autocorrelación con retornos hasta el cierre del día d
(el de la señal). K68: como `ibs_rth_intl_motor_20261219` (pares no contiguos fuera). Regla y decisión: PREREGISTRO.md de la campaña."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path: sys.path.insert(0, str(p))

from evaluar_ibs_global_sectores_20261214 import INTL_6_CFG  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402
from edgelab.sdk.datos import cargar_sesiones_dukascopy_m1  # noqa: E402
from edgelab.sdk.stats import bloques_contiguos  # noqa: E402

DIR = ROOT / "docs/research/ibs_intl_autocorr_20261219"
UMBRAL, VENTANA_R, VENTANA_AC, HUECO_DIAS = 0.10, 120, 252, 4


def pares(inst: str, tz: str, ap: int, ci: int, mi: int, mv: int, bloques: tuple[str, ...]) -> pd.DataFrame:
    """Por sesión operada d+1: IBS y autocorrelación (252 días hasta d) de la víspera d; bruto, costo en R como la campaña base."""
    s = cargar_sesiones_dukascopy_m1(inst, tz, ap, ci, mi, min_velas=mv, bloques=bloques)
    fe = s.fecha.to_numpy(np.int64); bid = bloques_contiguos(fe, s.blq.to_numpy(str))
    ibs = ((s.c - s.l) / (s.h - s.l)).to_numpy(float)
    pb = (np.log(s.p_ibs / s.o) * 1e4).to_numpy(float)
    U = pd.Series(pb).rolling(VENTANA_R, min_periods=VENTANA_R // 2).std().shift(1).to_numpy(float)
    r = pd.Series(np.log(s.c.to_numpy(float))).diff()
    ac = r.rolling(VENTANA_AC, min_periods=VENTANA_AC // 2).corr(r.shift(1)).to_numpy(float)   # hasta el cierre de d, incluido
    costo_pb = (s.spread / s.o * 1e4).to_numpy(float)
    dias = pd.to_datetime(pd.Series(fe).astype(str), format="%Y%m%d")
    ok = (bid[1:] == bid[:-1]) & (dias.diff().dt.days.to_numpy()[1:] <= HUECO_DIAS) & np.isfinite(ibs[:-1]) & np.isfinite(U[1:]) & (U[1:] > 0) & np.isfinite(ac[:-1])
    j = np.flatnonzero(ok) + 1
    return pd.DataFrame(dict(mercado=inst, fecha=fe[j], bloque=s.blq.to_numpy(str)[j], ibs=ibs[j - 1], ac=ac[j - 1],
                             bruto=pb[j] / U[j], costo=costo_pb[j] / U[j]))


def reglas(bloques: tuple[str, ...] = ("DESC", "REP")) -> dict[str, pd.DataFrame]:
    x = pd.concat([pares(*c, bloques=bloques) for c in INTL_6_CFG], ignore_index=True)
    x = x[x.ibs < UMBRAL]
    clase = np.where(x.ac < 0, "EVENTO", "NADA")   # NADA = la misma operación IBS con autocorrelación ≥ 0 (placebo)
    return {"IBS_INTL6_AC_NEG": pd.DataFrame(dict(fecha=x.fecha, bloque=x.bloque, clase=clase, mercado=x.mercado, ac=x.ac,
                                                  bruto=x.bruto, costo=x.costo, R=x.bruto - x.costo, R_adv=x.bruto - 3.0 * x.costo,
                                                  stop=False)).sort_values("fecha", ignore_index=True)}


def contar() -> dict:
    x = reglas(("DESC",))["IBS_INTL6_AC_NEG"]; meses = (x.fecha // 100).nunique()
    return dict(meses=int(meses), ibs=len(x), eventos=int((x.clase == "EVENTO").sum()), eventos_mes=round(float((x.clase == "EVENTO").sum()) / meses, 2),
                por_mercado=x[x.clase == "EVENTO"].groupby("mercado").size().to_dict())


def main():
    a = argparse.ArgumentParser(); a.add_argument("--contar", action="store_true"); k = a.parse_args()
    print(json.dumps(contar() if k.contar else RF.correr(DIR, reglas), indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
