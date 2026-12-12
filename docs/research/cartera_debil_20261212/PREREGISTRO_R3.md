# Cartera de ventajas débiles sin confirmación — pre-registro de la ronda 3: menos ideas reales (2026-12-12)

Estado: PRE-REGISTRO. 3 pruebas nuevas en la familia `CARTERA_DEBIL` (total de la familia: 9). Etapa EF2. Calibración del proceso de
decisión: no evalúa una estrategia de mercado. No toca REP, HOLDOUT, EMBARGO ni TERMINAL de A5 (tablas de eventos DESC del banco con el
signo de cada fecha sorteado). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/cartera-debil-20261212`. Pedido: Nico, 2026-12-12 — «La mayoría no tendrá potencia y eso lo sabemos.
Se puede ser rentable igual». Esta ronda sale de la nota del coordinador del 2026-12-12: medir qué tan sensible es la ganancia a la
proporción de ideas reales (1 de 20 y 1 de 40), porque con el decaimiento McLean-Pontiff la tasa realista probablemente sea menor que 1 de 10.

## Qué cambia respecto a la ronda 2
La regla, el banco, los comparadores y las 5.000 rondas por escenario son los de la ronda 2 (commit 7df03e67). Cambian sólo los mundos:
- P05: 1 de cada 20 ideas es real (π = 0,05), forward igual al histórico.
- P025: 1 de cada 40 ideas es real (π = 0,025), forward igual al histórico.
- P025_DECAE: 1 de cada 40, y la ventaja real rinde la mitad en el forward (decaimiento tipo McLean-Pontiff).
La regla sigue usando su prior de 0,10 (sobrestima la tasa real 2× y 4×): es lo que pasaría en la práctica si el prior no se recalibra.
Se suma un comparador descriptivo, BAYES_PI_VERDAD, que usa como prior la tasa real del mundo (lo mejor que daría calibrar π con el
forward); no consume el generador aleatorio, así que las demás reglas dan exactamente lo mismo con o sin él (verificado).
Semilla nueva 20261216. Código: `tools/cartera_debil_banco.py medir --ronda 3`.

## Justificación económica
Si la mayoría de las ideas no tiene ventaja, lo que importa es cuánto cuesta pagar fricción en las falsas para cobrar las pocas reales.
La regla sólo pone peso donde el valor esperado neto del posterior es positivo y lo achica por incertidumbre; con menos ideas reales debería
operar menos, no perder. Si con 1 de 40 la cartera pierde contra no operar, la propuesta "rentable sin potencia" tiene un piso de tasa real
que hay que declarar antes de usarla.

## Pruebas (familia CARTERA_DEBIL, 3 nuevas) — IC 95 % normal sobre 5.000 rondas, diferencias pareadas por ronda
- T4: en P05, BAYES con límite inferior > 0 (R neto por mes).
- T5: en P025, BAYES con límite inferior > 0.
- T6: en P025, BAYES − AZAR con límite inferior > 0 (elegir sigue sirviendo con 1 de 40).
Lectura: T4 + T5 + T6 → SE_SOSTIENE (la ganancia sobrevive a 1 de 40). T4 sin T5 o T6 → SOLO_HASTA_1_DE_20. Falla T4 → NO_SE_SOSTIENE.
Esta ronda no cambia el veredicto INTEGRAR de la ronda 2: dice hasta qué tasa real se puede esperar ganancia y si hay que recalibrar π.

## Cómo podría refutarse
T4/T5 caen si con pocas ideas reales la fricción de las falsas que pasan el filtro se come lo que rinden las reales (con prior 0,10 la
regla sobreestima cada idea). T6 cae si con 1 de 40 elegir por posterior ya no separa mejor que el azar con la misma exposición.
P025_DECAE es el caso más duro: se reporta, no tiene prueba propia.

Antecedentes: rondas 1 y 2 (`RESULTADO.md`, `RESULTADO_R2.md`); en la ronda 2, P04 (1 de 25) dio BAYES 0,142 R/mes [0,131; 0,153].
Reutilizo todo lo de las rondas 1 y 2.
Potencia previa: con los desvíos de la ronda 2 (IC de BAYES en P04 ±0,011), la potencia para ver BAYES > 0 con una media de 0,05 R/mes es
≈ 1; para una media de 0,01 R/mes es ≈ 0,5. Una ganancia de 0,01 R/mes no importaría en la práctica, así que la baja potencia ahí no cambia
la decisión.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5, §4, §10, K51; el error de la ronda 1 (cota contra un nulo exacto sin margen).
Diagnóstico de mecanismo: no aplica — sin grilla; tasas reales elegidas antes de correr (1 de 20 y 1 de 40, las del pedido).
Frecuencia: no aplica como estrategia — la unidad es R neto por mes DESC del pseudo-forward; TODAS es la variante más frecuente.
K68: excluye — no lee M1 de NT8; usa las tablas de eventos del banco del PR 210.
Pregunta 1: ¿gana? R neto por mes de BAYES con 1 de 20 y 1 de 40 ideas reales, contra cero y contra AZAR (T4–T6), familia BH CARTERA_DEBIL.
Pregunta 2: ¿de dónde? (no mata) prior mal calibrado (vs BAYES_PI_VERDAD), freno (vs BAYES_SIN_FRENO), confirmación (vs CONFIRMA),
decaimiento (P025_DECAE); placebo de dirección = mundos nulos de la ronda 2, exposición equivalente = AZAR.
