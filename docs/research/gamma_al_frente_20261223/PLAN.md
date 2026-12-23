# Lectura gamma, fijada antes de abrir resultados (2026-12-23)

Estado: CERRADO (plan de una lectura exploratoria, sólo DESC).
- Datos: 14 modulos NQ, solo DESC, entradas 9:30-15:59 NY, fechas con las dos paredes gamma de W02.
- Variable: hay pared gamma al frente (en el sentido de la operacion) entre 0 y 0,4 ATR de la entrada.
- Resultado: neto de cada operacion / desvio de su modulo, menos la media de su modulo. Se suma por fecha.
- Estadistico: suma por fecha de (cerca - proporcion media del modulo) x resultado, estudentizado por fecha. Dos colas, 5 %.
- Placebo: la serie de paredes corrida entre fechas, todos los corrimientos de 10 a N-10. Se corre la distancia de la pared al precio de referencia en semianchos esperados y se aplica al precio de referencia y al semiancho del dia propio. Conserva volatilidad y geometria; no copia la distancia a la entrada.
- Calibracion: 10.000 series nulas con signo al azar por fecha y por semana.
- Decide: p del placebo < 0,05 en el total Y mismo signo con p < 0,10 sin W. Si no, se cierra «filtro de proximidad a 0,4 ATR en esta poblacion».
- Secundarios, no deciden: 0,2 y 0,7 ATR; ponderado por concentracion; sin semanas de cambio de contrato; por anio; por modulo; pared atras; efecto de omitir esas operaciones en la canasta.
