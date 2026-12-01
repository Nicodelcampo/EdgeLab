#!/usr/bin/env python3
"""ORO-A5, fase 0 (EF2, sin retornos con signo): por regla, mediana de fricción / riesgo (≤ 0,08 R, regla de EXTERNAS-28) y mediana del
movimiento SIN SIGNO entre la entrada y la salida por hora contra la fricción (≥ 3, V2 de la ADENDA_V3), y conteo en DESC.
Pre-registro: docs/research/oro_a5_20261201/PREREGISTRO.md.   python tools/oro_a5.py fase0 [carpeta M1NT8]"""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
DIR = ROOT / "docs/research/oro_a5_20261201"


def fase0(carpeta="E:/EdgeLab-fundedsync/data/m1nt8"):
    from externas_estructurales_a5 import cargar_ctx_m1nt8_rapido
    from edgelab.research import oro_a5 as M
    from edgelab.research.embudo_runners import friccion
    from edgelab.holdout import a5_bloque
    f = float(friccion("GC")[0])
    ctx = cargar_ctx_m1nt8_rapido("GC", 20080102, 20250731, Path(carpeta)); c = np.asarray(ctx["c"], float); ses = np.asarray(ctx["ses"])
    E = M.eventos(ctx)
    fin = np.clip(np.searchsorted(np.asarray(ctx["t"], float), E.fin_t.to_numpy(), side="right") - 1, 0, len(c) - 1)
    mov = np.abs(c[fin] - c[E.k.to_numpy()])                   # sin signo: cuánto se mueve el precio en la tenencia (no el resultado)
    desc = np.array([a5_bloque(int(s)) == "DESC" for s in ses[E.k.to_numpy()]])
    anios = (20250731 - 20080102) / 10000 * 0.75 * (7 / 9)       # años equivalentes de DESC (7 de 12 meses)
    out = {}
    for d in M.DEFINICIONES + list(M.CONTROL.values()):
        m = E[d].to_numpy(bool) & desc
        fr = f / E.rg.to_numpy()[m]; mv = mov[m]
        out[d] = dict(n_desc=int(m.sum()), por_anio_desc=round(m.sum() / max(anios, 1e-9), 1),
                      friccion_R=round(float(np.median(fr)), 4) if m.any() else None,
                      mov_sobre_friccion=round(float(np.median(mv) / f), 2) if m.any() else None)
        out[d]["pasa"] = bool(m.sum() >= 30 and out[d]["friccion_R"] is not None and out[d]["friccion_R"] <= 0.08 and out[d]["mov_sobre_friccion"] >= 3)
    pasan = [d for d in M.DEFINICIONES if out[d]["pasa"]]
    (DIR / "FASE0.json").write_text(json.dumps(dict(friccion_pts=f, regla="mediana fricción/riesgo ≤ 0,08 R, mediana |mov| ≥ 3 × fricción, n DESC ≥ 30",
                                                     pasan=pasan, n_pasan=len(pasan), definiciones=out), indent=1, ensure_ascii=False), encoding="utf-8")
    for d, o in out.items(): print(f"{d:16s} {o}")
    print(len(pasan), "de", len(M.DEFINICIONES), "pasan")


if __name__ == "__main__":
    a = sys.argv[1:]; {"fase0": lambda: fase0(*a[1:])}[a[0]]()
