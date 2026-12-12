# Cartera de ventajas débiles sin confirmación — pre-registro de la ronda 5: qué regla usa el generador según el tamaño de la tanda (2026-12-12)

Estado: PRE-REGISTRO. 3 pruebas nuevas en la familia `CARTERA_DEBIL` (total de la familia: 15). Etapa EF2. Calibración del proceso de
decisión: no evalúa una estrategia de mercado. No toca REP, HOLDOUT, EMBARGO ni TERMINAL de A5 (tablas de eventos DESC del banco con el
signo de cada fecha sorteado). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/cartera-debil-20261212`. Pedido: Nico, 2026-12-12 — «La mayoría no tendrá potencia y eso lo sabemos.
Se puede ser rentable igual». Esta ronda sale de la nota del coordinador del 2026-12-12 tras la ronda 4: medir la regla combinada (operar
lo que BAYES elige y además confirma) contra cada una por separado, una variante con prior aprendido de la tasa observada en vez del 0,10
fijo y un factor de mercado común en el banco, y dejar el veredicto de qué regla usa el generador según el tamaño de la tanda.

## Qué se mide
Banco, freno y fricción como en la ronda 4. 1 de cada 40 ideas reales (π = 0,025). Tandas K = 20, 40, 80, 160 (K/4 por familia).
Mundos:
- CATALOGO: el de la ronda 4 (un signo por fecha para todas las ideas).
- FACTOR: CATALOGO más un factor diario común f_d ~ N(0, 1) sumado a cada operación de cada idea con escala √(s/(1−s)) × el desvío de la
  idea en muestra, s = 0,25 (el factor explica un cuarto de la varianza de cada operación). Media cero: no crea ventaja; agrega la
  deriva común del mercado que el signo sorteado borraba (en NQ las ideas del catálogo suelen tener el mismo sesgo).
Reglas (todas con el freno):
- BAYES: la de las rondas 2–4 (prior 0,10).
- CONFIRMA: toda la muestra, BH q 0,10 sobre las K, ≥ 4/5 bloques, ≥ 30 sesiones; tamaño Kelly con π = 1.
- BAYES_Y_CONFIRMA: las celdas con peso de BAYES > 0 que además confirman; tamaño de CONFIRMA.
- BAYES_APRENDIDO: BAYES con π aprendido de la tanda (`cartera_debil.pi_aprendido`: máxima verosimilitud marginal de la misma mezcla
  sobre las ideas con ≥ 30 operaciones, grilla log de 60 puntos entre 0,002 y 0,5; sin ideas con dato, 0,10).
- APRENDIDO_Y_CONFIRMA: las de BAYES_APRENDIDO que además confirman; tamaño de CONFIRMA.
- AZAR: referencia (misma exposición que BAYES en celdas sorteadas).
5.000 rondas por escenario (8 escenarios), semilla 20261218. `tools/cartera_debil_banco.py medir --ronda 5 --procesos 4`.
Corrida de humo vista antes de este pre-registro: 8 rondas con semilla 1 (sólo para verificar el código); la medición no la reusa.

## Justificación económica
La ronda 4 mostró que con 80 o más ideas confirmar con toda la muestra rinde igual o más que BAYES con prior 0,10, que es 4 veces la tasa
real: con muchas ideas, ese prior deja pasar falsas. Dos arreglos posibles: exigir además la confirmación, o aprender π de la propia
tanda (con 80–160 ideas hay dato para estimarlo). Y la correlación del catálogo en el banco era baja porque el signo sorteado borra la
deriva común; el factor la devuelve.

## Pruebas (familia CARTERA_DEBIL, 3 nuevas) — IC 95 % normal, 5.000 rondas por escenario
- T10: con K = 160 (CATALOGO), BAYES_Y_CONFIRMA − CONFIRMA (pareada por ronda) con límite inferior > 0: la combinación mejora a la
  confirmación sola donde la confirmación era la mejor.
- T11: con K = 160 (CATALOGO), BAYES_APRENDIDO − BAYES (pareada) con límite inferior > 0: aprender π arregla el problema de las tandas
  grandes.
- T12: con K = 80, BAYES en CATALOGO − BAYES en FACTOR (no pareada) con límite inferior > 0: la deriva común cuesta.

## Veredicto por tamaño de tanda (regla fijada antes de correr)
Para cada K y cada mundo, entre BAYES, CONFIRMA, BAYES_Y_CONFIRMA, BAYES_APRENDIDO y APRENDIDO_Y_CONFIRMA: la de mayor media de R neto por
mes; empatan con ella las que tienen IC pareado (líder − candidata) que toca 0; entre las empatadas gana la de menor exposición media
(mismo rendimiento con menos capital). El veredicto para el generador es el del mundo FACTOR (el más parecido al catálogo real); si
difiere del de CATALOGO se informa.

## Cómo podría refutarse
T10 cae si las celdas que BAYES deja afuera y CONFIRMA opera son justo las reales que más rinden. T11 cae si π aprendido de 160 ideas es
demasiado ruidoso o sesgado. T12 cae si el factor, con media cero y escala 0,25, apenas cambia la correlación de las sumas diarias (las
ideas operan días distintos).

Cambio respecto a falla previa: la memoria activa marca colisión con F-FRENO-DIARIO-NO (freno diario de cartera por P&L, que no bajó la
quema). Esta ronda no propone ni mide un freno diario por P&L: el freno es el de las rondas 2–4 (por celda: futilidad del e-proceso,
drawdown de la celda y cota de lo visto en muestra), y «diario» acá es el factor común de mercado del banco, no un corte de operación.
Lo que cambia estructuralmente respecto a la ronda 4 son las reglas candidatas (combinada y π aprendido) y el mundo FACTOR.

Antecedentes: rondas 1 a 4 (`RESULTADO.md` a `RESULTADO_R4.md`); en la ronda 4, con K = 160 en CATALOGO: BAYES 0,528, CONFIRMA 0,672.
Reutilizo todo lo de las rondas anteriores.
Potencia previa: con los desvíos de la ronda 4, una diferencia pareada de 0,02 R/mes a K = 160 se ve con potencia ≈ 0,9; T12 no tiene
antecedente (en el humo, la |correlación| media subió de 0,054 a 0,08): si cuesta menos de 0,03 R/mes, la potencia baja de 0,8.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5, §4, §10, K51; el error de la ronda 1 (cota contra un nulo exacto sin margen).
Diagnóstico de mecanismo: no aplica — sin grilla de parámetros; K, s = 0,25 y la grilla de π fijados acá.
Frecuencia: no aplica como estrategia — la unidad es R neto por mes DESC del pseudo-forward.
K68: excluye — no lee M1 de NT8; usa las tablas de eventos del banco del PR 210.
Pregunta 1: ¿qué regla gana según la tanda? T10–T12 y el veredicto por tamaño de tanda, familia BH CARTERA_DEBIL.
Pregunta 2: ¿de dónde? (no mata) reales y falsas que entran por regla, exposición, π aprendido medio, |correlación| media por mundo,
todas las diferencias pareadas entre candidatas.
