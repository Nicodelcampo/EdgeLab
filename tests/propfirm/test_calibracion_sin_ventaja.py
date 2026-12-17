"""Prueba 1 del DR3 (docs/research/frentes_props_20261217/deep_research/DR3_COSTOS_REALES_Y_SIMULACION_PROP.md, sección 4): una serie sin
ventaja bruta que paga costos no puede aprobar más del 25 % de las evaluaciones en una cuenta 50K con drawdown móvil al cierre. Publicado:
Topstep 16,8 %, Tradeify 17,2 % (con operadores que sí tienen ventaja). Medido 2026-12-17: 6,8 % (riesgo $250) y 9,7 % ($500) con $20 por
operación; 24 % y 14 % sin costo. El plan vive acá y no en el catálogo: es de calibración, no una cuenta de Nico."""
import numpy as np

from edgelab.propfirm import cuenta as CU

SALDO = 50000.0
PLAN = dict(objetivos=[0.06], dia=0.02, total=0.04, movil=True, min_dias=2, precio=49, devuelve=False, tope_dia_objetivo=None,
            consistencia=0.5, retiro_min=0.01, retiro_max=None, retiro_cada_dias=5, reparto=0.9, saldo=SALDO)


def _sin_ventaja(riesgo, costo, n=100000, por_dia=3, seed=1):
    r = np.random.default_rng(seed); t = np.where(r.random((n, por_dia)) < 0.5, riesgo, -riesgo) - costo; c = np.cumsum(t, 1)
    return c[:, -1] / SALDO, np.minimum(c.min(1), 0) / SALDO


def _aprobacion(riesgo, costo):
    x = CU.correr(*_sin_ventaja(riesgo, costo), PLAN, caminos=2000, dias=504, bloque=1)
    return x[:, 3].sum() / x[:, 2].sum()


def test_sin_ventaja_con_costos_no_aprueba_de_mas():
    for riesgo in (250, 500):
        assert _aprobacion(riesgo, 20) < 0.17


def test_costos_bajan_la_aprobacion_y_nada_pasa_del_tope():
    a0, a20 = _aprobacion(250, 0), _aprobacion(250, 20)
    assert a20 < a0 < 0.30                                               # sin costo ni ventaja, drawdown móvil: ≈ 24 %
