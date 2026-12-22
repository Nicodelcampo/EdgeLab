#!/usr/bin/env python3
"""Diagnosticos complementarios para limite_con_respaldo_20261221 (solo DESC):
- tasa de llenado de limite vs respaldo
- resultado en dias sin llenado (ID50, ID57)
- peor dia y subperiodo 2022+
"""
from __future__ import annotations

import json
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


def _resumen_ops(df: pd.DataFrame, n_mkt: int) -> dict:
    e = df[df.clase == "EVENTO"].copy()
    if len(e) == 0:
        return dict(ops=0)
    me = e.fecha // 100
    m_all = pd.Index(sorted((df.fecha // 100).unique()))
    m = e.groupby(me).R.sum().div(n_mkt).reindex(m_all).fillna(0.0)
    sh, _ = sharpe_ic90_bloques(m.to_numpy(float), seed=20261221)
    d_ret = e.groupby("fecha").R.sum().div(n_mkt)
    e22 = e[e.fecha >= 20220101]
    m22 = e22.groupby(e22.fecha // 100).R.sum().div(n_mkt).reindex(m_all[m_all >= 202201]).fillna(0.0)
    sh22, _ = sharpe_ic90_bloques(m22.to_numpy(float), seed=20261221) if len(m22) >= 6 else (0.0, (0.0, 0.0))
    return dict(
        ops=int(len(e)),
        dias=int(e.fecha.nunique()),
        neto=round(float(e.R.mean()), 4),
        costo=round(float(e.costo.mean()), 4),
        R_mes=round(float(m.mean()), 4),
        sharpe=round(float(sh), 2),
        peor_dia=round(float(d_ret.min()), 4),
        neto_2022=round(float(e22.R.mean()), 4) if len(e22) else None,
        R_mes_2022=round(float(m22.mean()), 4) if len(m22) else None,
        sharpe_2022=round(float(sh22), 2) if len(m22) >= 6 else None,
    )


def main() -> int:
    lote = json.loads((DIR / "FICHAS.json").read_text(encoding="utf-8"))
    F_list = F.expandir(lote)
    by_id = {f["id"]: f for f in F_list}
    ops = F.operaciones(F_list, ("DESC",), procesos=1)

    detalles = {}
    for fid, df in ops.items():
        detalles[fid] = _resumen_ops(df, len(by_id[fid]["mercados"]))

    # Tasa de llenado e impacto en dias sin llenado (comparando base vs limite puro)
    pares_fill = [
        ("ID60_MKT_1805_S1", "ID60_LIM_PURO_S1", "ID60_LIM_RESP13_S1"),
        ("ID57_C2VZ_MKT1805_1635_S1", "ID57_C2VZ_LIM_PURO_1635_S1", "ID57_C2VZ_LIM_RESP_COM_1635_S1"),
        ("ID57_IVNQ_MKT1805_1635_S1", "ID57_IVNQ_LIM_PURO_1635_S1", "ID57_IVNQ_LIM_RESP_COM_1635_S1"),
        ("ID50_0930_STOP1", "ID50_LIM025_PURO_S1", "ID50_LIM025_RESP12_50_COM_S1"),
    ]
    llenado = {}
    for base_id, puro_id, resp_id in pares_fill:
        eb = ops[base_id][ops[base_id].clase == "EVENTO"].set_index(["fecha", "mercado"])
        ep = ops[puro_id][ops[puro_id].clase == "EVENTO"].set_index(["fecha", "mercado"])
        er = ops[resp_id][ops[resp_id].clase == "EVENTO"].set_index(["fecha", "mercado"])
        no_fill_idx = eb.index.difference(ep.index)
        fill_idx = eb.index.intersection(ep.index)
        er_nf = er.loc[er.index.intersection(no_fill_idx)]
        llenado[resp_id] = dict(
            ops_base=int(len(eb)),
            ops_llenadas=int(len(fill_idx)),
            ops_no_llenadas=int(len(no_fill_idx)),
            tasa_llenado=round(float(len(fill_idx) / max(len(eb), 1)), 3),
            neto_base_en_no_llenadas=round(float(eb.loc[no_fill_idx, "R"].mean()), 4) if len(no_fill_idx) else None,
            neto_resp_en_no_llenadas=round(float(er_nf["R"].mean()), 4) if len(er_nf) else None,
        )

    out = dict(detalles=detalles, llenado=llenado)
    (DIR / "DIAGNOSTICO.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(llenado, indent=1, ensure_ascii=False))
    for k in (
        "ID60_MKT_1805_S1", "ID60_LIM_PURO_S1", "ID60_LIM_RESP13_S1", "ID60_50_50_RESP13_S1",
        "ID57_C2VZ_MKT1805_1635_S1", "ID57_C2VZ_LIM_RESP_COM_1635_S1", "ID57_C2VZ_LIM_RESP_BASE_1635_S1",
        "ID57_IVNQ_MKT1805_1635_S1", "ID57_IVNQ_LIM_RESP_COM_1635_S1",
        "ID50_0930_SIN_STOP", "ID50_0930_STOP1", "ID50_LIM025_PURO_S1",
        "ID50_LIM025_RESP12_50_COM_S1", "ID50_LIM025_RESP12_100_COM_S1",
    ):
        print(k, detalles[k])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
