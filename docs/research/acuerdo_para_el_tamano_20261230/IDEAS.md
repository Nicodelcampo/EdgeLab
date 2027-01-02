# T, R, Z y ORB_NQ juntas: ¿el acuerdo entre mercados dice cuánto arriesgar? (2026-12-30)

Escrito y subido antes de medir. Sólo DESC. REP y HOLDOUT de las cuatro ya están gastados: esto no se confirma ahí sin permiso nuevo.

**Motivo:** `metodo_factores_20261230` midió que buscar factores pide 1.200 casos o más, y ninguna de las cuatro los tiene sola en años recientes. Son la misma cosa (seguir el movimiento del Nasdaq en la mañana), así que juntas dan unos 4.000. También midió que dos mercados relacionados que avisan a la vez rinden más que la suma, pero no cubren el costo. En una regla que ya lo cubre, ese extra debería ir entero al neto.

**Dos medidas para cada operación, fijas:**
1. **ACUERDO:** a las 09:31 cada uno de los otros mercados relacionados (correlación de 60 días de 0,3 o más) hace su pronóstico hasta las 15:55 con sus propios factores, aprendiendo de años anteriores. Se cuentan los fuertes que van con la operación menos los que van en contra.
2. **JUNTOS:** modelo con los 243 factores del minuto de entrada, el acuerdo y de qué regla es, aprendiendo año por año sólo del pasado (`barrido.juzgar`).

**Uso:** tamaño 1,5 en el tercio alto, 1 en el medio y 0,5 en el bajo; los cortes salen de años anteriores. Se compara con tamaño parejo a igual desvío diario.
**Pasa** si la correlación con el neto tiene p de 0,05 o menos contra la misma serie corrida en el tiempo, el tamaño variable mejora el Sharpe en pares e impares y desde 2020, y ayuda en tres de las cuatro.
**Se informa** además cada regla por separado y el azar de sortear el tamaño. Las operaciones de T, R y Z no se suben; sólo resultados sumados.
