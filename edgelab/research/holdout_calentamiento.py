"""Meses HOLDOUT de A5 liberados como CALENTAMIENTO (enmienda HOLDOUT-A7, Nico 2026-12-12).

Sólo para calcular filtros de ventana larga (SMA200, momentum de 12 meses, drawdown de 252 sesiones) sobre operaciones DESC: los
precios de estos meses se leen como historia previa, nunca como desenlace de una operación. Quedan GASTADOS como holdout para los
mercados donde se lean (la ventana deja ver su retorno acumulado). Regla fija, elegida sin mirar resultados: todos los meses HOLDOUT
de 2006 a 2015 (30 de 63); 2016-01 .. 2026-09 sigue sellado. Acta: docs/incidents/AMENDMENT_HOLDOUT-A7_2026-12-12.md.
"""
from __future__ import annotations

from edgelab.holdout import a5_bloque

DESDE_ANIO, HASTA_ANIO = 2006, 2015


def es_calentamiento(fecha) -> bool:
    f = int(str(fecha).replace("-", "")[:8])
    return DESDE_ANIO <= f // 10000 <= HASTA_ANIO and a5_bloque(f) == "HOLDOUT"


def legible_como_historia(fecha) -> bool:
    """True si las velas de esa sesión pueden entrar en la ventana de un filtro largo (DESC, REP o CALENTAMIENTO)."""
    return a5_bloque(int(str(fecha).replace("-", "")[:8])) in ("DESC", "REP") or es_calentamiento(fecha)
