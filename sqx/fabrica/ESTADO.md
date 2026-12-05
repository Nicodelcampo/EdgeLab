# Estado de la fábrica SQX

Estado: VIGENTE — lo actualiza la sesión local al terminar cada tanda (ver docs/infra/HANDOFF_SESION_LOCAL_20261130.md).

| Familia | Corrida | Estrategias | Placebo | Horas verificadas | Nota |
|---|---|---|---|---|---|
| F01 | F01_piloto | 9 (NQ, ES, YM × k 0/0,5/1) | 3 (NQ, modo barras) | sí (566/566 a las 15:59 y 09:31 ET; 557 señales en común con la reproducción) | — |
| F01 | F01_rty + F01_nulo | 3 (RTY) | 9 (ES, YM, RTY) | sí (100 % 15:59) | plantilla refactorizada: re-corrida de NQ/ES/YM idéntica al piloto |
| F02 | F02 + F02_nulo | 12 | 12 | sí (entrada en la primera vela 18:01–19:59, una por noche) | Dukascopy sin sesión nocturna en 2012 y mediados 2015–2017 |
| G01 | G01 + G01_nulo | 8 | 8 | sí (100 % 15:59) | — |
| F05 | F05 + F05_nulo | 12 | 12 | sí (100 % viernes 15:59; salida 15:59 del día hábil siguiente) | sin stop (el catálogo no lo fija) |
| D08, G02 | — | — | — | — | **pasan a motor EdgeLab**: SQX no expresa fiel el desvío de 60 días de retornos diarios (D08) ni el conteo de días hábiles de diciembre (G02) |

## Tanda 2 (2026-11-30): F02, G01, F05, RTY y placebos
- **RTY**: `USSC2000IDXUSD` (UTC) se clonó a `USSC2000IDXUSD_EST7` (NY + 7 h, `tools/sqx_reloj_est7.py`); la vela más activa del
  día quedó a las 09:30 de NY. Historia desde 2019-03-20. Instrumento de SQX con tick 0,001 para no redondear precios.
- **Placebo** de NQ, ES, YM y RTY: modo `barras`, semilla 1 (`FABRICA_SQX_NULO_<INST>`). Ojo: con k > 0 el placebo opera menos que el
  real porque mezclar bloques de distintos regímenes infla el ATR diario respecto del movimiento intradía; el contraste limpio es k = 0.
- **F02**: la primera versión (entrada fija 18:01) perdía el 40 % de las noches porque Dukascopy reabre a las 18:05–18:07 en 2024–25;
  se descartó y se re-corrió con la ventana 18:01–19:59. Se documenta como corrida descartada.
- **Verificación de horas**: `tools/sqx_verificar_horas.py` para cualquier familia.
- **Corrida en lote** (`tools/sqx_lote.py`): carga todos los `.sqx` de un instrumento y corre el Retester una vez. 11 estrategias de NQ
  en 24 s (2,1 s cada una contra ~21 s de a una) con operaciones idénticas a la corrida de a una. Usar éste para las familias que faltan.
- **Resumen DESC real vs placebo**: `tools/sqx_resumen_familias.py <familias>` (sólo meses DESC; no selecciona).

## Piloto F01 (corrida `F01_piloto`)
- Generada por plantilla XML (`tools/sqx_plantillas.py`) y corrida por MCP (`tools/sqx_correr_familia.py`): 9 estrategias reales
  (NQ, ES, YM × k ∈ {0; 0,5; 1}) y 3 placebo de NQ (`NULO_`, modo barras). RTY no corrió: su símbolo está en UTC (clonar a EST+07).
- Horas verificadas (`tools/sqx_verificar_f01.py`): entrada 15:59 ET y salida 09:31 ET; señales SQX vs reproducción independiente
  557 en común de 566/558; las 10 diferencias son días con minutos faltantes en Dukascopy.
- Dos correcciones de la plantilla durante el piloto: (1) la apertura 09:30 se guarda en una variable a esa hora (contar 389 velas
  hacia atrás fallaba en los días con huecos: 445 de 3.711); (2) el stop como nivel de precio.
- Ingesta hecha (`python tools/fabrica_sqx.py ingerir sqx/fabrica`, COLS con los nombres reales del export de SQX). Selección y REP: la nube.

## Para la nube
- **Placebo**: el modo `semanas` de `tools/sqx_nulo.py` conserva intacta cada semana real (y con ella cada noche y cada sesión): no es nulo
  para familias de noche, sesión o calendario. Para esas usar `barras` (`tools/sqx_placebo_local.py`).
- **Horas en la ingesta**: `ingerir` asigna el bloque A5 con la fecha de salida en la zona del símbolo (EST+07 = NY + 7 h); para salidas
  entre las 17:00 y las 24:00 de NY el día queda corrido. Conviene restar el desfase del símbolo antes de `a5_bloque`.
- **Cuello de botella**: cada estrategia necesita su plantilla (bloques de SQX). F01 sirve de modelo (horas, ATR diario, variables, stop
  por precio, salida por hora). Familias con reglas de calendario (gotobi, EIA, FOMC) pueden necesitar snippets o correr en EdgeLab.
