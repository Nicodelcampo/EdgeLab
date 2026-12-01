"""Generado por tools/generador_viable.py (INDICES1, RTY). No editar: regenerar. Reglas elegidas y compuertas en
docs/research/gen_INDICES1/VIABILIDAD.md."""
from edgelab.research.generador_viable import eventos_de, EJECUCIONES  # noqa: F401

NOMBRE = "GEN-INDICES1-RTY"
REGLAS = [{'id': 'MIT_RTY_u0p2',
  'mecanismo': 'momentum_intradia_tarde',
  'reloj': 'NY',
  'cond': {'tipo': 'mov', 't0': '09:30', 't1': '10:30', 'u': 0.2},
  'lado': 'cont',
  'entrada': '13:30',
  'salida': '15:55',
  'stop_atr': 0.75,
  'justificacion': 'Momentum intradía (Gao, Han, Li y Zhou): la primera hora anticipa la tarde (rebalanceo tardío y cobertura de gamma)',
  'refutacion': 'Neto ≤ 0',
  'fuente': 'Gao et al. 2018',
  'inst': 'RTY'},
 {'id': 'AFQ_RTY',
  'mecanismo': 'almuerzo_falso_quiebre',
  'reloj': 'NY',
  'cond': {'tipo': 'falso_quiebre', 't0': '09:30', 't1': '11:30', 't2': '13:30'},
  'lado': 'rev',
  'entrada': 'cond',
  'salida': '15:55',
  'stop_atr': 0.75,
  'justificacion': 'Con poca liquidez al mediodía, la ruptura del rango de la mañana que vuelve adentro es un falso quiebre (pista «oro al '
                   'almuerzo» llevada a índices)',
  'refutacion': 'Neto ≤ 0',
  'fuente': 'COSECHA_POZO v4 / catálogo G04',
  'inst': 'RTY'},
 {'id': 'QTA_RTY',
  'mecanismo': 'quiebre_tarde',
  'reloj': 'NY',
  'cond': {'tipo': 'quiebre', 't0': '09:30', 't1': '13:00', 't2': '15:00'},
  'lado': 'cont',
  'entrada': 'cond',
  'salida': '15:55',
  'stop_atr': 0.75,
  'justificacion': 'Quiebre del rango del día después del almuerzo: información que entra tarde (flujo institucional del cierre)',
  'refutacion': 'Neto ≤ 0',
  'fuente': 'catálogo D04 llevado a índices',
  'inst': 'RTY'},
 {'id': 'CRR_RTY',
  'mecanismo': 'cierre_regular_reversion',
  'reloj': 'NY',
  'cond': {'tipo': 'mov', 't0': '09:30', 't1': '15:30', 'u': 0.8},
  'lado': 'rev',
  'entrada': '15:31',
  'salida': '16:40',
  'stop_atr': 0.75,
  'justificacion': 'Tras un día extendido, el cierre de posiciones de la última hora corrige parte del movimiento',
  'refutacion': 'Neto ≤ 0',
  'fuente': 'reversión post-cierre',
  'inst': 'RTY'}]
DEFINICIONES = [r["id"] for r in REGLAS if not r.get("control")]
CONTROL = {}


def eventos(ctx):
    return eventos_de(REGLAS, ctx)
