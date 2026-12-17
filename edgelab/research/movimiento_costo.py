"""Puerta barata antes de gastar pruebas: cuánto se mueve un mercado (o la diferencia entre dos) en una ventana contra cuánto cuesta.

No mira ganancias ni dirección: sólo el desvío del movimiento y la fricción canónica (dos patas si es un par). Sólo DESC."""
# K68: excluye — la sesión con empalme en cualquiera de las dos patas queda afuera.
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.sdk.datos import sesiones_y_velas_nt8

VENTANA_BETA = 120


def minuto(hhmm: str) -> int: return int(hhmm[:2]) * 60 + int(hhmm[3:])


def aperturas(sym: str, minutos: list[int], bloques: tuple[str, ...] = ("DESC",), tolerancia: int = 5) -> pd.DataFrame:
    """Por sesión: apertura de la primera vela en [m, m + tolerancia] de cada minuto NY, `empalme` y bloque."""
    S, D = sesiones_y_velas_nt8(sym, bloques)
    q = pd.DataFrame({m: D[(D.m >= m) & (D.m <= m + tolerancia)].groupby("f").o.first().reindex(S.index) for m in minutos}); q["empalme"], q["blq"] = S.empalme, S.blq
    return q


def residuo(A: pd.DataFrame, B: pd.DataFrame, i: int, j: int) -> pd.DataFrame:
    """Retorno de A menos beta·B entre los minutos i y j, en pb; beta de las 120 sesiones previas en la misma ventana (causal)."""
    ix = A.index.intersection(B.index); A, B = A.loc[ix], B.loc[ix]; ok = ~(A.empalme.astype(bool) | B.empalme.astype(bool))
    x = pd.DataFrame(dict(ra=np.log(A[j] / A[i]) * 1e4, rb=np.log(B[j] / B[i]) * 1e4, pa=A[i], pb=B[i], blq=A.blq))[ok].dropna()
    x["beta"] = (x.ra.rolling(VENTANA_BETA).cov(x.rb) / x.rb.rolling(VENTANA_BETA).var()).shift(1); x["e"] = x.ra - x.beta * x.rb; return x.dropna()


def costo_pb(a: str, pa, b: str | None = None, pb=None, beta=1.0, escenario: str = "base"):
    """Ida y vuelta en pb del precio; en un par, la de A más |beta| por la de B."""
    c = costos.friccion_rt_puntos(a, escenario) / pa * 1e4
    return c if b is None else c + np.abs(beta) * costos.friccion_rt_puntos(b, escenario) / pb * 1e4


def medir(mercado: str, ventana: str, desde: int = 20150101) -> dict[str, Any]:
    """`mercado` = `GC` o `SI:GC`; `ventana` = `10:00-15:55` (NY)."""
    i, j = (minuto(x) for x in ventana.split("-")); a, _, b = mercado.partition(":"); A = aperturas(a, [i, j])
    if b: x = residuo(A, aperturas(b, [i, j]), i, j); c = costo_pb(a, x.pa, b, x.pb, x.beta)
    else: x = A[~A.empalme.astype(bool)].dropna(subset=[i, j]).assign(e=lambda z: np.log(z[j] / z[i]) * 1e4); c = costo_pb(a, x[i])
    k = x.index >= desde; sd, cm = float(x.e[k].std()), float(c[k].median()); n = 2 * cm / sd
    return dict(mercado=mercado, ventana=ventana, sesiones=int(k.sum()), desvio_pb=round(sd, 1), costo_pb=round(cm, 1), bruto_necesario_sd=round(n, 2),
                lectura="NO_ALCANZA" if n > 0.6 else "JUSTO" if n > 0.3 else "HAY_LUGAR")
