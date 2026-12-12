# Cartera de ventajas débiles sin confirmación — pre-registro de la ronda 2 (2026-12-12)

Estado: PRE-REGISTRO. 3 pruebas nuevas en la familia `CARTERA_DEBIL` (total de la familia: 6). Etapa EF2. Calibración del proceso de
decisión: no evalúa una estrategia de mercado. No toca REP, HOLDOUT, EMBARGO ni TERMINAL de A5 (tablas de eventos DESC del banco con el
signo de cada fecha sorteado). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/cartera-debil-20261212`. Pedido: Nico, 2026-12-12 — «La mayoría no tendrá potencia y eso lo sabemos.
Se puede ser rentable igual». Decisión de método mía según el North Star (delegado el 2026-12-11).

## Por qué hay ronda 2
La ronda 1 (`RESULTADO.md`) dio NO_INTEGRAR por la cota del nulo, que planteé mal: pedía BAYES ≥ AZAR en media puntual en NULO_NETO_CERO,
donde toda celda rinde 0 neto y el valor esperado de cualquier selección es exactamente 0 (una moneda al aire). Ese veredicto queda como
está. Esta ronda cambia SÓLO la cota y la semilla, y vuelve a exigir T1–T3 desde cero: nada de la ronda 1 cuenta a favor.
Cambio respecto a falla previa: la cota del nulo pasa a no inferioridad con IC; semilla nueva 20261215; regla, banco, escenarios,
comparadores, pruebas y número de rondas (5.000 por escenario) idénticos a `PREREGISTRO.md` y al código del commit a154eaeb
(`edgelab/generador_prior/cartera_debil.py` sin cambios; `tools/cartera_debil_banco.py` sólo suma `--ronda 2`).

## Justificación económica
La misma de `PREREGISTRO.md`: decidir por valor esperado neto con un prior honesto, tamaño fraccional por incertidumbre, diversificación y
freno, en vez de operar sólo lo confirmado con una muestra que casi nunca tiene potencia.

## Pruebas (familia CARTERA_DEBIL, 3 nuevas) — IC 95 % normal sobre 5.000 rondas, diferencias pareadas por ronda
- T1 (primaria): en P10, BAYES − AZAR con límite inferior > 0 y BAYES > 0 en R neto por mes.
- T2: en P10, BAYES − CONFIRMA con límite inferior > 0.
- T3: en P04, BAYES con límite inferior > 0.
- Cota del nulo (condición): en NULO_REALISTA y en NULO_NETO_CERO, BAYES − AZAR con límite inferior > −0,01 R/mes (no inferioridad) y
  BAYES ≥ −0,10 R/mes. El margen 0,01 R/mes lo fijo VIENDO la ronda 1 (allí las diferencias en los nulos fueron de ±0,003 y la ganancia en
  P10 ≈ 0,35): es ≈ 3 % de lo que la regla gana cuando hay ventajas; se declara como tal.
Veredicto: T1 + T2 + cota → INTEGRAR. T1 + cota sin T2 → DIAGNOSTICO. Falla T1 o la cota → NO_INTEGRAR. T3 se reporta.

## Cómo podría refutarse
Igual que la ronda 1: T1 falla si el posterior no separa mejor que el azar; T2 si confirmar con toda la muestra ya da lo mismo o más
(en la ronda 1 la diferencia fue +0,010 con IC +0,005 a +0,016: es la prueba que más puede caer con semilla nueva); la cota si en un mundo
sin ventajas la regla pierde más de 0,01 R/mes que el azar con la misma exposición.

Antecedentes: los de `PREREGISTRO.md` y la ronda 1 (`RESULTADO.md`). Reutilizo todo lo de la ronda 1.
Potencia previa: con los desvíos de la ronda 1, el IC de BAYES − CONFIRMA mide ±0,0055: la potencia para ver +0,010 es ≈ 0,92 a una cola;
las demás pruebas tienen potencia ≈ 1.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5, §4, §10, K51; y el error de la ronda 1 (comparar contra un nulo exacto sin margen).
Diagnóstico de mecanismo: no aplica — sin grilla; todo fijado en `PREREGISTRO.md` y acá.
Frecuencia: no aplica como estrategia — la unidad es R neto por mes DESC del pseudo-forward; TODAS es la variante más frecuente.
K68: excluye — no lee M1 de NT8; usa las tablas de eventos del banco del PR 210.
Pregunta 1: ¿gana? R neto por mes del pseudo-forward de BAYES contra cero, AZAR y CONFIRMA (T1–T3), familia BH CARTERA_DEBIL.
Pregunta 2: ¿de dónde? (no mata) elegir (vs AZAR), tamaño (vs BAYES_IGUAL), freno (vs BAYES_SIN_FRENO), prior (vs BAYES_PI04), y cuánto
pierde la confirmación sólo en REP (CONFIRMA_REP); placebo de dirección = mundos nulos, exposición equivalente = AZAR.
