# MINI_BUILDER_V2_CONGELADO: lectura informativa del HOLDOUT A5 del conjunto v2 del Mini-Builder (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO — EF4 (datos no usados: HOLDOUT A5 de ES, NQ y YM en velas de 1 h, 57 meses 2008–2026-09; TERMINAL sin leer).
Familia `MINI_BUILDER_V2_CONGELADO` (padres `MOTOR_MINI_BUILDER`, `MOTOR_MINI_BUILDER_K68`; ninguna abrió su HOLDOUT). **Pruebas: 1.**
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `tools/mini_builder_v2_holdout.py` (`potencia` corrida sólo sobre REP: `POTENCIA.json`; `leer` registra la lectura y recién
después carga el HOLDOUT; el cargador sólo deja leer HOLDOUT con la apertura registrada).
Autorización: HOLDOUT-A6 §A6-2 (lectura informativa sin potencia, firmada por Nico el 2026-12-09) y pedido de Nico del 2026-12-09
(«decime cuántas operaciones al mes esperás del holdout y luego abrilo»). El plan formal A5 no pasa K27 (potencia 0,12), por eso es A6-2.
Cambio respecto a falla previa: la auditoría del descarte (`motor_mini_builder_k68_20261209/AUDITORIA_DESCARTE.md`) mostró que el roll en
las operaciones no explicaba la caída. Se lee el conjunto v2 congelado, no el motor re-corrido, con el lector ajustado por suma (K68).

## Regla congelada
- Las 90 firmas de `motor_mini_builder_20261204/v2/MOTOR_MINI_BUILDER_{ES,NQ,YM}.json` (`real.firmas`, 30 por índice), sin cambios.
- Ejecución de la evaluación REP del motor: Fase 2 (`simular_estado_cpu`, calibrado K28), stop 2 ATR, trailing 2 ATR, máximo 48 barras,
  fricción canónica, máscara de huecos de bloque.
- Serie: canasta de igual riesgo; R del mes = suma del R neto de las operaciones que entran ese mes / 90.

## Qué se lee
Pregunta 1: media mensual de la canasta en los 57 meses HOLDOUT (no usados para elegir), t unilateral contra 0, α 0,05, prueba única.
Se publican además el Sharpe anual, los meses positivos, el R por operación por índice y la media sin los 3 mejores meses.
Pregunta 2: las mismas firmas con el lado invertido (placebo de dirección, mismo momento; diferencia con t) y 20 corridas con las señales
del mes desplazadas a una sesión al azar del mismo mes (placebo de momento; percentil del real).

## Potencia (POTENCIA.json, antes de leer)
Potencia previa: REP ajustado, canasta mensual 0,132 R (t 0,77, 36 meses, sd 1,04). Con la mitad del efecto y 57 meses la potencia es 0,12
(harían falta 1.521 meses). Es una lectura **informativa (A6-2)**: no confirma por sí sola. Frecuencia esperada ≈ 370 operaciones por mes
(ES 66, NQ 217, YM 87), ≈ 21.000 en los 57 meses.

## Cómo se usa (decidido antes)
- p < 0,05 con los dos placebos por debajo: pista con ventaja fuera de muestra; se lleva al forward a medio tamaño.
- Si no: el conjunto v2 queda NO_CONFIRMA y el factor F-MINI-BUILDER-V2-CONGELADO-PISTA pasa a NO_REPETIR. La apertura se gasta.

Antecedentes: «Mini-Builder / motor» — `motor_mini_builder_20261204/RESULTADO.md` (v2, Fisher 0,029), `motor_mini_builder_k68_20261209`
(re-corrido: Fisher 0,25; auditoría del descarte).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §2 (A5), §3 (K68/K72 roll NT8: lector ajustado; costos canónicos), §4, §10, §11.
Diagnóstico de mecanismo: no aplica — sin grilla; conjunto congelado. Número efectivo de variantes: el de la selección v2 (Top-30 de 6.930).
Frecuencia: ≈ 370 por mes en la canasta; es la variante de mayor frecuencia del repo y se compara por R neto por mes y meses positivos.

## Justificación económica
Las firmas combinan contexto de flujo (eficiencia, volatilidad), gatillos de calendario (fin de mes, apertura) y salidas de sesión: capturan
primas intradía y de calendario de los índices. No hay un mecanismo único declarado; por eso pesa la réplica fuera de muestra.

## Cómo podría refutarse
Media mensual ≤ 0 o no distinguible de los placebos en el HOLDOUT. En REP la canasta ya era débil (t 0,77).
