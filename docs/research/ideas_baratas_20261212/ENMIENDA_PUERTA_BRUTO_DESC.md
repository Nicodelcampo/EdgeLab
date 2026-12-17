# Enmienda a las tandas 1 a 4: puerta de bruto propio en DESC (2026-12-12)

Estado: ENMIENDA de PREREGISTRO.md, PREREGISTRO_T2.md, PREREGISTRO_T3.md y PREREGISTRO_T4.md, escrita antes de leer ningún resultado
de las tandas 1, 2 y 4 (la tanda 3 ya está medida, RESULTADO_T3_DESC.md).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Origen: la lección del lote 5 de la cartera débil (carry): el artículo prometía un bruto de 0,35 y el dato propio dio 0,05 por mercado y
mes contra 0,04 de costo. Las celdas de estas tandas pasaron la puerta de 2 × costo con el efecto publicado achicado
(`presupuesto.bruto_esperado`), no con un bruto propio: 38 de las 40 de T1, las 72 de T2, 2 de las 3 de T3 y las 87 de T4 (por sus madres).

## Qué cambia
- La puerta de costo se vuelve a pasar con el bruto medido en DESC: bruto medio por evento en la dirección de la regla, antes de costos,
  en las mismas unidades que el costo de la celda. Sigue si bruto DESC ≥ 2 × costo; si no, la celda se baja y no se gasta REP en ella.
  En T4, además, el bruto de la celda tiene que superar al de su complemento (eventos de la misma madre sin la condición).
- Las celdas con bruto propio ya medido antes de esta tanda (el gotobi del yen y la otra de T1 con `desc_ya_mirado`) siguen con su puerta.

## Qué no cambia
- El conteo. Medir el bruto con signo en DESC ES la lectura DESC de la celda: no ahorra una prueba, ahorra REP. Las 202 celdas siguen
  contadas en el registro global (40 + 72 + 3 + 87).
- La frontera: sólo DESC, filtrado dentro de Kaggle; ningún resultado de REP antes de que una celda pase esta puerta.
- Una sola lectura de DESC por celda: la hace quien mide la ronda 2 (PR 211) con esta puerta, no una corrida aparte de «magnitud»
  antes de la medición, que leería los mismos meses dos veces.

## Lo que sí se puede revisar sin mirar el signo
El costo en desvíos supone que el desvío del horizonte crece como √k (T2). Si en DESC crece menos (reversión), el costo en desvíos es
mayor que el declarado. Quien mida reporta, por celda, el desvío de la tenencia medido en DESC contra el supuesto; es un número sin
signo y se usa para recalcular el costo de la puerta, no para elegir celdas por resultado.
