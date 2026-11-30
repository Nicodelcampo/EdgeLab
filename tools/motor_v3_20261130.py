"""MOTOR_V3 (EF2, sólo DESC+REP): exceso de caja nativo, topes por activo y arquetipo y tres criterios de selección.

Pre-registro: docs/research/motor_v3_20261130/PREREGISTRO.md (3 pruebas). Reutiliza el caché sellado de V2 (filas DESC+REP), el selector
fechado y la medida de exceso de `tools/metasimu_v2_holdout.py` (rf_diaria, cobra_rf). No lee HOLDOUT, EMBARGO ni TERMINAL.

Uso: python tools/motor_v3_20261130.py [--cartera]   (--cartera imprime la selección vigente del origen 2026 con topes)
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

import metasimu_v2_holdout as H  # noqa: E402
from edgelab.metasimu.fechas_publicacion import habilitada  # noqa: E402
from edgelab.metasimu.maquina_tiempo import compute_col_stats  # noqa: E402

OUT = ROOT / "docs/research/motor_v3_20261130"
K, TOPE_ACTIVO, TOPE_ARQ = 10, 2, 4
ORIGENES = tuple(range(2010, 2026))


def seleccionar_con_topes(cat: pd.DataFrame, M: np.ndarray, TR: np.ndarray, f: np.ndarray, dr: np.ndarray, org: int,
                          topes: bool = True) -> np.ndarray:
    """Top-K por t de `M` sobre DESC+REP anteriores al origen, con generador fechado simétrico y topes por activo y arquetipo."""
    gm = ((cat["null_kind"].to_numpy() == "REAL") & cat["is_prior_sym"].to_numpy()
          & np.asarray([habilitada(rn, org) for rn in cat["rule_name"]], dtype=bool))
    st = compute_col_stats(M, TR, (f < org) & dr, f, min_days=160)
    cands = np.flatnonzero(gm & st["ok"].to_numpy())
    orden = cands[np.argsort(-st["t"].to_numpy()[cands])]
    if not topes:
        return orden[:K]
    sel, por_activo, por_arq = [], {}, {}
    act, arq = cat["asset_key"].to_numpy(), cat["archetype"].to_numpy()
    for j in orden:
        if por_activo.get(act[j], 0) >= TOPE_ACTIVO or por_arq.get(arq[j], 0) >= TOPE_ARQ:
            continue
        sel.append(j)
        por_activo[act[j]] = por_activo.get(act[j], 0) + 1
        por_arq[arq[j]] = por_arq.get(arq[j], 0) + 1
        if len(sel) == K:
            break
    return np.asarray(sel, dtype=np.int64)


def main():
    from registro_global import exigir_contada
    exigir_contada(OUT / "PREREGISTRO.md")
    cat, z, f, dr, cal = H._cache()
    R1, RT, TR, P = (z[k].astype(np.float64) for k in ("r1", "r_timing", "tr", "p_daily"))
    rf = H.rf_diaria(f)[:, None] * H.cobra_rf(cat)[None, :]
    RX = np.where(dr[:, None], R1 - np.nan_to_num(P) * rf, np.nan)       # exceso, sólo DESC+REP
    variantes = {"V2_ref": (R1, False), "V3-T": (R1, True), "V3-X": (RX, True), "V3-M": (RT, True)}
    res = {}
    for nom, (Msel, topes) in variantes.items():
        tot, tim, n_act, conc = [], [], [], []
        for y in ORIGENES:
            org = y * 10000 + 101
            sel = seleccionar_con_topes(cat, Msel, TR, f, dr, org, topes)
            filas = (f // 10000 == y) & dr
            w = np.ones(len(sel)) / len(sel)
            tot.append(H.serie(RX, f, cal, filas, sel))
            tim.append(H.serie(RT, f, cal, filas, sel))
            is_rows = np.flatnonzero((f < org) & dr)[-756:]
            X = np.nan_to_num(RX[np.ix_(is_rows, sel)])
            C = np.cov(X.T)
            rc = w * (C @ w) / (w @ C @ w)
            act = cat["asset_key"].to_numpy()[sel]
            n_act.append(len(set(act)))
            conc.append(float(max(pd.Series(rc, index=act).groupby(level=0).sum())))
        res[nom] = dict(exceso=H.stats(pd.concat(tot)), timing=H.stats(pd.concat(tim)),
                        activos_distintos_medio=round(float(np.mean(n_act)), 1),
                        riesgo_del_activo_mas_pesado=round(float(np.mean(conc)), 2))
    ref, t3 = res["V2_ref"]["exceso"]["sh"], res["V3-T"]["exceso"]["sh"]
    res["regla_operativa"] = dict(adopta="V3-T" if t3 >= ref - 0.15 else "V2",
                                  motivo=f"V3-T {t3} contra V2 {ref} (umbral V2 − 0,15)")
    sel26 = seleccionar_con_topes(cat, R1, TR, f, dr, 20260101, True)
    res["cartera_vigente_V3T_2026"] = cat.iloc[sel26][["strat_id", "rule_name", "asset_key", "archetype"]].to_dict("records")
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
