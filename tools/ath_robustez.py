#!/usr/bin/env python3
"""Robustez de las candidatas ATH (pre-registro docs/research/ath_plantillas_20261209/PREREGISTRO_ROBUSTEZ.md): mesetas en DESC,
permutación de signo por mes y Monte Carlo de la secuencia (DESC + REP ya publicados). Diagnóstico, no selecciona.

  python tools/ath_robustez.py
"""
import json, sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import ath_lote2 as L2  # noqa: E402
import ath_plantillas as P  # noqa: E402

OUT = P.OUT
RNG = np.random.default_rng(20261211)


def r_neto(B, X, bloque="DESC"):
    X = X[B["blq"][X.k0.to_numpy()] == bloque].reset_index(drop=True)
    px, _, _ = L2.escanear(B, X); return L2.r_de(B, X, px, "base")[1]


def mesetas():
    res = {}
    g = {}
    for u in (0.05, 0.10, 0.15, 0.20, 0.25):
        for s in (0.4, 0.5, 0.6, 0.7):
            ops, _ = P.correr_ibs("DESC", sym="NQ", umbral=u, salida=s, placebo=False); g[f"{u}|{s}"] = (float(ops.R.mean()), int(len(ops)))
    res["IBS-NQ"] = dict(celdas=g, plantilla="0.1|0.5")
    B = L2.base("GC"); g = {}
    for c in (100, 140, 175, 220, 260):
        for st in (0.003, 0.004, 0.005, 0.006, 0.007):
            r = r_neto(B, L2.regla_donch(B, "DESC", np.full(len(B["c"]), st), canal=c)); g[f"{c}|{st}"] = (float(r.mean()), int(len(r)))
    res["DONCH-GC"] = dict(celdas=g, plantilla="175|0.005")
    B = L2.base("NQ"); g = {}
    for n in (5, 7, 9, 12, 15, 20):
        r = r_neto(B, L2.regla_tt(B, n)); g[str(n)] = (float(r.mean()), int(len(r)))
    res["TT-NQ"] = dict(celdas=g, plantilla="9")
    for k, v in res.items():
        R = np.array([x[0] for x in v["celdas"].values()]); v["frac_pos"] = float((R > 0).mean()); v["mediana"] = float(np.median(R))
        v["R_plantilla"] = v["celdas"][v["plantilla"]][0]
    return res


def series():
    A = OUT; S = {}
    for nom, archivos in {"IBS-NQ": ["OPS_IBS_DESC", "OPS_IBS_REP"], "DONCH-GC": ["OPS_DONCH-GC_DESC", "OPS_DONCH-GC_REP"],
                          "TT-NQ": ["OPS_TT-NQ_DESC", "OPS_TT-NQ_REP"]}.items():
        o = pd.concat([pd.read_csv(A / f"{f}.csv.gz", parse_dates=["entrada"]) for f in archivos]).sort_values("entrada")
        S[nom] = o
    return S


def perm_y_mc(o):
    m = o.groupby(o.entrada.dt.to_period("M")).R.sum(); x = m.to_numpy(); obs = x.mean()
    flips = RNG.choice([-1, 1], (10000, len(x))) * x; p_perm = float((flips.mean(1) >= obs).mean())
    mdd, racha, anio_neg = [], [], []
    for _ in range(10000):
        y = x[RNG.integers(0, len(x), len(x))]; eq = np.cumsum(y)
        mdd.append((eq - np.maximum.accumulate(eq)).min())
        neg = (y < 0).astype(int); best = cur = 0
        for v in neg:
            cur = cur + 1 if v else 0; best = max(best, cur)
        racha.append(best); anio_neg.append((pd.Series(y).rolling(12).sum() < 0).mean())
    q = lambda a: [float(np.quantile(a, z)) for z in (0.05, 0.5, 0.95)]  # noqa: E731
    return dict(meses=len(x), R_mes=float(obs), p_perm_signo=p_perm, MDD_R_p5_p50_p95=q(mdd), racha_meses_neg=q(racha),
                frac_ventanas_12m_negativas=q(anio_neg))


def main():
    res = dict(mesetas=mesetas(), mc={k: perm_y_mc(o) for k, o in series().items()})
    (OUT / "RESULTADO_ROBUSTEZ.json").write_text(json.dumps(res, indent=1), encoding="utf-8"); print(json.dumps(res, indent=1)[:4000])


if __name__ == "__main__":
    main()
