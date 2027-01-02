# Fondos atrapados y rupturas del Nasdaq: se ve en rangos, no en dólares (2026-12-29)

Estado: CERRADA, no se usa. Sólo DESC. Plan escrito y subido antes de medir (`IDEAS.md`, commit 542e22361).
Variantes miradas: 1 regla en 3 estrategias; después, 7 ajustes vecinos, 6 placebos y 2 formas de cambiar el tamaño.
Frecuencia: 587 operaciones contra los fondos y 545 a favor, en 141 meses de ORB_NQ.
Lectura en dos preguntas: Pregunta 1 (¿gana neto?): no agrega. En dólares, con T y ORB_NQ juntas, la diferencia es de 0,85 USD por día (t 0,1). Pregunta 2 (¿de dónde sale?): de los años de rango chico; ir del mismo lado que los fondos rinde menos en ORB_NQ.

| ORB_NQ, neto en rangos | Operaciones | Neto |
|---|---|---|
| Va contra los fondos | 577 | +0,053 |
| Fondos en el medio | 416 | +0,060 |
| Va del mismo lado que los fondos | 542 | +0,009 |

**Pasó lo que se había fijado.** Diferencia +0,043 rangos (p 0,015; antes 0,011, corregida por K78), mismo signo en compras, ventas, antes y desde 2020, y en RUPTURA_PREVIA y T.

**Pasó también un control más duro.** La posición cambia despacio y muchas operaciones comparten el dato. Corriendo la serie semanal en el tiempo, p 0,022 en ORB_NQ, 0,047 en T y 0,163 en RUPTURA_PREVIA. Con gestores de activos o con fondos en otros cinco mercados la diferencia va de −0,018 a +0,015. Con cortes de 0,2 a 0,5 y ventanas de 52 a 208 semanas el signo no cambia.

**Por qué no se usa igual.**
1. El motivo no se cumple como estaba escrito: el tercio del medio gana lo mismo que «atrapa». Nadie empuja más; en todo caso, falta gente cuando los fondos ya están de ese lado.
2. En la cuenta no mejora. T y ORB_NQ juntas, un MNQ cada una:

| Tamaño | USD por mes | Peor caída USD | Sharpe |
|---|---|---|---|
| Igual siempre | 337 | 2.660 | 1,47 |
| Mitad si va con los fondos | 296 | 2.456 | 1,47 |
| Afuera si va con los fondos | 254 | 2.252 | 1,33 |

3. En T desde 2020 el signo se da vuelta (−0,017).
4. Una lectura afuera no lo decidiría: con 101 meses, 6 % de chance aunque quedara toda la diferencia en dólares.

La mitad de tamaño se eligió después de ver los tercios: vale como descripción, no como prueba.

**Qué dejó.** `causa.p_corrida`, para causas que cambian despacio (posición semanal, régimen, tasas), donde repartir la etiqueta al azar da falsas alarmas. Y una lección: una mejora de una regla ya usada se juzga en dólares de la cuenta desde el primer paso.
