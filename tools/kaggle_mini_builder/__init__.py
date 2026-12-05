"""Mini-Builder vectorizado para Kaggle (Fase 1 GPU matricial + Fase 2 CPU Numba + bloques modulares)."""
from __future__ import annotations

from .bloques_base import DatosMercado
from .compositor import ejecutar_fase1, listar_bloques_registrados
from .contratos import BloqueSpec, ResultadoMecanismo, cargar_catalogo, firma_mecanismo, validar_catalogo

__all__ = [
    "BloqueSpec",
    "DatosMercado",
    "ResultadoMecanismo",
    "cargar_catalogo",
    "ejecutar_fase1",
    "firma_mecanismo",
    "listar_bloques_registrados",
    "validar_catalogo",
]
