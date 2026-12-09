# PRIMAS_HOLDOUT_A6: apertura combinada del HOLDOUT A5 de las 5 familias de primas (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO — EF4 (confirmación en datos no usados: HOLDOUT A5, 48 meses 2011–2026-09; TERMINAL sin leer). Familia de lectura
`PRIMAS_HOLDOUT_A6` sobre las familias FAM_CALENDARIO_FLUJOS, FAM_ESTAC_METALES_ENERGIA, FAM_CREDITO_FTQ_ROTACION, FAM_GLOBAL_DUAL_MOM y
FAM_BONOS_METALES_MOM_ACTIVO (ninguna abierta antes: `HOLDOUT_VENTANAS.jsonl`). **Pruebas:** 6 (canasta + 5 familias).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `tools/primas_holdout_a6.py` (`potencia` ya corrida sobre DESC+REP: `POTENCIA.json`; `leer` registra y lee).
Autorización: Nico, 2026-12-09, «Firmo HOLDOUT-A6, dale con la relectura y las primas»; HOLDOUT-A6 §5 (primer uso previsto).
Cambio respecto a falla previa: es la primera lectura de datos no usados de las primas (antes sólo DESC+REP y triaje), con el roll
ajustado (K71) y en canasta combinada; no es una campaña de picos ni un rescate intradía.

## Reglas congeladas
Las 5 reglas con sus parámetros por defecto, tal como las lista `tools/forward_mensual.FABRICA_PRIMAS`, 1x costos, exceso de caja.
- **Corrección de integridad previa (K71):** `fabrica_primas_prop.cargar_cme_d1_limpio` armaba el D1 de CME sin ajustar el roll; ahora
  ajusta por razón. Sensibilidad en DESC+REP (`POTENCIA.json`): canasta 1,136 → 1,123; calendario 1,181 → 1,219; metales y energía
  0,779 → 0,747; el resto no usa CME. Se lee la versión ajustada.
- **Datos:** primas diarias de desarrollo con procedencia (`artifacts/datos/primas_diarias_dev_20261208`, sha256 en `PROCEDENCIA.json`;
  reproduce 28/28 la serie de la fábrica) copiadas a `data/fabrica_primas_prop`; CME D1 del M1 de NT8.

## Qué se lee
Pregunta 1: **primaria**, Sharpe de la canasta de pesos iguales de las 5 familias (retorno mensual neto en exceso de caja) en los 48
meses HOLDOUT A5, contra cero, α 0,05, una cola. Secundarias: cada familia con BH q 0,10 sobre las 5 y Stouffer de sus t. Los meses no se
usaron para elegir (`no_usados_para_elegir=True`).
Pregunta 2: no aplica en esta lectura. Las primas cobran por exposición (LADO/EXPOSICION en el triaje del 8-dic) y, por LECTURA-A1, eso
no las mata: la pregunta 1 decide.

## Potencia (POTENCIA.json, antes de leer)
Potencia previa: canasta DESC+REP Sharpe 1,12 (t 3,85, 141 meses), correlación media entre familias 0,15. Con 48 meses: potencia 0,73
con el efecto completo y 0,30 con la mitad (convención K27 por haber pasado un tamiz). No llega a 0,8 combinada, así que, por HOLDOUT-A6
§5, la apertura es **combinada e informativa (A6-3 + A6-2)**: alimenta la posterior del libro de evidencia y no confirma ni refuta por sí
sola. Se publican el IC 90 % y el MDE.

## Cómo se usa (decidido antes)
- Entra al libro de evidencia como `holdout` (48 meses) de una candidata nueva `PRIMAS_CANASTA` (prior: primas con mecanismo
  conocido, μ0 0,3, τ 0,3), y cada familia como evidencia de su posterior.
- Si la canasta da Sharpe > 0 con IC 90 % que excluye cero: pasa a POSIBLE/PROBABLE según la posterior, a tamaño de la posterior.
- Si da ≤ 0: la posterior baja; con 141 meses de DESC+REP en contra no se descarta sola (informativa), sigue el forward sin tamaño.
- Nunca se elige qué familias operar por su número en el holdout: la canasta es la de las 5.

Antecedentes: «primas / fábrica» — `fabrica_primas_prop_20261206/RESULTADO.md`, `fabrica_primas_prop_v2_20261206`,
`fabrica_frecuente_prop_v4_20261206`, `reencauce_20261208/TRIAJE_DOS_PREGUNTAS.json` (calendario 1,18, IC 0,69–1,65).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §2 (A5), §3 (K66 exceso, K68 roll), §4, §11 (dos preguntas, K70).
Diagnóstico de mecanismo: sin grilla; 5 reglas fijas. Se publican Sharpe y t por familia y la correlación entre familias en el holdout.
Frecuencia: diaria (posiciones casi siempre activas en la canasta); se compara por R/mes y % de meses positivos, sin variante más
frecuente en competencia.

## Justificación económica
Primas de riesgo con mecanismo conocido y documentado: rebalanceo de fin de mes y víspera de feriados (calendario de flujos), estacionalidad
de metales y energía, rotación por calidad del crédito, momentum dual global y momentum de bonos y metales. Cobran por exposición a riesgos
que los participantes pagan por transferir.

## Cómo podría refutarse
Canasta con Sharpe ≤ 0 en los 48 meses HOLDOUT (en exceso de caja) y Stouffer de las familias ≤ 0: las primas medidas en DESC+REP serían
selección del tamiz y la posterior caería debajo de lo operable.
