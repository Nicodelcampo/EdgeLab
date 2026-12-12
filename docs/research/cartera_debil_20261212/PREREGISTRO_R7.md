# Cartera de ventajas débiles sin confirmación — pre-registro de la ronda 7: holgura del tope de riesgo para apuntar a 5 % (2026-12-12)

Estado: PRE-REGISTRO. 2 pruebas nuevas en la familia `CARTERA_DEBIL` (total de la familia: 20). Etapa EF2. Calibración del proceso de
decisión: no evalúa una estrategia de mercado. No toca REP, HOLDOUT, EMBARGO ni TERMINAL de A5 (tablas de eventos DESC del banco con el
signo de cada fecha sorteado). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/cartera-debil-20261212`. Pedido: Nico, 2026-12-12 — «La mayoría no tendrá potencia y eso lo sabemos.
Se puede ser rentable igual». Esta ronda sale de la nota del coordinador del 2026-12-12 tras la ronda 6: el tope apuntaba a 5 % de pasar
8 R y quedó en 1,2 %, a costa de un cuarto a un tercio del R/mes; ajustar sólo el objetivo del tope para apuntar a 5 % con 160 ideas y
factor común, medirlo en mundos nuevos y adoptarlo si cumple 5 % con margen y recupera R/mes.

## Qué se ajusta y qué no
- Sólo el objetivo del tope: `tope_riesgo(..., holgura=h)` achica la cartera para que k_dd(tanda) · σ diaria · √sesiones no pase de
  h × `dd_max_r`. `dd_max_r` de `config/cartera/cartera.json` (8 R, decisión humana) no se toca: sigue siendo el límite de la cuenta
  contra el que se mide la caída. Cambiar el 8 R de la config movería también la vara de la prueba; por eso la perilla es el objetivo.
- Todo lo demás queda como en la ronda 6: regla por tanda, π aprendido, CONFIRMA desde 40, k_dd por tanda (`calibracion_r6.json`),
  freno por celda, fricción, banco y mundos.
- Por qué se pasaba de prudente (`RESULTADO_R6.md`): k_dd garantiza el 95 % ronda por ronda; como la mayoría de las carteras quedan muy
  por debajo, la chance total de pasar 8 R termina en 1 %.

## Elección de la holgura (vista antes de este pre-registro; no se reusa para medir)
`tools/cartera_debil_banco.py elegir_holgura` sobre las filas de la ronda 6 (`rondas_r6.csv.gz`, semilla 20261220, K = 160 FACTOR,
5.000 rondas). La caída y el R/mes del forward son lineales en la escala de los pesos (verificado en esas filas: error máximo 1e-13), así
que con la caída y la σ de la muestra de FINAL_SIN_TOPE se recalculan con cualquier holgura. La mayor holgura a 0,01 con P(caída > 8 R)
≤ 0,05 es **h = 1,44** (objetivo 11,52 R): P = 0,050 y 0,511 R/mes, contra 0,012 y 0,415 con h = 1 (`eleccion_r7.json`). La misma h vale
para todas las tandas y los dos mundos (no se elige una por tanda).

## Qué se mide
Mundos nuevos: semilla 20261222, 5.000 rondas por escenario, los 8 escenarios de la ronda 6 (K = 20, 40, 80, 160 × CATALOGO, FACTOR,
1 de 40 ideas reales). Reglas: FINAL (tope de la ronda 6, h = 1), FINAL_HOLGURA (h = 1,44) y FINAL_SIN_TOPE.
`tools/cartera_debil_banco.py medir --ronda 7 --procesos 4`. Corrida de humo vista antes: 3 rondas con semilla 1, sólo para verificar el
código; la medición no la reusa.

## Justificación económica
Con 8 R de límite, un tope que deja la chance de pasarlo en 1 % le cede a la cuenta R/mes que no necesita ceder. Si el objetivo de 5 %
se sostiene en mundos nuevos, se recupera cerca de 0,1 R/mes con 160 ideas sin pasar el riesgo pactado.

## Pruebas (familia CARTERA_DEBIL, 2 nuevas) — IC 95 % normal, 5.000 rondas
- T16: con K = 160 (FACTOR), P(caída del forward > 8 R) de FINAL_HOLGURA con IC dentro de (0,025; 0,075): cumple 5 % ± 2,5 puntos.
- T17: con K = 160 (FACTOR), R/mes FINAL_HOLGURA − FINAL (pareada por ronda) con límite inferior > 0: recupera R/mes.
Decisión: si pasan las dos, `HOLGURA_TOPE` = 1,44 en `cartera_debil.py` y el armado del PR 221 la usa; si cae cualquiera, queda el tope
de la ronda 6 (h = 1).

## Cómo podría refutarse
T16 cae por arriba si la h elegida aprovechó el ruido de las filas de la ronda 6 (la chance en mundos nuevos pasa de 7,5 %), y por abajo
si la relación entre σ de la muestra y caída del forward cambia con la semilla. T17 cae si la holgura no cambia la escala en casi
ninguna ronda.

Cambio respecto a falla previa: la memoria activa puede marcar colisión con F-FRENO-DIARIO-NO (freno diario de cartera por P&L, que no
bajó la quema). Esta ronda no mide un freno diario por P&L ni corta operaciones según el resultado del día: el tope fija el tamaño de la
cartera una vez, antes del forward, con la σ de la muestra; el freno por celda es el de las rondas 2–6.

Antecedentes: rondas 1 a 6 (`RESULTADO.md` a `RESULTADO_R6.md`). Reutilizo todo lo de las rondas anteriores.
Potencia previa: T16 es una proporción con 5.000 rondas (error ≈ ±0,006 cerca de 0,05), así que una chance real entre 3,1 % y 6,9 %
pasa; T17 con las filas de la ronda 6 da una diferencia de ≈ +0,10 R/mes con un desvío pareado chico (potencia ≈ 1).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5, §4, §10, K51; el error de la ronda 1 (cota contra un nulo exacto sin margen).
Diagnóstico de mecanismo: no aplica — sin grilla de parámetros; h elegida con filas de otra semilla, 8 R tomado de la configuración.
Frecuencia: no aplica como estrategia — la unidad es R neto por mes DESC del pseudo-forward.
K68: excluye — no lee M1 de NT8; usa las tablas de eventos del banco del PR 210.
Pregunta 1: ¿la holgura cumple 5 % y recupera R/mes? T16–T17, familia BH CARTERA_DEBIL.
Pregunta 2: ¿de dónde? (no mata) P(caída > 8 R), R/mes, caída p95 y escala media por tanda y mundo para las tres reglas.
