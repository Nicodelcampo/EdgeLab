#!/usr/bin/env python3
"""Diagnosticos complementarios para bajistas_y_prima_cboe_20261221 (solo DESC):
- ID33: VXN sobre NQ y ES en 2008-2010 aparte
- ID14: 2022+ y resultado sin los 3 mejores meses
- ID12: combinacion primer breakout 10:00/11:00 vs control positivo (retorno 24h)
- ID15: desglose por los 16 mercados (confasis en 13 nuevos)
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


def _stats(df: pd.DataFrame, n_mkt: int) -> dict:
    e = df[df.clase == "EVENTO"].copy()
    if len(e) == 0:
        return dict(ops=0)
    m_all = pd.Index(sorted((df.fecha // 100).unique()))
    m = e.groupby(e.fecha // 100).R.sum().div(n_mkt).reindex(m_all).fillna(0.0)
    sh, _ = sharpe_ic90_bloques(m.to_numpy(float), seed=20261221)
    top3 = m.nlargest(3).index
    m_no3 = m.drop(index=top3)
    sh_no3, _ = sharpe_ic90_bloques(m_no3.to_numpy(float), seed=20261221) if len(m_no3) >= 6 else (0.0, (0.0, 0.0))
    return dict(
        ops=int(len(e)),
        dias=int(e.fecha.nunique()),
        bruto=round(float(e.bruto.mean()), 4),
        costo=round(float(e.costo.mean()), 4),
        neto=round(float(e.R.mean()), 4),
        R_mes=round(float(m.mean()), 4),
        sharpe=round(float(sh), 2),
        p=round(float(bootstrap_p_mensual(m.to_numpy(float), seed=20261221)), 4),
        sin_top3_R_mes=round(float(m_no3.mean()), 4),
        sin_top3_sharpe=round(float(sh_no3), 2),
    )


def main() -> int:
    lote = json.loads((DIR / "FICHAS.json").read_text(encoding="utf-8"))
    F_list = F.expandir(lote)
    ops = F.operaciones(F_list, ("DESC",), procesos=1)

    # ID33: 2008-2010 aparte para VXN sobre NQ y ES
    d33 = ops["ID33_VXN_NQ_ES_S15"]
    id33_0810 = _stats(d33[(d33.fecha >= 20080101) & (d33.fecha <= 20101231)], 2)
    id33_1126 = _stats(d33[d33.fecha >= 20110101], 2)
    d33_sin = ops["ID33_VXN_NQ_ES_SIN"]
    id33_sin_0810 = _stats(d33_sin[(d33_sin.fecha >= 20080101) & (d33_sin.fecha <= 20101231)], 2)

    # ID14: 2022+, sin top 3 meses, largos vs cortos
    id14 = {}
    for fid in ("ID14_COMPUESTO_S075", "ID14_Z2_SOLO_S075", "ID14_Z1_SOLO_S075", "ID14_SOLO_LARGO_S075", "ID14_SOLO_CORTO_S075"):
        d = ops[fid]
        id14[fid] = dict(todo=_stats(d, 4), desde_2022=_stats(d[d.fecha >= 20220101], 4))

    # ID12: combinada 10:00 o 11:00 (max 1/dia/mercado) y exceso vs control positivo
    d10 = ops["ID12_LARGO_10_S06"]; d11 = ops["ID12_LARGO_11_S06"]
    d12_comb = pd.concat([d10[d10.clase == "EVENTO"], d11[d11.clase == "EVENTO"]], ignore_index=True).drop_duplicates(["fecha", "mercado"])
    ctrl10 = ops["ID12_CTRL_POS_10_S06"]; ctrl10_ev = ctrl10[ctrl10.clase == "EVENTO"]
    m_all = pd.Index(sorted((d10.fecha // 100).unique()))
    m_comb = d12_comb.groupby(d12_comb.fecha // 100).R.sum().div(4).reindex(m_all).fillna(0.0)
    m_ctrl = ctrl10_ev.groupby(ctrl10_ev.fecha // 100).R.sum().div(4).reindex(m_all).fillna(0.0)
    id12 = dict(
        largo_comb_ops=int(len(d12_comb)),
        largo_comb_bruto=round(float(d12_comb.bruto.mean()), 4),
        largo_comb_neto=round(float(d12_comb.R.mean()), 4),
        largo_comb_R_mes=round(float(m_comb.mean()), 4),
        largo_comb_sharpe=round(float(sharpe_ic90_bloques(m_comb.to_numpy(float), seed=20261221)[0]), 2),
        ctrl_pos_ops=int(len(ctrl10_ev)),
        ctrl_pos_neto=round(float(ctrl10_ev.R.mean()), 4),
        ctrl_pos_R_mes=round(float(m_ctrl.mean()), 4),
        exceso_neto_op=round(float(d12_comb.R.mean() - ctrl10_ev.R.mean()), 4),
        dif_R_mes=round(float((m_comb - m_ctrl).mean()), 4),
    )

    # ID15: por mercado en los 16 futuros (18:15) y agrupado por fin de semana
    d15 = ops["ID15_16FUT_1815_S075"]
    ev15 = d15[d15.clase == "EVENTO"]
    por_mkt = {
        m: dict(ops=int(len(g)), bruto=round(float(g.bruto.mean()), 4), costo=round(float(g.costo.mean()), 4), neto=round(float(g.R.mean()), 4))
        for m, g in ev15.groupby("mercado")
    }
    sem_13 = ops["ID15_13NUEVOS_1815_S075"]
    ev13 = sem_13[sem_13.clase == "EVENTO"]
    g_fds = ev13.groupby("fecha").R.mean()
    id15 = dict(
        por_mercado_16=por_mkt,
        nuevos_13_fds=int(len(g_fds)),
        nuevos_13_media_fds=round(float(g_fds.mean()), 4) if len(g_fds) else None,
        nuevos_13_t_fds=round(float(g_fds.mean() / (g_fds.std(ddof=1) / np.sqrt(len(g_fds)))), 2) if len(g_fds) > 2 else None,
    )

    out = dict(
        id33_vxn_2008_2010_s15=id33_0810,
        id33_vxn_2008_2010_sin_stop=id33_sin_0810,
        id33_vxn_2011_2026_s15=id33_1126,
        id14=id14,
        id12=id12,
        id15=id15,
    )
    (DIR / "DIAGNOSTICO.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
