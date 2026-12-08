#!/usr/bin/env python3
"""Auditoría de profundidad del generador de regímenes (G3) y de U1-CRUZADO en R.

Antecedentes: reutiliza `tools/calibrar_generador_a5.py` (walk-forward de G3), `tools/motor_regimen_unificado_a5.py`
(universo de 142 estrategias) y `edgelab.research.motor_regimen_2etapas.seleccionar_etapa1`. Lo nuevo son tres
contrastes que el calibrador no hacía:

1. Nulo de SELECCIÓN dentro del mismo pool (elegir al azar la misma cantidad de estrategias por fold), en lugar del
   volteo de signo, que destruye también la información de la curaduría del pool y por eso no mide al generador.
2. Descomposición del R vivo de G3 por bloque A5 (DESC / REP) y por origen (pool del proyecto / finalistas Tier).
3. Permutación de los meses REP dentro de cada año: ¿los meses REP son anómalamente buenos para el pool curado?

Además mide U1-CRUZADO del holdout terminal en R (no en puntos), por sesión y por tercio de tamaño de stop.
Sólo lee DESC+REP de A5 (el universo ya lo exige) y el resultado YA publicado del holdout terminal de U1; no abre nada.
"""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.research import motor_regimen_2etapas as MR  # noqa: E402
from tools import calibrar_generador_a5 as CG  # noqa: E402
from tools import motor_regimen_unificado_a5 as MRU  # noqa: E402

OUT = ROOT / "docs/research/auditoria_generador_pool_curado_20261208"
U1_JSON = ROOT / "docs/research/areas_expansion_20261022/u1/RESULTADO_APERTURA_U1_CRUZADO_20261207.json"
PASO = 21


def _sh(x: np.ndarray) -> float:
    s = float(np.std(x, ddof=1))
    return float(np.mean(x) / s * np.sqrt(252)) if s > 0 else 0.0


def _elegidas_g3(u: MR.UniversoDiario, stops: list[int]) -> list[list[int]]:
    return [
        list(MR.seleccionar_etapa1(
            u, t - 189, t, k_top=10, min_ops_is=15, min_dias_is=15, max_friccion_rel=0.08,
            min_meseta=0.35, max_por_grupo=2, max_corr_mismo_grupo=0.45,
        )["indices"])
        for t in stops
    ]


def _serie(R: np.ndarray, sel: list, stops: list[int], t0: int) -> np.ndarray:
    d = R.shape[0]
    rr = np.zeros(d - t0)
    for i, t in enumerate(stops):
        t1 = stops[i + 1] if i + 1 < len(stops) else d
        if len(sel[i]):
            rr[t - t0:t1 - t0] = R[t:t1][:, sel[i]].mean(1)
    return rr


def auditar_g3(B: int = 400, seed: int = 5) -> dict:
    u, _, _ = MRU.construir_universo_unificado()
    R = np.nan_to_num(u.R)
    t0, d = CG.T_INICIO, len(u.fechas)
    blo = np.array([holdout.a5_bloque(int(s)) for s in u.fechas])
    bv = blo[t0:]
    stops = list(range(t0, d, PASO))
    els = _elegidas_g3(u, stops)

    def stats(x: np.ndarray) -> dict:
        return dict(sh=_sh(x), sh_DESC=_sh(x[bv == "DESC"]), sh_REP=_sh(x[bv == "REP"]), R=float(x.sum()),
                    R_DESC=float(x[bv == "DESC"].sum()), R_REP=float(x[bv == "REP"].sum()))

    out: dict = {"G3": stats(_serie(R, els, stops, t0)), "dias_DESC": int((bv == "DESC").sum()), "dias_REP": int((bv == "REP").sum())}
    out["todas_activas_IS"] = stats(_serie(R, [np.flatnonzero(u.C[t - 189:t].sum(0) >= 15) for t in stops], stops, t0))
    rng = np.random.default_rng(seed)
    for modo in ("azar_activas_IS", "azar_IS_R_pos"):
        acc = []
        for _ in range(B):
            sel = []
            for i, t in enumerate(stops):
                act = np.flatnonzero(u.C[t - 189:t].sum(0) >= 15)
                if modo == "azar_IS_R_pos":
                    act = act[R[t - 189:t, act].sum(0) > 0]
                n = len(els[i])
                sel.append(rng.choice(act, min(n, len(act)), replace=False) if n and len(act) else [])
            acc.append(stats(_serie(R, sel, stops, t0)))
        out[modo] = {k: dict(mediana=float(np.median([a[k] for a in acc])),
                             p_G3=float(np.mean([a[k] >= out["G3"][k] for a in acc]))) for k in ("sh", "sh_DESC", "sh_REP")}

    # contribución de G3 por origen x bloque
    es_tier = np.array([":" in n for n in u.nombres])
    contrib: dict[str, float] = {}
    for i, t in enumerate(stops):
        t1 = stops[i + 1] if i + 1 < len(stops) else d
        for j in els[i]:
            for b in ("DESC", "REP"):
                k = f"{'tiers' if es_tier[j] else 'pool_proyecto'}_{b}"
                contrib[k] = contrib.get(k, 0.0) + float(R[t:t1][blo[t:t1] == b, j].sum()) / len(els[i])
    out["contribucion_R"] = contrib

    # permutación de meses REP dentro de cada año (R por operación-día activa)
    C = u.C > 0
    ym = u.fechas // 100
    perm: dict = {}
    for nom, msk in (("pool_proyecto", ~es_tier), ("tiers", es_tier)):
        g = pd.DataFrame({"ym": ym, "blo": blo, "r": R[:, msk].sum(1), "c": C[:, msk].sum(1)}).groupby("ym").agg(
            r=("r", "sum"), c=("c", "sum"), blo=("blo", lambda s: s.mode()[0]))
        g = g[g.c > 0]
        y = (g.index // 100).to_numpy()

        def gap(lab: np.ndarray) -> float:
            rep = lab == "REP"
            return float(g.r[rep].sum() / g.c[rep].sum() - g.r[~rep].sum() / g.c[~rep].sum())

        obs = gap(g.blo.to_numpy())
        r2 = np.random.default_rng(11)
        nul = []
        for _ in range(5000):
            lab = g.blo.to_numpy().copy()
            for yy in np.unique(y):
                ix = np.flatnonzero(y == yy)
                nrep = int((lab[ix] == "REP").sum())
                new = np.array(["DESC"] * len(ix), dtype=object)
                new[r2.choice(len(ix), nrep, replace=False)] = "REP"
                lab[ix] = new
            nul.append(gap(lab))
        rep_m = g[g.blo == "REP"]
        perm[nom] = dict(R_op_REP=float(rep_m.r.sum() / rep_m.c.sum()),
                         R_op_DESC=float(g[g.blo != "REP"].r.sum() / g[g.blo != "REP"].c.sum()),
                         brecha=obs, p_perm=float(np.mean(np.array(nul) >= obs)), meses_REP=int(len(rep_m)))
    out["permutacion_meses_REP"] = perm
    return out


def u1_en_r(B: int = 100_000, seed: int = 1) -> dict:
    df = pd.DataFrame(json.loads(U1_JSON.read_text(encoding="utf-8"))["operaciones"])
    df["R"] = df["neto"] / df["riesgo"]
    s = df.groupby("ses")["R"].sum().to_numpy()
    pts = df.groupby("ses")["neto"].sum().to_numpy()
    rng = np.random.default_rng(seed)
    nul = np.array([(s * rng.choice([-1.0, 1.0], len(s))).sum() for _ in range(B)])
    q = pd.qcut(df["riesgo"], 3, labels=["chico", "medio", "grande"])
    return dict(
        n_ops=int(len(df)), sesiones=int(len(s)), R_total=float(df.R.sum()), R_medio=float(df.R.mean()),
        t_ses_R=float(s.mean() / s.std(ddof=1) * np.sqrt(len(s))),
        t_ses_pts=float(pts.mean() / pts.std(ddof=1) * np.sqrt(len(pts))),
        p_signflip_R=float(np.mean(nul >= s.sum())),
        spearman_riesgo_R=float(df[["riesgo", "R"]].corr("spearman").iloc[0, 1]),
        R_medio_por_tercio_stop={str(k): float(v) for k, v in df.groupby(q, observed=True)["R"].mean().items()},
        R_sin_mejor_sesion=float(s.sum() - s.max()),
    )


def main() -> None:
    warnings.filterwarnings("ignore")
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"g3": auditar_g3(), "u1_holdout_terminal_en_R": u1_en_r()}
    (OUT / "RESULTADOS_AUDITORIA.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
