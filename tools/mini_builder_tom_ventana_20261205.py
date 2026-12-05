#!/usr/bin/env python3
"""MINI_BUILDER_TOM_VENTANA (EF2, sólo DESC): ¿el fin de mes corregido del catálogo v3 le gana a su placebo?

Pre-registro: docs/research/mini_builder_tom_ventana_20261205/PREREGISTRO.md (1 prueba, Fisher entre 5 índices). Igual que
`mini_builder_paridad_placebo_20261205.py` (reutiliza sus funciones), salvo la tenencia: largo desde la apertura de la barra siguiente al
disparo (`GAT_TOM_VENTANA_LONG`, penúltimo día hábil) hasta el cierre de la 4.ª sesión (`SAL_N_SESIONES`), sin stop. Unidad: (puntos −
fricción) / (2 ATR20 de 1 h de la barra de señal), la misma escala que la paridad anterior. Placebo: una sesión al azar de cada mes con
disparo, misma tenencia. Las tenencias que cruzan un hueco entre bloques A5 no cuentan.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import mini_builder_paridad_placebo_20261205 as P  # noqa: E402
from tools.kaggle_mini_builder import bloques_gatillo, bloques_salida  # noqa: E402
from tools.kaggle_mini_builder.bloques_base import REGISTRO_GATILLOS, REGISTRO_SALIDAS  # noqa: E402
from tools.kaggle_mini_builder.loader_datos import cargar_desde_m1nt8  # noqa: E402

OUT = ROOT / "docs/research/mini_builder_tom_ventana_20261205"
PRE = OUT / "PREREGISTRO.md"


def r_tenencia(d, fric: float) -> np.ndarray:
    pts = np.asarray(REGISTRO_SALIDAS["SAL_N_SESIONES"](d, {"sesiones": 4}, fric)["retornos_brutos"], float)
    # índice de salida: se recomputa para saber si cruza un hueco
    ses = pd.factorize((d.timestamps + pd.Timedelta(hours=6)).normalize())[0]
    ultima = np.full(ses.max() + 1, -1, dtype=np.int64); ultima[ses] = np.arange(d.n)
    ent = np.minimum(np.arange(d.n) + 1, d.n - 1)
    ex = np.maximum(ultima[np.minimum(ses[ent] + 3, ses.max())], ent)
    dif = np.diff(d.timestamps.values)
    hueco = np.r_[0, np.cumsum(dif > np.timedelta64(bloques_salida.HUECO_MIN_NS, "ns"))]
    r = (pts - fric) / (P.SL_ATR * d.atr(20))
    r[(hueco[ex] != hueco[ent]) | ~np.isfinite(r)] = np.nan
    return r


def correr() -> None:
    from registro_global import exigir_contada
    from edgelab import costos
    exigir_contada(PRE)
    rng = np.random.default_rng(P.SEMILLA)
    res = {"por_indice": {}}
    ps = []
    for sym in P.SIMBOLOS:
        with costos.estimados_permitidos(str(PRE.relative_to(ROOT))):
            d, fric = cargar_desde_m1nt8(sym, freq="1h", bloque_a5="DESC", entrada=str(ROOT / "data/m1nt8"), cargar_cross=False)
        R = r_tenencia(d, fric)
        _, ultima, _ = bloques_gatillo._sesiones(d)
        meses = (d.timestamps.year * 12 + d.timestamps.month).to_numpy()
        anios = d.timestamps.year.to_numpy()
        s = REGISTRO_GATILLOS["GAT_TOM_VENTANA_LONG"](d, {"dias_restantes": 2})
        disp = np.flatnonzero((s == 1) & np.isfinite(R))
        real = float(np.mean(R[disp]))
        pl = P.placebo(R, ultima, disp, True, meses, rng)
        pv = (1 + int(np.sum(pl >= real))) / (1 + P.N_PLACEBO)
        ps.append(pv)
        por_anio = pd.Series(R[disp]).groupby(anios[disp]).sum()
        res["por_indice"][sym] = dict(n=len(disp), R_op=round(real, 4), R_op_placebo=round(float(np.mean(pl)), 4),
                                      exceso=round(real - float(np.mean(pl)), 4), p=round(pv, 4),
                                      anios_positivos=f"{int((por_anio > 0).sum())}/{len(por_anio)}",
                                      R_por_anio={int(a): round(float(v), 3) for a, v in por_anio.items()})
        print(sym, res["por_indice"][sym]["n"], res["por_indice"][sym]["exceso"], pv, flush=True)
    pf = P._fisher(ps)
    exc = [v["exceso"] for v in res["por_indice"].values()]
    res["resumen"] = dict(p_fisher=round(pf, 5), exceso_medio=round(float(np.mean(exc)), 4), indices_exceso_positivo=sum(x > 0 for x in exc))
    res["veredicto"] = ("SUPERA_PLACEBO" if pf <= 0.10 and res["resumen"]["indices_exceso_positivo"] >= 4 else
                        "NO_CONCLUYENTE" if res["resumen"]["exceso_medio"] > 0 else "NO_SUPERA_PLACEBO")
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"resumen": res["resumen"], "veredicto": res["veredicto"]}, ensure_ascii=False))


if __name__ == "__main__":
    correr()
