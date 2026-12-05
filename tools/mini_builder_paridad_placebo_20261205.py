#!/usr/bin/env python3
"""MINI_BUILDER_BLOQUES_NATIVOS (EF2, sólo DESC): ¿los gatillos diarios nativos del catálogo v2 le ganan a su placebo?

Pre-registro: docs/research/mini_builder_bloques_nativos_20261205/PREREGISTRO.md (3 pruebas: una por gatillo, Fisher entre 5 índices).
- Datos: meses DESC de A5 de ES, NQ, YM, RTY y EMD (M1NT8 a 1 h, `cargar_desde_m1nt8`); REP, HOLDOUT y TERMINAL no se leen.
- Gatillos (parámetros fijados antes de correr): IBS de sesión < 0,20; dos sesiones negativas con z del retorno ≤ −1; fin de mes
  (cierre de la sesión a la que le quedan 3 días hábiles, una vez por mes).
- Ejecución fija para todos: largo a la apertura de la barra siguiente, stop 2 ATR(20, 1 h), salida por tiempo a las 23 barras (una
  sesión), con la lógica del simulador calibrado (`fase2_cpu_numba.resultado_por_entrada`). Las entradas cuya salida cruza un hueco entre
  bloques A5 no cuentan. Fricción canónica de `edgelab/costos.py` (EMD con costo estimado declarado). R = (puntos − fricción) / (2 ATR).
- Placebo: la misma cantidad de entradas en la última barra de sesiones al azar (sin reemplazo, entre las simulables); para fin de mes, una
  sesión al azar de cada mes con disparo. 999 placebos por índice. p = (1 + #placebo ≥ real) / 1.000; Fisher entre índices; BH q 0,10.

Uso: python tools/mini_builder_paridad_placebo_20261205.py correr      (escribe RESULTADO.json)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from tools.kaggle_mini_builder import bloques_gatillo, bloques_salida  # noqa: E402
from tools.kaggle_mini_builder.bloques_base import REGISTRO_GATILLOS  # noqa: E402
from tools.kaggle_mini_builder.fase2_cpu_numba import resultado_por_entrada  # noqa: E402
from tools.kaggle_mini_builder.loader_datos import cargar_desde_m1nt8  # noqa: E402

OUT = ROOT / "docs/research/mini_builder_bloques_nativos_20261205"
PRE = OUT / "PREREGISTRO.md"
SIMBOLOS = ("ES", "NQ", "YM", "RTY", "EMD")
GATILLOS = {
    "GAT_IBS_DIARIO_LONG": {"ibs_max": 0.20},
    "GAT_REV_DIA_DIARIO_LONG": {"dias_neg": 2, "z_ret_min": -1.0},
    "GAT_TOM_DIARIO_LONG": {"dias_antes_cierre_mes": 2},
}
SL_ATR, MAX_BARRAS, N_PLACEBO, SEMILLA = 2.0, 23, 999, 20261205


def r_por_entrada(d, fric: float) -> np.ndarray:
    """R neto de un largo por barra de señal (NaN si no es simulable o cruza un hueco entre bloques A5)."""
    atr = d.atr(20)
    pts, ex = resultado_por_entrada(d.open, d.high, d.low, d.close, atr, 1, SL_ATR, 0.0, MAX_BARRAS, 0.0)
    dif = np.diff(d.timestamps.values)
    hueco = np.r_[0, np.cumsum(dif > np.timedelta64(bloques_salida.HUECO_MIN_NS, "ns"))]
    t = np.arange(d.n)
    ok = ex >= 0
    cruza = np.ones(d.n, dtype=bool)
    cruza[ok] = hueco[ex[ok]] != hueco[np.minimum(t[ok] + 1, d.n - 1)]
    r = (pts - fric) / (SL_ATR * atr)
    r[cruza | ~np.isfinite(r)] = np.nan
    return r


def placebo(R: np.ndarray, ultima: np.ndarray, disparos: np.ndarray, por_mes: bool, meses: np.ndarray, rng) -> np.ndarray:
    """R/op medio de `N_PLACEBO` placebos: misma cantidad de entradas en últimas barras de sesión al azar (o una por mes con disparo)."""
    elegibles = np.flatnonzero(ultima & np.isfinite(R))
    out = np.empty(N_PLACEBO)
    if por_mes:
        grupos = [elegibles[meses[elegibles] == m] for m in np.unique(meses[disparos])]
        grupos = [g for g in grupos if len(g)]
        for k in range(N_PLACEBO):
            out[k] = np.mean(R[[rng.choice(g) for g in grupos]])
    else:
        n = len(disparos)
        for k in range(N_PLACEBO):
            out[k] = np.mean(R[rng.choice(elegibles, n, replace=False)])
    return out


def _fisher(ps: list[float]) -> float:
    x, k = -2 * sum(math.log(p) for p in ps), len(ps)
    return math.exp(-x / 2) * sum((x / 2) ** i / math.factorial(i) for i in range(k))


def _bh(ps: dict[str, float], q: float = 0.10) -> dict[str, bool]:
    orden = sorted(ps, key=ps.get)
    m, corte = len(orden), 0
    for i, k in enumerate(orden, 1):
        if ps[k] <= q * i / m:
            corte = i
    return {k: orden.index(k) < corte for k in ps}


def correr() -> None:
    from registro_global import exigir_contada
    from edgelab import costos
    exigir_contada(PRE)
    rng = np.random.default_rng(SEMILLA)
    res = {"por_indice": {}, "gatillos": {}}
    for sym in SIMBOLOS:
        with costos.estimados_permitidos(str(PRE.relative_to(ROOT))):
            d, fric = cargar_desde_m1nt8(sym, freq="1h", bloque_a5="DESC", entrada=str(ROOT / "data/m1nt8"), cargar_cross=False)
        R = r_por_entrada(d, fric)
        _, ultima, _ = bloques_gatillo._sesiones(d)
        meses = (d.timestamps.year * 12 + d.timestamps.month).to_numpy()
        anios = d.timestamps.year.to_numpy()
        res["por_indice"][sym] = {"friccion_pts": fric, "sesiones": int(ultima.sum()),
                                  "R_op_incondicional_cierre": round(float(np.nanmean(R[ultima])), 4)}
        for gid, p in GATILLOS.items():
            s = REGISTRO_GATILLOS[gid](d, p)
            disp = np.flatnonzero((s == 1) & np.isfinite(R))
            real = float(np.mean(R[disp]))
            pl = placebo(R, ultima, disp, gid == "GAT_TOM_DIARIO_LONG", meses, rng)
            pv = (1 + int(np.sum(pl >= real))) / (1 + N_PLACEBO)
            meses_desc = len(np.unique(meses[ultima]))
            por_anio = pd.Series(R[disp]).groupby(anios[disp]).agg(["sum", "count"]).round(3)
            res["gatillos"].setdefault(gid, {})[sym] = dict(
                n=len(disp), ops_mes=round(len(disp) / meses_desc, 2), R_op=round(real, 4), R_op_placebo=round(float(np.mean(pl)), 4),
                exceso=round(real - float(np.mean(pl)), 4), p=round(pv, 4),
                anios_positivos=f"{int((por_anio['sum'] > 0).sum())}/{len(por_anio)}",
                R_por_anio={int(a): float(v) for a, v in por_anio["sum"].items()})
            print(sym, gid, res["gatillos"][gid][sym]["n"], res["gatillos"][gid][sym]["exceso"], pv, flush=True)
    pf = {g: _fisher([v[s]["p"] for s in SIMBOLOS]) for g, v in res["gatillos"].items()}
    pasa = _bh(pf)
    res["resumen"] = {g: dict(p_fisher=round(pf[g], 5), pasa_BH=pasa[g],
                              exceso_medio=round(float(np.mean([res["gatillos"][g][s]["exceso"] for s in SIMBOLOS])), 4),
                              indices_exceso_positivo=sum(res["gatillos"][g][s]["exceso"] > 0 for s in SIMBOLOS))
                      for g in GATILLOS}
    res["veredicto"] = {g: ("SUPERA_PLACEBO" if r["pasa_BH"] and r["indices_exceso_positivo"] >= 4 else
                            "NO_CONCLUYENTE" if r["exceso_medio"] > 0 else "NO_SUPERA_PLACEBO") for g, r in res["resumen"].items()}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"resumen": res["resumen"], "veredicto": res["veredicto"]}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    correr()
