#!/usr/bin/env python3
"""POST_FOMC_DERIVA_20261217: sigue 10 sesiones la reacción 13:55 → 15:15 NY de ZN/ZB y 6E al comunicado del FOMC.

  python tools/post_fomc_deriva_20261217.py

K68: excluye eventos con empalme entre la entrada y la salida. Reglas y decisión: docs/research/post_fomc_deriva_20261217/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

from edgelab.research import movimiento_costo as MC  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402

DIR = ROOT / "docs/research/post_fomc_deriva_20261217"
CALENDARIO = ROOT / "data/m1nt8/us_market_events_calendar_2006_2026.parquet"
GRUPOS = {"BONOS": ("ZN", "ZB"), "EURO": ("6E",)}; PREVIO, REACCION, SESIONES, VENTANA_R, HUECO_SALIDA = 835, 915, 10, 120, 21


def reglas() -> dict[str, pd.DataFrame]:
    cal = pd.read_parquet(CALENDARIO); fomc = {int(d.strftime("%Y%m%d")) for d in cal.index[cal.is_fomc_statement_day]}
    miercoles = {int(d.strftime("%Y%m%d")) for d in cal.index[(cal.day_of_week == 2) & ~cal.is_fomc_statement_day]}
    out = {}
    for g, mercados in GRUPOS.items():
        filas = []
        for s in mercados:
            A = MC.aperturas(s, [PREVIO, REACCION], ("DESC", "REP")).dropna(subset=[PREVIO, REACCION])
            f = A.index.to_numpy(np.int64); p = A[REACCION].to_numpy(float); emp = A.empalme.astype(bool).to_numpy()
            dia = pd.to_datetime(pd.Series(f).astype(str), format="%Y%m%d").to_numpy()
            d1 = pd.Series(np.log(p[1:] / p[:-1]) * 1e4); U = (d1.rolling(VENTANA_R, min_periods=VENTANA_R // 2).std().shift(1) * SESIONES ** 0.5).to_numpy()
            reac = np.log(A[REACCION] / A[PREVIO]).to_numpy() * 1e4
            for i in range(1, len(f) - SESIONES):
                if f[i] not in fomc and f[i] not in miercoles: continue
                j = i + SESIONES; u = U[i - 1]
                if emp[i:j + 1].any() or (dia[j] - dia[i]).astype("timedelta64[D]").astype(int) > HUECO_SALIDA or not np.isfinite(u) or reac[i] == 0: continue
                lado = np.sign(reac[i]); r = lado * np.log(p[j] / p[i]) * 1e4
                c, ca = (MC.costo_pb(s, p[i], escenario=e) for e in ("base", "adverso"))
                filas.append(dict(fecha=int(f[i]), bloque=A.blq.iloc[i], mercado=s, clase="EVENTO" if f[i] in fomc else "NADA", lado=lado,
                                  reaccion_pb=reac[i], unidad_pb=u, bruto=r / u, costo=c / u, R=(r - c) / u, R_adv=(r - ca) / u, stop=False))
        out[g] = pd.DataFrame(filas).sort_values(["fecha", "mercado"], ignore_index=True)
    return out


def main(): print(json.dumps(RF.correr(DIR, reglas), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
