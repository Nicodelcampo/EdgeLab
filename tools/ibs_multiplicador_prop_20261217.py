#!/usr/bin/env python3
"""IBS_MULTIPLICADOR_PROP_20261217: ¿las estrategias prop intradía (corridas NT8 de la cartera Lucid) rinden más en la sesión que sigue a
un cierre con IBS < 0,20 de su índice? Dos pruebas: TODAS las operaciones (definición del informe de Gemini sobre DESC) y sólo los LARGOS
(la dirección que da el IBS). Estadístico: R medio en días con IBS bajo menos R medio el resto; p por permutación de la etiqueta entre
sesiones (los días, no las operaciones, son la unidad). Sólo DESC y REP de A5: las filas HOLDOUT se descartan al cargar.

  python tools/ibs_multiplicador_prop_20261217.py

Reglas y decisión: docs/research/ibs_multiplicador_prop_20261217/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path: sys.path.insert(0, str(p))

import cartera_lucid as CL  # noqa: E402
import ibs_dia_siguiente_rth_20261217 as IBS  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import stats as ST  # noqa: E402

DIR = ROOT / "docs/research/ibs_multiplicador_prop_20261217"
UMBRAL, PERMUTACIONES, SEMILLA, Q_BH = 0.20, 4000, 20261217, 0.10
BLOQUES = ("DESC", "REP")


def operaciones() -> pd.DataFrame:
    ibs = {m: IBS.tabla(m).ibs_prev for m in ("NQ", "ES")}; out = []
    for k, o in CL.cargar().items():
        blq = o.ses.map(lambda f: a5_bloque(pd.Timestamp(str(int(f))))); o = o.assign(blq=blq)[blq.isin(BLOQUES)]; inst = CL.ESTR[k][1]
        z = o.R / o.R.std()                                                          # R en desvíos de la propia estrategia
        out.append(pd.DataFrame(dict(estrategia=k, ses=o.ses.astype(int), bloque=o.blq, largo=o.side > 0,
                                     R=z, ibs=ibs[inst].reindex(o.ses.astype(int)).to_numpy(), dia=o.ses.astype(np.int64) * 10 + (inst == "ES"))))
    x = pd.concat(out, ignore_index=True).dropna(subset=["ibs"]); x["bajo"] = x.ibs < UMBRAL; return x


def diferencia(x: pd.DataFrame, rng: np.random.Generator) -> dict:
    # unidad = sesión de cada índice (NQ y ES tienen su propio IBS el mismo día); corregido 2026-12-17 tras la primera corrida (ver LECTURA)
    ses = np.sort(x.dia.unique()); flag = x.groupby("dia").bajo.first().reindex(ses).to_numpy(); pos = np.searchsorted(ses, x.dia.to_numpy()); r = x.R.to_numpy()
    def est(f): b = f[pos]; return r[b].mean() - r[~b].mean() if b.any() and (~b).any() else np.nan
    obs = est(flag); nulos = np.array([est(rng.permutation(flag)) for _ in range(PERMUTACIONES)])
    return dict(ops=int(len(x)), ops_bajo=int(x.bajo.sum()), sesiones=int(len(ses)), R_bajo=round(float(r[x.bajo].mean()), 4), R_resto=round(float(r[~x.bajo].mean()), 4),
                dif=round(float(obs), 4), p=round(float((1 + (nulos >= obs).sum()) / (1 + len(nulos))), 4))


def main():
    x = operaciones(); rng = np.random.default_rng(SEMILLA); res = {}
    for b in BLOQUES:
        y = x[x.bloque == b]; res[b] = {"TODAS": diferencia(y, rng), "LARGOS": diferencia(y[y.largo], rng),
                                        "por_estrategia": {k: diferencia(g, rng) for k, g in y.groupby("estrategia")}}
    ok, q = ST.bh_fdr([res["REP"][k]["p"] for k in ("TODAS", "LARGOS")], Q_BH)
    for k, a, qq in zip(("TODAS", "LARGOS"), ok, q): res["REP"][k].update(q_bh=round(float(qq), 4), confirma=bool(a and res["REP"][k]["dif"] > 0))
    DIR.mkdir(parents=True, exist_ok=True); (DIR / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
