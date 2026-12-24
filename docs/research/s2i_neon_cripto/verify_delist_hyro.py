#!/usr/bin/env python3
"""Exact 1H & 1H-EXT HyroTrader check WITH -30% delist penalty included (A5 DESC ONLY)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(r"E:\EdgeLab-wt-s2i-neon-kaggle-20261221")
DIR = ROOT / "docs/research/s2i_neon_cripto"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(DIR))

import local_forensic_audit_top_byb as LFA  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.propfirm import cuenta  # noqa: E402


def main() -> None:
    pan = LFA.load_local_panel()
    C = pan["C"]
    uniq_days = pd.DatetimeIndex(sorted(C.index.normalize().unique()))
    blq_d = np.array([a5_bloque(int(d.strftime("%Y%m%d"))) for d in uniq_days])
    desc_days = uniq_days[(blq_d == "DESC") & (uniq_days >= pd.Timestamp("2022-01-01"))]

    cands = [
        ("B_BYB_COMBO_FCARRY_42_K6H12_4H", "COMBO_FCARRY_42", 6, 12, 1),
        ("B_BYB_COMBO_FCARRY_42_K5H10_8H", "COMBO_FCARRY_42", 5, 10, 2),
        ("B_BYB_COMBO_FCARRY_42_K4H10_8H", "COMBO_FCARRY_42", 4, 10, 2),
        ("B_BYB_COMBO_TRIPLE_42_K4H10_4H", "COMBO_TRIPLE_42", 4, 10, 1),
        ("B_BYB_COMBO_TRIPLE_42_K4H10_8H", "COMBO_TRIPLE_42", 4, 10, 2),
    ]
    W_map = {
        cid: LFA.build_weights_deadband_py(pan["scores_byb"][sk], pan["E_byb"].to_numpy(), pan["inv_vol"].to_numpy(), ks, hr, stp)
        for cid, sk, ks, hr, stp in cands
    }
    used = sorted({C.columns[j] for W in W_map.values() for j in np.flatnonzero(np.any(W != 0, axis=0))})
    C1, H1, L1 = LFA.load_1h_panel_for_syms(used, desc_days)
    m1 = C1.index.normalize().isin(desc_days)
    C1, H1, L1 = C1.loc[m1], H1.loc[m1], L1.loc[m1]
    t1 = C1.index
    d1 = t1.normalize()
    t4 = t1.floor("4h")
    C1p = C1.shift(1)
    R1c = (C1 / C1p - 1.0).clip(-0.95, 1.5).fillna(0.0)
    R1h = (H1 / C1p - 1.0).clip(-0.95, 1.5).fillna(0.0)
    R1l = (L1 / C1p - 1.0).clip(-0.95, 1.5).fillna(0.0)
    miss = [s for s in used if s not in C1.columns]
    if miss:
        r4m = pd.DataFrame(pan["R"][miss].reindex(t4).fillna(0.0).to_numpy() / 4.0, index=t1, columns=miss)
        R1c = pd.concat([R1c, r4m], axis=1)
        R1h = pd.concat([R1h, r4m.clip(lower=0.0)], axis=1)
        R1l = pd.concat([R1l, r4m.clip(upper=0.0)], axis=1)
    cols1 = list(R1c.columns)

    rows = []
    for cid, sk, ks, hr, stp in cands:
        W_df = pd.DataFrame(W_map[cid], index=C.index, columns=C.columns)
        wh = W_df.shift(1).fillna(0.0)
        dw = (wh - wh.shift(1).fillna(0.0)).abs().sum(axis=1)
        dmask = (wh != 0.0) & (~pan["Rv"])
        dhits = int(dmask.to_numpy().sum())
        dpen = (dmask * (-0.30 * wh.abs())).sum(axis=1)
        pg = (wh * pan["R"]).sum(axis=1) + (-wh * pan["F_bar"]).sum(axis=1) + dpen
        p10 = (pg - 0.0005 * dw).resample("D").sum().reindex(desc_days).fillna(0.0)
        p20 = (pg - 0.0010 * dw).resample("D").sum().reindex(desc_days).fillna(0.0)
        agr = float(wh.abs().sum(axis=1).resample("D").mean().reindex(desc_days).mean())
        w1 = wh.reindex(index=t4, columns=cols1).fillna(0.0)
        w1.index = t1
        is4 = (t1.hour % 4 == 0).astype(float)
        f1 = ((-wh * pan["F_bar"]).sum(axis=1) + dpen).reindex(t4).fillna(0.0).to_numpy() * is4
        c10 = (-0.0005 * dw).reindex(t4).fillna(0.0).to_numpy() * is4
        c20 = (-0.0010 * dw).reindex(t4).fillna(0.0).to_numpy() * is4
        r1p = (w1 * R1c).sum(axis=1).to_numpy()
        r1w = (w1.clip(lower=0.0) * R1l + w1.clip(upper=0.0) * R1h).sum(axis=1).to_numpy()
        for lbl, p_d, cc in (("10bps", p10, c10), ("20bps", p20, c20)):
            eq = pd.Series(r1p + f1 + cc, index=t1)
            cum = eq.groupby(d1).cumsum()
            ext = (cum - eq) + r1w + f1 + cc
            m1h = np.minimum(cum.groupby(d1).min().reindex(desc_days).fillna(0.0), np.minimum(p_d, 0.0))
            mext = np.minimum(ext.groupby(d1).min().reindex(desc_days).fillna(0.0), m1h)
            h1 = cuenta.evaluar(p_d.to_numpy(), m1h.to_numpy(), ["HYRO_UN_PASO", "HYRO_DOS_PASOS"],
                                vols=(0.10, 0.12, 0.15, 0.18, 0.20), dias_anio=365,
                                costo_plano_1x=0.0020 * agr, caminos=6000, root=ROOT)
            he = cuenta.evaluar(p_d.to_numpy(), mext.to_numpy(), ["HYRO_UN_PASO", "HYRO_DOS_PASOS"],
                                vols=(0.10, 0.12, 0.15, 0.18, 0.20), dias_anio=365,
                                costo_plano_1x=0.0020 * agr, caminos=6000, root=ROOT)
            sh = float(math.sqrt(365.0) * p_d.mean() / p_d.std(ddof=1))
            u15 = h1["tabla"]["HYRO_UN_PASO|vol15|contraida"]
            u15z = h1["tabla"]["HYRO_UN_PASO|vol15|cero"]
            u20 = h1["tabla"]["HYRO_UN_PASO|vol20|contraida"]
            u20z = h1["tabla"]["HYRO_UN_PASO|vol20|cero"]
            e15 = he["tabla"]["HYRO_UN_PASO|vol15|contraida"]
            e15z = he["tabla"]["HYRO_UN_PASO|vol15|cero"]
            print(
                f"{cid:32s} {lbl} (dh={dhits}) | Sh={sh:.3f} | "
                f"1H@15%: p12={u15['p_retiro12']}({u15z['p_retiro12']}) net={u15['neto12']}({u15z['neto12']}) | "
                f"1H@20%: p12={u20['p_retiro12']}({u20z['p_retiro12']}) net={u20['neto12']}({u20z['neto12']}) apta1H={h1['apta']} | "
                f"EXT@15%: p12={e15['p_retiro12']}({e15z['p_retiro12']}) net={e15['neto12']}({e15z['neto12']}) aptaEXT={he['apta']}"
            )
            rows.append({
                "id": cid, "cost": lbl, "delist_hits": dhits, "sh": round(sh, 3),
                "min_1h_pct": round(float(m1h.min() * 100.0), 2),
                "min_ext_pct": round(float(mext.min() * 100.0), 2),
                "apta_1h": h1["apta"], "elegido_1h": h1["elegido"],
                "apta_ext": he["apta"], "elegido_ext": he["elegido"],
                "u15_1h": u15, "u15z_1h": u15z, "u20_1h": u20, "u20z_1h": u20z,
                "e15_ext": e15, "e15z_ext": e15z,
            })
    (DIR / "VERIFY_DELIST_HYRO_1H.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
