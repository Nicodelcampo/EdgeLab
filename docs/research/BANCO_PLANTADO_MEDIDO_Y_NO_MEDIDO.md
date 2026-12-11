# Banco de señales plantadas — registro MEDIDO / NO MEDIDO

Estado: VIGENTE — registro vivo (sólo se agrega). Fecha: 2026-12-11. Familia / módulo: discovery (calibración de generadores).

## 2026-12-11 — `BANCO_PLANTADO_RESULTADOS_20261211.md`
MEDIDO
- Potencia y falsos por familia de 5 protocolos (cadena de tablas, nulo_busqueda p95, discovery max, discovery réplica, MetaSimu V3)
  sobre 4 tablas de eventos reales usadas como ruido (sólo DESC A5), efectos 0,03–0,25 R neto/op.
- Qué puerta frena la confirmación de la cadena estándar (MDE80 ≤ 0,1 R) y la cadena sin esa puerta.
- Primas mensuales plantadas (Sharpe 0,3/0,5/0,8) en 8 ETF, meses DESC.
- Metamodelo de replicabilidad entrenado en el banco, validado dejando afuera una familia.
- FDR de lo confirmado según la tasa base π.
NO MEDIDO
- Mini-Builder y SQX tal cual; `externas_escala_a5` (74 sesiones DESC); cripto; señales con forma (decaimiento, régimen); REP real
  (se usó pseudo-REP 2/9); π a partir del catálogo v5 o FACTORES; pares del embudo (réplica con meses HOLDOUT A5: excluidos).
