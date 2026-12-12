# Cartera de ventajas débiles sin confirmación — pre-registro de la ronda 6: regla final del generador por tanda, con prior aprendido y tope de riesgo total (2026-12-12)

Estado: PRE-REGISTRO. 3 pruebas nuevas en la familia `CARTERA_DEBIL` (total de la familia: 18). Etapa EF2. Calibración del proceso de
decisión: no evalúa una estrategia de mercado. No toca REP, HOLDOUT, EMBARGO ni TERMINAL de A5 (tablas de eventos DESC del banco con el
signo de cada fecha sorteado). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/cartera-debil-20261212`. Pedido: Nico, 2026-12-12 — «La mayoría no tendrá potencia y eso lo sabemos.
Se puede ser rentable igual». Esta ronda sale de la nota del coordinador del 2026-12-12 tras la ronda 5: pasar el armado del generador a
la regla por tanda (bayesiana con menos de 40 ideas, confirmar con toda la muestra con 40 o más), usar en la rama bayesiana el prior
aprendido de la tanda y agregar un tope de riesgo total de la cartera calibrado con el escenario de factor común.

## Regla final (`edgelab/generador_prior/cartera_debil.py`)
- `regla_por_tanda(k)`: k < 40 → BAYES con π aprendido de la tanda (`pi_aprendido`); k ≥ 40 → CONFIRMA (`pesos_confirma`: toda la
  muestra, BH q 0,10 sobre la tanda, ≥ 4/5 bloques, ≥ 30 sesiones, Kelly con π = 1). Las dos con el freno por celda de las rondas 2–5.
- `tope_riesgo`: achica toda la cartera en proporción para que la caída prevista con 95 %, k_dd(tanda) × σ diaria de la cartera en la
  muestra (con la correlación entre celdas) × √sesiones del forward, no pase de 8 R (`dd_max_r` de `config/cartera/cartera.json`,
  decisión humana). La caída es lineal en la escala de los pesos (el freno corta por celda, no por peso), así que si k_dd es el
  percentil 95 del cociente caída / (σ · √sesiones), la chance de pasar 8 R queda ≤ 5 %.
- Calibración de k_dd (vista antes de este pre-registro; no se reusa): `tools/cartera_debil_banco.py calibrar --rondas 1000` en el mundo
  FACTOR de la ronda 5, semilla 20261219, regla final sin tope: percentil 95 del cociente por tanda = 1,689 (20 ideas), 1,276 (40),
  1,132 (80), 1,016 (160) → `K_DD_TANDA`, interpolado en log2 de la tanda (`calibracion_r6.json`). Se calibra por tanda porque el cociente
  baja con más ideas; con el máximo único (1,689) el tope sobraría con 160 ideas.

## Qué se mide
Banco, freno, fricción y mundos (CATALOGO y FACTOR, s = 0,25) como en la ronda 5. 1 de cada 40 ideas reales (π = 0,025). Tandas K = 20,
40, 80, 160. Reglas: FINAL (regla por tanda con tope), FINAL_SIN_TOPE, BAYES (prior 0,10, veredicto de la ronda 5 con 20 ideas) y
CONFIRMA. 5.000 rondas por escenario (8 escenarios), semilla 20261220. `tools/cartera_debil_banco.py medir --ronda 6 --procesos 4`.
Corrida de humo vista antes de este pre-registro: 8 rondas con semilla 1 (sólo para verificar el código); la medición no la reusa.

## Justificación económica
En la ronda 5 el factor común subió la caída p95 de 1 a 4 R y con 160 ideas CONFIRMA llegó a 11,2 R, por encima de los 8 R que la
cartera viva admite. Un tope que mira la σ de la cartera en la muestra (que ya trae la correlación del factor) achica sólo las carteras
que se van de riesgo, en vez de achicar todas. El prior aprendido no cambió la media en la ronda 5 y bajó la chance de pérdida.

## Pruebas (familia CARTERA_DEBIL, 3 nuevas) — IC 95 % normal, 5.000 rondas por escenario
- T13: con K = 20 (FACTOR), FINAL_SIN_TOPE − BAYES (pareada) con límite inferior > −0,01 R/mes: el prior aprendido no cuesta más de
  0,01 R/mes contra el veredicto de la ronda 5.
- T14: con K = 160 (FACTOR), P(caída del forward > 8 R) de FINAL con límite superior < 0,075: el tope cumple lo que promete.
- T15: con K = 160 (FACTOR), P(caída > 8 R) de FINAL_SIN_TOPE − de FINAL (pareada por ronda) con límite inferior > 0: el tope baja las
  veces que se pasa el límite.

## Cómo podría refutarse
T13 cae si el π aprendido, que sobrestima la tasa, deja pasar más falsas que el 0,10 con 20 ideas o si opera de menos. T14 cae si el
cociente calibrado con 1.000 rondas no se sostiene con semilla nueva. T15 cae si sin tope la caída ya casi nunca pasa 8 R.

Cambio respecto a falla previa: la memoria activa puede marcar colisión con F-FRENO-DIARIO-NO (freno diario de cartera por P&L, que no
bajó la quema). Esta ronda no mide un freno diario por P&L ni corta operaciones según el resultado del día: el tope fija el tamaño de la
cartera una vez, antes del forward, con la σ de la muestra; el freno por celda es el de las rondas 2–5.

Antecedentes: rondas 1 a 5 (`RESULTADO.md` a `RESULTADO_R5.md`). Reutilizo todo lo de las rondas anteriores.
Potencia previa: con los desvíos de la ronda 5, una diferencia pareada de 0,01 R/mes a K = 20 se ve con potencia ≈ 0,9; T14 y T15 son
proporciones con 5.000 rondas (error ≈ ±0,006 cerca de 0,05).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5, §4, §10, K51; el error de la ronda 1 (cota contra un nulo exacto sin margen).
Diagnóstico de mecanismo: no aplica — sin grilla de parámetros; k_dd calibrado con semilla aparte, 8 R tomado de la configuración.
Frecuencia: no aplica como estrategia — la unidad es R neto por mes DESC del pseudo-forward.
K68: excluye — no lee M1 de NT8; usa las tablas de eventos del banco del PR 210.
Pregunta 1: ¿la regla final cumple? T13–T15, familia BH CARTERA_DEBIL.
Pregunta 2: ¿de dónde? (no mata) costo del tope en R/mes por tanda y mundo, escala media, caída p95, P(caída > 8 R) de cada regla,
R/mes por R de caída p95.
