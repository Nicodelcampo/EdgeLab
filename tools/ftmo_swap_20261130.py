"""Swaps de CFD en FTMO Swing 100K con Carril 2: arrastre de Sharpe por financiación nocturna y su efecto en la cuenta.

El simulador de FTMO (`cartera_operativa_20261127._mc_ftmo_100k`, calibrado K28) recentra la serie de Carril 2 al Sharpe creído en vivo
(medido sobre futuros, que ya son exceso de caja). En CFD se paga además la financiación nocturna sobre el nocional abierto: tasa a 13
semanas + recargo del bróker. Como el recentrado borraría un costo restado a la serie, se resta como arrastre de Sharpe:
arrastre = media(nocional/R × (tasa + recargo)/252) / sd(MTM diario) × √252. Cota conservadora: cuenta todas las posiciones como compradas
(Carril 2 es casi todo comprado; un corto cobraría en lugar de pagar).

Uso: python tools/ftmo_swap_20261130.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    sys.path.insert(0, str(p))

import cartera_operativa_20261127 as CO  # noqa: E402

OUT = ROOT / "docs/research/ftmo_swap_20261130"
RECARGOS = (0.0, 0.015, 0.025, 0.03)


def arrastre_sharpe(mtm: np.ndarray, nocional_por_r: np.ndarray, tasa: np.ndarray, recargo: float) -> float:
    costo = nocional_por_r * (tasa + recargo) / 252.0
    return float(costo.mean() / np.std(mtm, ddof=1) * math.sqrt(252.0))


def main():
    c2 = CO.construir_carril2_mtm()
    idx = pd.to_datetime(c2["mtm"].index)
    irx = pd.read_parquet(ROOT / "data/macro_risk_premia/IDX_IRX.parquet")["val"]
    irx.index = pd.to_datetime(irx.index).tz_localize(None) if getattr(irx.index, "tz", None) else pd.to_datetime(irx.index)
    tasa = irx.reindex(irx.index.union(idx)).ffill().reindex(idx).fillna(0.0).to_numpy() / 100.0
    mtm, low = c2["mtm"].to_numpy(float), c2["low"].to_numpy(float)
    nocional = np.asarray(c2["gross100"], float) / 100.0
    rec = idx >= "2019-01-01"
    filas = []
    for rc in RECARGOS:
        a_tot, a_rec = arrastre_sharpe(mtm, nocional, tasa, rc), arrastre_sharpe(mtm[rec], nocional[rec], tasa[rec], rc)
        for sh in (0.35, 0.50, 0.65):
            sh_cfd = sh - a_rec
            y0, yl0 = CO.recentrar_serie(mtm, 0.0, 252.0, low)
            y, yl = CO.recentrar_serie(mtm, sh_cfd, 252.0, low)
            for rb in (300, 400):
                e0 = CO._mc_ftmo_100k(y0 * rb, yl0 * rb, 20000, 20261127)
                e = CO._mc_ftmo_100k(y * rb, yl * rb, 20000, 20261127)
                filas.append(dict(recargo=rc, arrastre_2006_26=round(a_tot, 3), arrastre_2019_26=round(a_rec, 3), sh_futuros=sh,
                                  sh_cfd=round(sh_cfd, 3), R_base=rb, p_cobrar=round(e[2], 3), ev_neto=round(e[3], 0),
                                  ventaja_mes=round(e[4] - e0[4], 1)))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADO.json").write_text(json.dumps(filas, indent=1), encoding="utf-8")
    print(pd.DataFrame(filas).to_string(index=False))


if __name__ == "__main__":
    main()
