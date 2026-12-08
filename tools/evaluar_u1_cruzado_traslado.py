#!/usr/bin/env python3
"""Evaluación de U1-CRUZADO trasladado (US500 → ES, USA30 → YM) sobre el TERMINAL sellado, según su pre-registro.

Pre-registro: docs/research/u1_cruzado_traslado_20261208/PREREGISTRO.md (registro global U1-CRUZADO-TRASLADO-20261208, k = 2).
Lee los RESULTADO.json de los kernels OPERAR (`u1_cruzado_traslado.operar_papel`) y calcula por par: R por operación (neto / riesgo
inicial), bootstrap por sesión (`escalera.resumen_sesiones`), volteo de signo por sesión (`rescate_tier1a_a5._sign_flip_rep`),
e-proceso `MonitorCandidato` con cotas en R [−1,2; +3,2] y confirmación a e ≥ 20, BH q 0,10 sobre los 2 pares y desglose por mes.
El diagnóstico USATECH → NQ escalado se reporta aparte y no entra a BH.

  python tools/evaluar_u1_cruzado_traslado.py ES=<json> YM=<json> [DIAG_NQ=<json>]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.funnel.escalera import resumen_sesiones  # noqa: E402
from edgelab.funnel.secuencial import MonitorCandidato  # noqa: E402
from tools.rescate_tier1a_a5 import _sign_flip_rep  # noqa: E402

OUT = ROOT / "docs/research/u1_cruzado_traslado_20261208"
COTAS, E_CONFIRMA, MU_UTIL, N_FUTILIDAD = (-1.2, 3.2), 20.0, 0.0445, 198


def evaluar(o: dict) -> dict:
    ses = np.asarray(o.get("ses", []), np.int64); neto = np.asarray(o.get("neto", []), float)
    rg = np.asarray([np.nan if x is None else x for x in o.get("riesgo", [np.nan] * len(neto))], float)
    ok = np.isfinite(rg) & (rg > 0)
    ses, R = ses[ok], neto[ok] / rg[ok]
    if len(R) < 5: return dict(n=int(len(R)))
    rs = resumen_sesiones(R, ses)
    m = MonitorCandidato(piso=COTAS[0], techo=COTAS[1], mu_util=MU_UTIL, alfa=1 / E_CONFIRMA)
    fuera = int(((R < COTAS[0]) | (R > COTAS[1])).sum())
    est = m.agregar(np.clip(R, *COTAS).tolist())
    mes = ses // 100
    por_mes = {int(k): dict(n=int((mes == k).sum()), R=float(R[mes == k].sum()), R_op=float(R[mes == k].mean())) for k in np.unique(mes)}
    return dict(n=int(len(R)), sesiones=rs["n_sesiones"], R_total=float(R.sum()), R_op=float(R.mean()), ic90=rs["ic"],
                p_boot=rs["p_unilateral"], p_signflip=float(_sign_flip_rep(ses, R, B=4000, seed=20261208)),
                acierto=float((R > 0).mean()), peor_R=float(R.min()), mejor_R=float(R.max()), fuera_de_cotas=fuera,
                e_proceso=est, futilidad_198=(len(R) >= N_FUTILIDAD and R.sum() <= 0), por_mes=por_mes)


def main(a: list[str]) -> None:
    fs = dict(x.split("=", 1) for x in a)
    res = {k: evaluar(json.loads(Path(v).read_text(encoding="utf-8")).get("operaciones") or {}) for k, v in fs.items()}
    pr = sorted([(res[k].get("p_boot", 1.0), k) for k in ("ES", "YM") if k in res])
    q, prev = {}, 1.0
    for i in range(len(pr) - 1, -1, -1):
        prev = min(prev, pr[i][0] * len(pr) / (i + 1)); q[pr[i][1]] = prev
    for k, v in q.items(): res[k]["q_bh"] = v
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADOS.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main(sys.argv[1:])
