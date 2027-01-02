"""Datos que no vienen de `senales` (cripto, acciones, diarios) sin perder el comienzo de cada bloque (K88). Los bloques son meses salteados: si se borran los días de
otros bloques antes de calcular un promedio, las primeras sesiones de cada tramo se quedan sin indicador y esas operaciones no se cuentan."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque


def con_pasado(x: pd.DataFrame, bloques: tuple[str, ...] = ("DESC",)) -> tuple[pd.DataFrame, np.ndarray]:
    """(todo lo anterior al sellado, máscara de filas que se pueden operar). El índice es la fecha; los indicadores se calculan sobre la tabla entera y los resultados se miran sólo con la máscara."""
    dias = pd.DatetimeIndex(x.index).normalize(); b = {t: a5_bloque(int(t.strftime("%Y%m%d"))) for t in dias.unique()}; q = np.array([b[t] for t in dias]); vale = q != "TERMINAL"
    return x[vale], np.isin(q[vale], bloques)


def exigir_pasado(indicador: Any, opera: np.ndarray, tope: float = .02) -> None:
    """Corta si al indicador le falta el valor en más de `tope` de las filas que se operan, sin contar el arranque de la historia."""
    ok = np.isfinite(np.asarray(indicador, float)); opera = np.asarray(opera, bool)
    if not (ok & opera).any(): raise ValueError("K88: el indicador no existe en ninguna fila que se opera")
    q = opera & (np.arange(len(ok)) >= ok.argmax()); falta = float((~ok[q]).mean())
    if falta > tope: raise ValueError(f"K88: el indicador falta en {falta:.0%} de las filas que se operan; calcularlo sobre la historia entera (`con_pasado`) y filtrar después")
