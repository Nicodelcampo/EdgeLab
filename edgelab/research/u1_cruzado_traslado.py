"""U1-CRUZADO trasladado (2026-12-08): la regla congelada de U1-CRUZADO con otro sensor CFD y otro futuro (US500 → ES, USA30 → YM).

Pre-registro: docs/research/u1_cruzado_traslado_20261208/PREREGISTRO.md. Decisión: docs/DECISIONES_20261208.md («Decidí todo»).

Lo único que cambia respecto de `u1_cruzado_papel` es la escala de precio: la banda W (40 pts) y la separación G (1 pt) de U1 están en
puntos de USATECH, así que en otro sensor se multiplican por (rango M1 mediano del mes anterior del sensor) / R_USATECH, causal, con
`u1_oro.escala_por_mes` (escala 1). N, x, A/H, ejecución E1A/T3/S3 y tope 3× son los de U1-CRUZADO, que se importan, no se copian.

Ajuste del primer mes: la primera sesión del sellado abre el 30-sep a las 22:00 UTC, así que el mes UTC 202609 tiene sólo 2 horas.
Esas velas se unen a 202610 y 202610 se escala con el rango de septiembre medido en desarrollo (`u1_oro.RANGO_M1_202609`). Un primer mes
parcial que no sea 202610 no dispara (no hay escala causal). Las zonas se arman por mes (costo conocido de U1-ORO: un área no cruza el
borde de un mes).
"""
from __future__ import annotations

import os

import numpy as np

from edgelab.research import u1_cruzado as U1C
from edgelab.research import u1_cruzado_papel as P
from edgelab.research import u1_indaga as U
from edgelab.research import u1_oro as UO

NOMBRE = "U1-CRUZADO-TRASLADO"
INDICADORES = ["LUX-IMB"]
PARCIAL_MAX = 1000                     # velas M1: un primer mes con menos que esto es el resto de la sesión anterior


def escala(ctx: dict) -> tuple:
    """(segmento por vela, {segmento: factor}) con el primer mes parcial unido al siguiente (ver docstring del módulo)."""
    mes, f = UO.escala_por_mes(ctx, UO.R_USATECH)
    mes = np.asarray(mes).copy(); u, n = np.unique(mes, return_counts=True)
    if len(u) >= 2 and n[0] < PARCIAL_MAX:
        mes[mes == u[0]] = u[1]; f.pop(int(u[0]), None)
        sensor = ctx.get("sensor") or os.environ.get("SENSOR", "")
        r0 = UO.RANGO_M1_202609.get(sensor) if int(u[1]) == 202610 else None
        f[int(u[1])] = float(r0) / UO.R_USATECH if r0 else float("nan")
    return mes, f


def senales(ctx_us: dict):
    mes, f = escala(ctx_us)
    D = U.disparos(dict(ctx_us, seg=mes, escala_seg=f))
    if not len(D): return D
    c = U1C.CELDA_U1
    return D[(D.ni == c["ni"]) & (D.xi == c["xi"]) & (D.A_H >= c["ah_min"])].reset_index(drop=True)


def operar_papel(ctx_us: dict, ctx_ej: dict, friccion: float, desde: int | None = None) -> dict:
    """Mismas operaciones y formato que `u1_cruzado_papel.operar_papel`, con las señales escaladas."""
    S = senales(ctx_us)
    return P.operar_papel(ctx_us, ctx_ej, friccion, desde=desde, S=S) if len(S) else dict(operaciones={})


def disparos(ctx: dict):
    return senales(ctx)
