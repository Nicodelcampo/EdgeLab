# Estado de la fábrica SQX

Estado: VIGENTE — lo actualiza la sesión local al terminar cada tanda (ver docs/infra/HANDOFF_SESION_LOCAL_20261130.md).

| Familia | Corrida | Estrategias | Placebo | Horas verificadas | Nota |
|---|---|---|---|---|---|
| F01 | F01_piloto | 9 (NQ, ES, YM × k 0/0,5/1) | 3 (NQ, modo barras) | sí (566/566 a las 15:59 y 09:31 ET; 557 señales en común con la reproducción) | RTY pendiente (datos en UTC); placebo de ES/YM pendiente |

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
