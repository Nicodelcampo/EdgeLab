#!/usr/bin/env python3
"""Firma de régimen del generador sobre un pool as-of (Pool B): ¿lo elegido rinde más que lo elegido al azar, y cómo decae?

Pre-registro: docs/research/firma_regimen_generador_20261208/PREREGISTRO.md (commit 44b292f3e, registro global
FIRMA-REGIMEN-GENERADOR-20261208, 3 pruebas). Reutiliza `tools/run_motor_regimen_2etapas.py::_construir_pool_b` y
`edgelab.research.motor_regimen_2etapas.seleccionar_etapa1` / `replicar_etapa2`; lo nuevo es el nulo de selección por fold y la
curva de ventaja por horizonte (lo que distingue régimen, ventaja estructural y sobreajuste).

  python tools/firma_regimen_generador.py [--pool cache.pkl]
"""
from __future__ import annotations

import json
import pickle
import sys
import warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.research import motor_regimen_2etapas as MR  # noqa: E402

OUT = ROOT / "docs/research/firma_regimen_generador_20261208"
PASO, H, B, T0 = 21, 12, 500, 264


def _sel_s1(u, t):
    e1 = MR.seleccionar_etapa1(u, t - 84 - 180, t - 84, k_top=20, min_ops_is=20, min_dias_is=20, max_friccion_rel=0.08,
                               min_meseta=0.50, max_por_grupo=2)
    return list(MR.replicar_etapa2(u, list(e1["indices"]), t - 84, t, min_ops_rep=10, min_dias_rep=10, alpha_bh=0.15)["sobrevivientes"])


def _sel_s2(u, t):
    return list(MR.seleccionar_etapa1(u, t - 189, t, k_top=10, min_ops_is=20, min_dias_is=20, max_friccion_rel=0.08,
                                      min_meseta=0.35, max_por_grupo=2, max_corr_mismo_grupo=0.45)["indices"])


def _sel_s3(u, t):
    R, C = np.nan_to_num(u.R[t - 189:t]), u.C[t - 189:t]
    n = C.sum(0)
    mu = np.where(n >= 20, R.sum(0) / np.maximum(n, 1), -np.inf)
    idx = np.argsort(-mu)[:10]
    return [int(j) for j in idx if np.isfinite(mu[j]) and mu[j] > 0]


SELECTORES = {"S1_2etapas": (_sel_s1, 264), "S2_1etapa_meseta_decorr": (_sel_s2, 189), "S3_topk_ingenuo": (_sel_s3, 189)}


def analizar(u, seed: int = 20261208) -> dict:
    R = np.nan_to_num(u.R)
    d, m = R.shape
    stops = [t for t in range(T0, d, PASO)]
    # M[f, h, j]: R medio por día de la celda j en el bloque h (21 sesiones) después del fold f
    M = np.full((len(stops), H, m), np.nan)
    for f, t in enumerate(stops):
        for h in range(H):
            a, b = t + h * PASO, t + (h + 1) * PASO
            if b <= d:
                M[f, h] = R[a:b].mean(0)
    rng = np.random.default_rng(seed)
    fam = np.asarray(u.familias)
    out = {"pool": dict(sesiones=int(d), celdas=int(m), desde=int(u.fechas[0]), hasta=int(u.fechas[-1]), folds=len(stops))}
    for nom, (fn, look) in SELECTORES.items():
        els = [fn(u, t) for t in stops]
        elig = [np.flatnonzero(u.C[t - look:t].sum(0) >= 20) for t in stops]
        act = [f for f in range(len(stops)) if els[f] and len(elig[f])]
        sel = np.array([np.nanmean(M[f][:, els[f]], axis=1) for f in act])          # (F, H)
        nul = np.zeros((B, len(act), H))
        for b in range(B):
            for i, f in enumerate(act):
                k = min(len(els[f]), len(elig[f]))
                nul[b, i] = np.nanmean(M[f][:, rng.choice(elig[f], k, replace=False)], axis=1)
        S = np.nanmean(sel, axis=0)
        Sb = np.nanmean(nul, axis=1)                                                    # (B, H)
        s13, sb13 = np.nanmean(sel[:, :3]), np.nanmean(nul[:, :, :3], axis=(1, 2))
        s1012, sb1012 = np.nanmean(sel[:, 9:12]), np.nanmean(nul[:, :, 9:12], axis=(1, 2))
        dif_fold = np.nanmean(sel[:, :3], axis=1) - np.nanmean(nul[:, :, :3], axis=(0, 2))
        r13 = np.nanmean(sel[:, :3], axis=1)
        r13 = r13[np.isfinite(r13)]
        todos = [j for f in act for j in els[f]]
        uniq, cnt = np.unique(todos, return_counts=True)
        fam_c = {str(k): int(v) for k, v in zip(*np.unique(fam[todos], return_counts=True))} if todos else {}
        out[nom] = dict(
            folds_activos=len(act), folds_totales=len(stops), elegidas_media=float(np.mean([len(els[f]) for f in act])) if act else 0.0,
            celdas_distintas=int(len(uniq)), n_efectivo_elecciones=float(cnt.sum() ** 2 / (cnt ** 2).sum()) if len(cnt) else 0.0,
            concentracion_familia=dict(sorted(fam_c.items(), key=lambda x: -x[1])[:6]),
            ventaja_por_h=[float(S[h] - np.nanmedian(Sb[:, h])) for h in range(H)],
            p_por_h=[float(np.mean(Sb[:, h] >= S[h])) for h in range(H)],
            ventaja_1_3=float(s13 - np.median(sb13)), p_1_3=float(np.mean(sb13 >= s13)),
            mde_1_3_pot80=float(np.std(sb13) * (1.645 + 0.842)),
            ventaja_10_12=float(s1012 - np.nanmedian(sb1012)),
            folds_con_ventaja_pos=float(np.mean(dif_fold > 0)),
            R_neto_elegido_1_3=float(np.mean(r13)), t_R_neto_elegido_1_3=float(np.mean(r13) / (np.std(r13, ddof=1) / np.sqrt(len(r13)))) if len(r13) > 2 else 0.0,
            R_neto_azar_1_3=float(np.median(sb13)),
            R_neto_elegido_10_12=float(s1012), R_neto_elegido_por_h=[float(x) for x in S],
        )
    ps = sorted((out[k]["p_1_3"], k) for k in SELECTORES)
    q, prev = {}, 1.0
    for i in range(len(ps) - 1, -1, -1):
        prev = min(prev, ps[i][0] * len(ps) / (i + 1)); q[ps[i][1]] = prev
    for k in SELECTORES:
        out[k]["q_bh_1_3"] = q[k]
    return out


def main(a: list[str]) -> None:
    warnings.filterwarnings("ignore")
    if "--pool" in a:
        u = pickle.load(open(a[a.index("--pool") + 1], "rb"))
    else:
        from tools import run_motor_regimen_2etapas as RMR
        u = RMR._construir_pool_b()
    res = analizar(u)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADOS.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
