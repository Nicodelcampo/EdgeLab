#!/usr/bin/env python3
"""IBS_RETROCESO_TRASLADO_20261219: la regla congelada RETROCESO_025U con fill «atraviesa» (tools/ibs_retroceso_ejecucion_20261219.py)
trasladada sin cambios a EMD y NKD.

  python tools/ibs_retroceso_traslado_20261219.py

Reglas y decisión: docs/research/ibs_retroceso_traslado_20261219/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path: sys.path.insert(0, str(p))

import ibs_dia_siguiente_rth_20261217 as IBS  # noqa: E402
import ibs_retroceso_ejecucion_20261219 as RE  # noqa: E402
from edgelab.research import lente_direccional as LD  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402

DIR = ROOT / "docs/research/ibs_retroceso_traslado_20261219"
MERCADOS = {"EMD": ("EMD", 0.10), "NKD": ("NKD", 5.0)}   # datos → (símbolo de costo, tick)
MINIMO_DESC = 30


def reglas() -> dict[str, pd.DataFrame]:
    out = {}
    for datos, (costo_sym, tick) in MERCADOS.items():
        t = IBS.tabla(datos)
        s = pd.DataFrame(dict(d=1.0, clase=np.where(t.ibs_prev < IBS.IBS_TOPE, "EVENTO", "NADA"), unidad_pb=t.U, bloque=t.blq), index=t.index)
        x = LD.medir(s, datos, costo_sym, IBS.BLOQUES, entradas={"R": RE.retroceso_atraviesa(RE.K_RETROCESO, tick, RE.HASTA)})
        if ((x.bloque == "DESC") & (x.clase == "EVENTO")).sum() < MINIMO_DESC: continue   # suficiencia de datos (enmienda del pre-registro)
        out[f"RETROCESO_{datos}"] = x.assign(stop=False).drop(columns=["entrada", "vela", "R_base"]).sort_values("fecha", ignore_index=True)
    return out


def main():
    r = RF.correr(DIR, reglas)
    print(json.dumps({k: r[k] for k in ("DESC", "REP", "veredicto") if k in r}, indent=1, ensure_ascii=False, default=float)[:4000])


if __name__ == "__main__":
    main()
