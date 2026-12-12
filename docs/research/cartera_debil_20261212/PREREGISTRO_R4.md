# Cartera de ventajas débiles sin confirmación — pre-registro de la ronda 4: tamaño de la tanda y correlación (2026-12-12)

Estado: PRE-REGISTRO. 3 pruebas nuevas en la familia `CARTERA_DEBIL` (total de la familia: 12). Etapa EF2. Calibración del proceso de
decisión: no evalúa una estrategia de mercado. No toca REP, HOLDOUT, EMBARGO ni TERMINAL de A5 (tablas de eventos DESC del banco con el
signo de cada fecha sorteado). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/cartera-debil-20261212`. Pedido: Nico, 2026-12-12 — «La mayoría no tendrá potencia y eso lo sabemos.
Se puede ser rentable igual». Esta ronda sale de la nota del coordinador del 2026-12-12 tras la ronda 3: si la palanca es cuántas ideas
reales hay por tanda, medir tandas de 40, 80 y 160 ideas con 1 de 40 reales, sumar el efecto de la correlación entre ideas (las del
catálogo de 28 condiciones y las del generador por transferencia comparten mercado y horario) y dejar una cifra objetivo de ideas por tanda.

## Qué se mide
Regla, banco, freno y fricción idénticos a la ronda 3 (prior de la regla 0,10). Cambian el tamaño de la tanda y el ruido:
- Tandas K = 20, 40, 80, 160 ideas (K/4 por familia del banco, celdas plantables sin reposición), 1 de cada 40 reales (π = 0,025).
- Ruido CATALOGO: un signo por fecha para TODAS las ideas de la tanda (como hasta ahora). Las ideas comparten mercado, días y horario:
  la correlación entre sus sumas diarias es la real de las tablas DESC.
- Ruido INDEP: un signo por fecha POR IDEA. Mismo ruido marginal y misma fricción por idea, sin correlación entre ideas: es el techo de
  lo que daría diversificar entre mercados u horarios no relacionados.
- Referencia: 1 de 10 reales (π = 0,10) con 20 ideas, en ambos ruidos, re-medida con esta semilla.
- Reglas: BAYES, AZAR (misma exposición en celdas sorteadas), CONFIRMA (toda la muestra, BH q 0,10 sobre las K) y BAYES_SIN_FRENO.
- Se registra por ronda la correlación media y la |correlación| media entre las sumas diarias de las K ideas (descriptivo).
- 5.000 rondas por escenario (10 escenarios), semilla 20261217. `tools/cartera_debil_banco.py medir --ronda 4 --procesos 4`.

## Justificación económica
La ronda 3 mostró que la ganancia escala con las ideas reales de la tanda (≈ 0,18 R/mes cada una) y que las falsas casi no cuestan.
Con tandas grandes pueden aparecer tres costos que la ronda 3 no veía: más falsas que pasan por azar (multiplicidad dentro de la tanda),
el tope Σ pesos ≤ 1 que reparte el capital entre más celdas, y la correlación entre ideas del mismo mercado, que hace que muchas ideas
valgan como menos ideas independientes y que el filtro |ρ| ≤ 0,5 deje afuera algunas reales.

## Pruebas (familia CARTERA_DEBIL, 3 nuevas) — IC 95 % normal, 5.000 rondas por escenario
- T7: con ruido CATALOGO, BAYES(K = 80) − BAYES(K = 20) con límite inferior > 0 (rondas independientes, no pareadas): agrandar la tanda
  sube la ganancia aun con la correlación real.
- T8: con ruido CATALOGO y K = 160, BAYES − AZAR (pareada por ronda) con límite inferior > 0: elegir sigue sirviendo con 156 falsas.
- T9: con K = 80, BAYES(INDEP) − BAYES(CATALOGO) con límite inferior > 0: la correlación entre ideas del mismo mercado cuesta.
Lectura: T7 + T8 → ESCALA (vale agrandar la tanda); falla T7 → NO_ESCALA. T9 dice si además conviene buscar ideas poco correlacionadas.

## Cifra objetivo (método fijado antes de correr)
Para cada ruido, la cantidad de ideas por tanda con 1 de 40 reales que iguala la media de BAYES con 1 de 10 y 20 ideas (CATALOGO, esta
ronda): interpolación lineal en log2(K) entre los K medidos; si a K = 160 no llega, se informa «más de 160» y cuánto falta. Es una
estimación descriptiva, no una prueba.

## Cómo podría refutarse
T7 cae si el tope Σ ≤ 1, la correlación o las falsas que pasan por azar se comen lo que suman las reales extra. T8 cae si con 156 falsas
la regla elige casi al azar. T9 cae si la correlación del catálogo en el banco es tan baja que da lo mismo (el signo sorteado por fecha
conserva la co-variación dentro del día, no la deriva común).

Antecedentes: rondas 1 a 3 (`RESULTADO.md`, `RESULTADO_R2.md`, `RESULTADO_R3.md`); en la ronda 3, 1 de 40 con 20 ideas dio 0,090 R/mes.
Reutilizo todo lo de las rondas anteriores.
Potencia previa: con los desvíos de la ronda 3 (IC de BAYES en P025 ±0,009), una diferencia de +0,05 R/mes entre K = 80 y K = 20 se ve
con potencia ≈ 1; T9 no tiene antecedente: si la diferencia es menor que ≈ 0,02 R/mes la potencia baja de 0,8.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5, §4, §10, K51; el error de la ronda 1 (cota contra un nulo exacto sin margen).
Diagnóstico de mecanismo: no aplica — sin grilla; los K son los del pedido (40, 80, 160) más el 20 de referencia.
Frecuencia: no aplica como estrategia — la unidad es R neto por mes DESC del pseudo-forward.
K68: excluye — no lee M1 de NT8; usa las tablas de eventos del banco del PR 210.
Pregunta 1: ¿gana más con tandas grandes? T7–T9, familia BH CARTERA_DEBIL.
Pregunta 2: ¿de dónde? (no mata) cuántas reales entran y cuántas falsas (por K), exposición total contra el tope Σ ≤ 1, correlación media
entre ideas por ruido, freno (vs BAYES_SIN_FRENO), confirmación (vs CONFIRMA); exposición equivalente = AZAR.
