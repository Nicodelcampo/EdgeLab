#!/usr/bin/env python3
"""Contraste pareado mensual para ibs_reentradas_control_20261221 (solo DESC):
Compara GIRO_3 vs FIJA y vs REENT_0/15/30/60/120m en ATR/mes (igual que sniper_reversion_20261221/contraste.py).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.sdk import fichas as F  # noqa: E402
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques  # noqa: E402

DIR = Path(__file__).resolve().parent


def main() -> int:
    lote = json.loads((DIR / "FICHAS.json").read_text(encoding="utf-8"))
    F_list = F.expandir(lote)
    by_id = {f["id"]: f for f in F_list}
    ops = F.operaciones(F_list, ("DESC",), procesos=1)

    W = {}
    resumen = {}
    for k, x in ops.items():
        stop = by_id[k].get("stop_atr") or 1.0
        g = x["riesgo_atr"] if "riesgo_atr" in x.columns else stop
        x = x.assign(a=x["R"] * g)
        e = x[x.clase == "EVENTO"]
        m_all = pd.Index(sorted((x.fecha // 100).unique()))
        m_atr = e.groupby(e.fecha // 100).a.sum().div(4).reindex(m_all).fillna(0.0)
        W[k] = m_atr
        sh, _ = sharpe_ic90_bloques(m_atr.to_numpy(float), seed=20261221)
        m22 = m_atr[m_atr.index >= 202201]
        resumen[k] = dict(
            ops=int(len(e)),
            disparos_med=round(float(e.disparos.mean()), 2) if "disparos" in e.columns else 1.0,
            neto_R=round(float(e.R.mean()), 4),
            atr_mes=round(float(m_atr.mean()), 4),
            atr_mes_2022=round(float(m22.mean()), 4) if len(m22) else None,
            sharpe_atr=round(float(sh), 2),
            peor_mes_atr=round(float(m_atr.min()), 4),
        )

    M = pd.DataFrame(W).fillna(0.0)
    contrastes = {}
    for sfx in ("05", "10"):
        g = f"GIRO_3_{sfx}"
        for other in (f"FIJA_{sfx}", f"REENT_0m_{sfx}", f"REENT_15m_{sfx}", f"REENT_30m_{sfx}", f"REENT_60m_{sfx}", f"REENT_120m_{sfx}", "FIJA_SIN_STOP"):
            d = (M[g] - M[other]).to_numpy(float)
            sd = float(d.std(ddof=1))
            t = float(d.mean() / (sd / math.sqrt(len(d)))) if sd > 0 else 0.0
            contrastes[f"{g} - {other}"] = dict(
                dif_atr_mes=round(float(d.mean()), 4),
                t=round(t, 2),
                p=round(float(bootstrap_p_mensual(d, seed=20261221)), 4),
            )
        # Reentradas sin disparador vs FIJA
        for other in (f"REENT_0m_{sfx}", f"REENT_30m_{sfx}", f"REENT_60m_{sfx}", f"REENT_120m_{sfx}"):
            d = (M[other] - M[f"FIJA_{sfx}"]).to_numpy(float)
            sd = float(d.std(ddof=1))
            t = float(d.mean() / (sd / math.sqrt(len(d)))) if sd > 0 else 0.0
            contrastes[f"{other} - FIJA_{sfx}"] = dict(
                dif_atr_mes=round(float(d.mean()), 4),
                t=round(t, 2),
                p=round(float(bootstrap_p_mensual(d, seed=20261221)), 4),
            )

    out = dict(resumen=resumen, contrastes_atr_mes=contrastes)
    (DIR / "DIAGNOSTICO.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("=== RESUMEN (ATR/mes comparable) ===")
    for k, v in resumen.items():
        print(f"  {k:16s} ops={v['ops']:4d} disp={v['disparos_med']:.2f} netoR={v['neto_R']:+.3f} ATR/m={v['atr_mes']:+.4f} 2022+={v['atr_mes_2022']} Sh={v['sharpe_atr']:+.2f} peor={v['peor_mes_atr']:+.2f}")
    print("=== CONTRASTES ===")
    for k, v in contrastes.items():
        print(f"  {k:28s} dif={v['dif_atr_mes']:+.4f} t={v['t']:+.2f} p={v['p']:.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
