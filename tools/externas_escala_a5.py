#!/usr/bin/env python3
"""EXTERNAS-ESCALA, fase 0 (EF2, sin retornos): fricción en R por variante, con la MISMA regla de EXTERNAS-28 (mediana fricción canónica /
riesgo inicial ≤ 0,08 R y ≥ 30 sesiones en DESC). Pre-registro: docs/research/externas_escala_a5_20261130/PREREGISTRO.md.

Lee el M1 de NT8 con el lector vectorizado de Antigravity (`externas_estructurales_a5.cargar_ctx_m1nt8_rapido`: mismo ctx que
`a5_campana._ctx`, ~400 MB y segundos en vez de agotar la RAM; `verificar` lo compara contra el lector estándar en una ventana corta).

  python tools/externas_escala_a5.py verificar <carpeta M1NT8>      # ctx rápido == ctx estándar (NQ, 1er semestre 2019)
  python tools/externas_escala_a5.py fase0 <INST> <carpeta M1NT8>   # -> FASE0_<INST>.json
  python tools/externas_escala_a5.py juntar                          # -> FASE0.json (pasan / no pasan)
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
DIR = ROOT / "docs/research/externas_escala_a5_20261130"
INST = ("NQ", "ES", "YM", "GC")
UMBRAL, MIN_SES = 0.08, 30
VENTANA = (20060106, 20250731)                     # la de EXTERNAS-28


def _ctx(inst, carpeta, d0=VENTANA[0], d1=VENTANA[1]):
    from externas_estructurales_a5 import cargar_ctx_m1nt8_rapido
    return cargar_ctx_m1nt8_rapido(inst, d0, d1, Path(carpeta))


def verificar(carpeta):
    from a5_campana import _ctx as estandar
    a = estandar("NQ", carpeta, 20190102, 20190630); b = _ctx("NQ", carpeta, 20190102, 20190630)
    for k in ("t", "o", "h", "l", "c", "ses"):
        x, y = np.asarray(a[k]), np.asarray(b[k])
        print(k, "igual" if x.shape == y.shape and np.array_equal(x, y) else f"DISTINTO {x.shape} {y.shape}")


def fase0(inst, carpeta):
    from a5_campana import _fric
    from edgelab.holdout import a5_bloque
    from edgelab.research import externas_escala_a5 as X
    ctx = _ctx(inst, carpeta); f = _fric(inst)
    E = X.eventos(ctx, activas=X.DEFINICIONES)
    ses = np.asarray(ctx["ses"])[E.k.to_numpy()]
    blo = {int(s): a5_bloque(int(s)) for s in np.unique(ses)}
    des = np.array([blo[int(s)] == "DESC" for s in ses], bool)
    fr = f / E.rg.to_numpy(float)
    out = {}
    for d in X.DEFINICIONES:
        m = E[d].to_numpy(bool) & des
        x = fr[m]
        out[d] = dict(n=int(m.sum()), sesiones=int(len(np.unique(ses[m]))), mediana=float(np.median(x)) if len(x) else None,
                      friccion_R=[float(v) for v in x])
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / f"FASE0_{inst}.json").write_text(json.dumps(dict(instrumento=inst, friccion_pts=f, eventos=int(len(E)),
                                                         variantes={d: {k: v for k, v in o.items() if k != "friccion_R"} for d, o in out.items()})))
    np.savez_compressed(ROOT / "data" / f"externas_escala_fr_{inst}.npz", **{d: np.asarray(o["friccion_R"], np.float32) for d, o in out.items()})
    print(inst, len(E), "eventos;", sum(o["mediana"] is not None and o["mediana"] <= UMBRAL for o in out.values()), "variantes ≤ 0,08 R en", inst)


def juntar():
    from edgelab.research import externas_escala_a5 as X
    P = {i: json.loads((DIR / f"FASE0_{i}.json").read_text())["variantes"] for i in INST}
    F = {i: np.load(ROOT / "data" / f"externas_escala_fr_{i}.npz") for i in INST}
    res = {}
    for d, info in zip(X.DEFINICIONES, X.mapa()):
        fr = np.concatenate([F[i][d].astype(float) for i in INST]); ses = sum(P[i][d]["sesiones"] for i in INST)
        med = float(np.median(fr)) if len(fr) else None
        res[d] = dict(**info, n_desc=int(len(fr)), sesiones_desc=int(ses), friccion_R_mediana=med,
                      por_instrumento={i: P[i][d]["mediana"] for i in INST}, pasa=bool(med is not None and med <= UMBRAL and ses >= MIN_SES))
    pasan = [d for d in X.DEFINICIONES if res[d]["pasa"]]
    por_escala = {tf: sum(res[d]["pasa"] for d in X.DEFINICIONES if res[d]["escala_min"] == tf) for tf in X.ESCALAS}
    out = dict(preregistro="docs/research/externas_escala_a5_20261130/PREREGISTRO.md", regla=f"mediana fricción/riesgo ≤ {UMBRAL} R y ≥ {MIN_SES} sesiones DESC",
               pasan=pasan, n_pasan=len(pasan), por_escala=por_escala, variantes=res)
    (DIR / "FASE0.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8"); print(len(pasan), "pasan;", por_escala)


if __name__ == "__main__":
    a = sys.argv[1:]
    {"verificar": lambda: verificar(a[1]), "fase0": lambda: fase0(a[1], a[2]), "juntar": juntar}[a[0]]()
