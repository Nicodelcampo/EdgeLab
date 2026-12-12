"""Concentración del neto y elección del estadístico de la pregunta 1 (ver EVALUADOR_NULLIUS.md, 2026-12-11).

- `concentracion` se publica en la pregunta 2: qué parte del neto viene del 5 % mejor de las operaciones y de los 5 mejores días.
- `elegir_estadistico` se llama en el pre-registro, con los pagos de DESC, ANTES de abrir la REP: colas o días de noticia → media
  recortada al 5 % contra el placebo recortado igual; si no, la media. Una sola prueba por familia.
"""
from __future__ import annotations

import numpy as np
import pandas as pd   # curtosis corregida sin scipy (no está en el entorno declarado: tests/test_dependencias_lock.py)

Q_RECORTE = 0.05
CURTOSIS_MAX = 3.0


def media_sin_top(y, q: float | None = None) -> float:
    q = Q_RECORTE if q is None else q
    y = np.sort(np.asarray(y, float))
    k = max(1, int(np.ceil(q * len(y))))
    return float(y[:-k].mean()) if len(y) > k else float("nan")


def concentracion(y, dias=None, q: float | None = None, k_dias: int = 5) -> dict:
    q = Q_RECORTE if q is None else q
    y = np.asarray(y, float)
    total = float(y.sum())
    k = max(1, int(np.ceil(q * len(y))))
    top = float(np.sort(y)[-k:].sum())
    out = dict(neto=total, frac_neto_top=(top / total) if total > 0 else None, media_sin_top=media_sin_top(y, q))
    if dias is not None:
        dias = np.asarray(dias)
        u, inv = np.unique(dias, return_inverse=True)
        s = np.bincount(inv, weights=y)
        mejores = np.argsort(s)[-k_dias:]
        out["frac_neto_5_dias"] = float(s[mejores].sum() / total) if total > 0 else None
        out["media_sin_5_dias"] = float(y[~np.isin(inv, mejores)].mean()) if (~np.isin(inv, mejores)).any() else float("nan")
    return out


def elegir_estadistico(pagos_desc, hay_dias_de_noticia: bool = False) -> dict:
    y = np.asarray(pagos_desc, float)
    y = y[np.isfinite(y)]
    curt = float(pd.Series(y, dtype=float).kurt()) if len(y) > 3 else float("nan")
    recortar = hay_dias_de_noticia or (np.isfinite(curt) and curt > CURTOSIS_MAX)
    return dict(estadistico="media_recortada_5" if recortar else "media", curtosis_exceso=curt, dias_de_noticia=hay_dias_de_noticia)


def estadistico(y, nombre: str) -> float:
    return media_sin_top(y) if nombre == "media_recortada_5" else float(np.mean(y))
