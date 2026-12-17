"""Lectura de régimen (desde 2020-01-01) de los lotes 9 y 10, sólo DESC, desde las operaciones que dejaron sus cuadernos de Kaggle.

Criterio de Nico (2026-12-12): «un edge no tiene que haber funcionado siempre». Una regla que pierde en la historia larga pero gana de
forma estable en un régimen reciente se lee como edge de régimen, no se descarta por la historia. La ventana se fija ANTES de mirar
(ATJ-24): 2020-01-01 a 2026-09-30, por el quiebre medido de la fricción relativa (fricción/ATR de NQ 0,045 → 0,006) y el salto de T
desde 2020 (`docs/research/m1_largo_20261117/RESULTADO_T_2020.md`), no por los números de estos lotes.

No vuelve a simular nada: lee `OPS_LOTE10_piezas.csv.gz`, `OPS_LOTE10_v.csv.gz` y `OPS_LOTE9_INTRADIA.csv` (operaciones DESC ya
filtradas en Kaggle) y reusa las medidas del lote 10 (`pruebas_comunes`, `curva`, `bh`). Pre-registro:
`docs/research/mecanismos_trz_20261212/PREREGISTRO_REGIMEN.md`.

Uso: python tools/lote10_regimen.py leer <OPS_piezas> <OPS_v> <OPS_lote9> <salida.json>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

from lote10_mecanismos_desc import _mes, bh, curva, pruebas_comunes, sesiones_desc  # noqa: E402

VERSION = "lote10_regimen_20261212"
PREREGISTRO = "docs/research/mecanismos_trz_20261212/PREREGISTRO_REGIMEN.md"
VENTANA = (20200101, 20260930)
PIEZAS_REG = ("R", "Z", "SOM", "FRANKLIN")              # T ya se mide desde 2021-02-10: su lectura de siempre ES de régimen
PRUEBAS_REG = ("SALIDA", "STOP", "SENAL_DIA", "DIRECCION")   # FILTRO no: sus operaciones excluidas no quedaron en el volcado
LOTE9 = {"R_ES": ("R_ATRPHASE__ES_YM", "ES"), "R_YM": ("R_ATRPHASE__ES_YM", "YM"), "Z_ES": ("Z_BANDA__ES", "ES"),
         "PRE_FOMC_INTRADIA": ("PRE_FOMC_INTRADIA", None)}
REGIMEN = dict(q_bh=0.10, anios_pos_min=5 / 7, dd_meses_max=12.0, puerta_costo=2.0, sin_mejor_mes_min=0.0, n_min=30)
CORTE = dict(futilidad_mu_util="50 % del R/op del régimen", alfa_futilidad=0.10, meses_seguidos_negativos=12,
             herramienta="edgelab.funnel.secuencial.MonitorCandidato")


def en_ventana(ses) -> np.ndarray:
    s = np.asarray(ses, np.int64); return (s >= VENTANA[0]) & (s <= VENTANA[1])


def meses_ventana(desc=None) -> list[int]:
    desc = sesiones_desc() if desc is None else desc
    return sorted({int(f) // 100 for f in desc if VENTANA[0] <= int(f) <= VENTANA[1]})


def sin_mejor_mes(O: pd.DataFrame, meses: list[int]) -> float | None:
    mm = O.groupby(_mes(O.ses)).R.sum().reindex(meses).fillna(0.0).to_numpy(float)
    if len(mm) < 2: return None
    return float(np.delete(mm, mm.argmax()).mean())


def explicacion(O: pd.DataFrame) -> dict:
    """Descriptivo, no es prueba: bruto y costo en R antes y dentro de la ventana (¿cambió la señal o cambió la fricción relativa?)."""
    v = en_ventana(O.ses); f = lambda m: (dict(n=int(m.sum()), bruto=float(O.bruto[m].mean()), costo=float(O.costo[m].mean()))
                                          if m.sum() else dict(n=0))
    return dict(antes=f(~v), regimen=f(v))


def estable_regimen(c: dict, smm: float | None, nominada: bool) -> bool:
    return bool(nominada and c.get("n", 0) >= REGIMEN["n_min"] and c.get("puerta_costo")
                and (c.get("anios_pos") or 0) >= REGIMEN["anios_pos_min"] - 1e-9
                and c.get("dd_meses") is not None and c["dd_meses"] <= REGIMEN["dd_meses_max"]
                and smm is not None and smm > REGIMEN["sin_mejor_mes_min"])


def leer_piezas(P: pd.DataFrame) -> dict:
    out, ps = {}, {}
    for e in PIEZAS_REG:
        X = P[(P.estrategia == e) & en_ventana(P.ses)]
        X = X[np.isfinite(X.FAB.astype(float))]
        if not len(X): out[e] = dict(n=0); continue
        pr = pruebas_comunes(X.astype({k: float for k in ("FAB", "CIERRE", "SINSTOP", "LARGO", "OTRO_DIA")}))
        out[e] = dict(n=int(len(X)), pruebas=pr)
        for k in PRUEBAS_REG:
            if pr[k].get("n", 0) >= REGIMEN["n_min"] and pr[k].get("p") is not None: ps[f"{e}__{k}"] = pr[k]["p"]
    return dict(estrategias=out, p=ps, nominadas=bh(ps, REGIMEN["q_bh"]))


def _curvas(grupos: dict, meses: list[int]) -> dict:
    out = {}
    for k, O in grupos.items():
        W = O[en_ventana(O.ses)]
        c = curva(W, meses) if len(W) else dict(n=0)
        out[k] = dict(curva=c, sin_mejor_mes=sin_mejor_mes(W, meses) if len(W) else None, explicacion=explicacion(O))
    p = {k: v["curva"].get("p") for k, v in out.items() if v["curva"].get("n", 0) >= REGIMEN["n_min"] and v["curva"].get("p") is not None}
    nom = bh(p, REGIMEN["q_bh"])
    for k, v in out.items():
        v["nominada_bh"] = k in nom; v["estable_regimen"] = estable_regimen(v["curva"], v["sin_mejor_mes"], k in nom)
    return dict(por=out, p=p, nominadas=nom, estables=[k for k, v in out.items() if v["estable_regimen"]])


def leer_v(Vo: pd.DataFrame, meses: list[int]) -> dict:
    return _curvas({e[2:]: g for e, g in Vo.groupby("estrategia") if e.startswith("V_")}, meses)


def leer_lote9(L9: pd.DataFrame, meses: list[int]) -> dict:
    g = {}
    for k, (est, inst) in LOTE9.items():
        m = L9.estrategia == est
        if inst: m &= L9.inst == inst
        g[k] = L9[m]
    return _curvas(g, meses)


def leer(ops_piezas, ops_v, ops_l9, salida) -> dict:
    meses = meses_ventana()
    P, Vo, L9 = (pd.read_csv(x) for x in (ops_piezas, ops_v, ops_l9))
    for X in (P, Vo, L9):
        assert en_ventana(X.ses).any(), "sin operaciones en la ventana"
        assert (X.ses <= VENTANA[1]).all(), "operación fuera de DESC 2026-09-30"
    out = dict(version=VERSION, preregistro=PREREGISTRO, ventana=VENTANA, meses=len(meses), criterio=REGIMEN, corte=CORTE,
               piezas=leer_piezas(P), v=leer_v(Vo, meses), lote9=leer_lote9(L9, meses))
    Path(salida).write_text(json.dumps(out, indent=1, default=float, ensure_ascii=False))
    return out


def kernel(commit: str) -> str:
    """Script de Kaggle con los tres cuadernos de origen como entrada (las operaciones no se bajan a la nube de Duet)."""
    import lote10_mecanismos_desc as L
    txt = L.kernel(commit, "x")
    a, b = txt.split("import hashlib, sys, types", 1)
    from kaggle_leer_salida import armar
    from edgelab.research.puerta_kernel import validar_script_kernel
    pre = ("# EdgeLab lectura de régimen desde 2020 de los lotes 9 y 10, sólo DESC (" + PREREGISTRO + ")\n"
           + "import hashlib, sys, types" + b.split("exec(compile(", 1)[0]
           + "exec(compile(" + b.split("exec(compile(", 1)[1].split("\n", 1)[0] + "\n")
    cmd = ("tools/lote10_regimen.py leer {ENTRADA}/OPS_LOTE10_piezas.csv.gz {ENTRADA}/OPS_LOTE10_v.csv.gz "
           "{ENTRADA}/OPS_LOTE9_INTRADIA.csv {SALIDA}/RESULTADO_LOTE10_REGIMEN.json")
    txt = pre + armar(L.EMBEBER + ["tools/lote10_regimen.py"], cmd, ["RESULTADO_LOTE10_REGIMEN.json"], [], commit=commit)
    errs = validar_script_kernel(txt, require_canonical=True)
    if errs: raise SystemExit("puerta_kernel: " + "; ".join(errs))
    return txt


if __name__ == "__main__":
    if len(sys.argv) >= 6 and sys.argv[1] == "leer":
        leer(*sys.argv[2:6])
    elif len(sys.argv) >= 3 and sys.argv[1] == "kernel":
        print(kernel(sys.argv[2]))
    else:
        print(__doc__)
