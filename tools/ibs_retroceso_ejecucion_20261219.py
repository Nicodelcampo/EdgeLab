#!/usr/bin/env python3
"""IBS_RETROCESO_EJECUCION_20261219: la entrada RETROCESO_025U de la lente IBS con fill «atraviesa» (límite al tick, un tick más allá)
contra el «toca» de la lente. Misma señal, salida, unidad y costos que `tools/ibs_lente_direccional_20261217.py`.

  python tools/ibs_retroceso_ejecucion_20261219.py

K61: el límite se conoce a las 09:30 (apertura menos 0,25 U de la víspera). K68: como la lente.
Reglas y decisión: docs/research/ibs_retroceso_ejecucion_20261219/PREREGISTRO.md."""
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
from edgelab import instruments as INS  # noqa: E402
from edgelab.research import lente_direccional as LD  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402

DIR = ROOT / "docs/research/ibs_retroceso_ejecucion_20261219"
K_RETROCESO, HASTA = 0.25, "12:00"
TICK = {"ES": INS.ES.tick_size, "NQ": INS.NQ.tick_size, "YM": INS.YM.tick_size, "RTY": 0.10}   # RTY/M2K: especificación CME


def retroceso_atraviesa(k: float, tick: float, hasta: str):
    """Entrada de la lente (misma firma, precios en log). Sólo compras (la señal IBS es siempre d = +1)."""
    def f(o, h, l, c, u, prev_l, gap):
        limite = np.floor(np.exp(o[0] - k * u) / tick + 1e-9) * tick
        umbral = np.log(limite - tick) + 1e-12
        i = LD._primero(l <= umbral, 0, LD._m(hasta))
        return (i, min(np.log(limite), o[i])) if i is not None else None
    return f


def filas() -> pd.DataFrame:
    out = []
    for datos, micro in IBS.INDICES.items():
        t = IBS.tabla(datos)
        s = pd.DataFrame(dict(d=1.0, clase=np.where(t.ibs_prev < IBS.IBS_TOPE, "EVENTO", "NADA"), unidad_pb=t.U, bloque=t.blq), index=t.index)
        E = {"RETROCESO_025U_TOCA": LD.retroceso(K_RETROCESO, HASTA), "RETROCESO_025U_ATRAVIESA": retroceso_atraviesa(K_RETROCESO, TICK[datos], HASTA)}
        out.append(LD.medir(s, datos, micro, IBS.BLOQUES, entradas=E))
    return pd.concat(out, ignore_index=True)


_CACHE: dict[str, pd.DataFrame] = {}


def todas() -> pd.DataFrame:
    if "x" not in _CACHE: _CACHE["x"] = filas()
    return _CACHE["x"]


def reglas() -> dict[str, pd.DataFrame]:
    x = todas().assign(stop=False)
    return {e: g.drop(columns=["entrada", "vela", "R_base"]).sort_values(["fecha", "mercado"], ignore_index=True) for e, g in x.groupby("entrada")}


def perdidas() -> dict:
    """Descriptivo: operaciones con señal que «tocan» pero no «atraviesan», y su R con el fill optimista."""
    x = todas(); x = x[x.clase == "EVENTO"]
    k = ["fecha", "mercado"]; T = x[x.entrada == "RETROCESO_025U_TOCA"].set_index(k); A = x[x.entrada == "RETROCESO_025U_ATRAVIESA"].set_index(k)
    solo = T.loc[T.index.difference(A.index)]
    out = {}
    for b in ("DESC", "REP"):
        tb, sb, ab = T[T.bloque == b], solo[solo.bloque == b], A[A.bloque == b]
        out[b] = dict(toca=int(len(tb)), atraviesa=int(len(ab)), perdidas=int(len(sb)), R_perdidas=round(float(sb.R.mean()), 4) if len(sb) else None,
                      R_toca=round(float(tb.R.mean()), 4), R_atraviesa=round(float(ab.R.mean()), 4) if len(ab) else None)
    return out


def main():
    r = RF.correr(DIR, reglas, extra={"perdidas": perdidas()})
    print(json.dumps({k: v for k, v in r.items() if k in ("DESC", "REP", "veredicto", "perdidas")}, indent=1, ensure_ascii=False, default=float)[:5000])


if __name__ == "__main__":
    main()
