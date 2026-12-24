# Pared gamma al frente como filtro de entrada en NQ: no agrega

Estado: EXPLORACION (sólo DESC; REP y HOLDOUT sin tocar). Continúa `docs/research/paredes_opciones_20261223/EXPLORACION.md`. Plan fijado antes de abrir resultados: `PLAN.md`. Una lectura principal, su versión sin W y cinco secundarias.

## Pregunta
¿Rinden distinto las entradas que tienen la pared gamma de QQQ al frente a 0,4 ATR o menos?

Datos: 14 módulos de NQ, 10.378 operaciones en 834 fechas DESC (2018 a noviembre de 2025), sólo días con las dos paredes. Neto en desvíos de cada módulo, sumado por fecha.

## Resultado
| | Cerca | Diferencia contra el resto | t | p contra placebo |
|---|---:|---:|---:|---:|
| **Principal, 0,4 ATR** | 3.517 en 573 fechas | −0,015 | −0,57 | **0,77** |
| Sin W | 2.026 en 523 | −0,023 | −0,67 | 0,63 |
| 0,2 ATR | 1.864 en 464 | +0,011 | +0,31 | 0,81 |
| 0,7 ATR | 5.210 en 682 | −0,011 | −0,43 | 0,89 |
| Ponderada por concentración | 3.517 | – | −1,29 | 0,38 |
| Pared atrás a 0,4 ATR | 2.808 en 531 | −0,045 | −1,69 | 0,22 |

- **No pasa la regla fijada.** Cambia de signo entre distancias, módulos y años. Sacando un año por vez queda entre −0,029 y −0,005.
- Intervalo de 95 % de la diferencia: −0,062 a +0,039. No descarta un efecto chico; con esta muestra tampoco se puede probar.
- **La trampa:** omitir esas entradas sube el Sharpe de la canasta de 1,04 a 1,22. Pero con paredes de otras fechas sube, en mediana, a 1,27. La mejora no viene de gamma, y además el total baja 13 %.

## Placebo
- Es la pared de otra fecha, a la misma distancia en semianchos esperados del precio de referencia, puesta sobre el precio y la volatilidad del día propio. Conserva volatilidad y geometría sin copiar la distancia a la entrada. Marca «cerca» al 34,1 % de las operaciones, contra 33,9 % de la real.
- Su t típico es −1,15, no cero: tener *cualquier* nivel de ese tipo al frente acompaña a entradas algo peores. Por eso se agregó, después de ver el resultado, el p centrado en el placebo: 0,52 en total y 0,81 sin W. Misma conclusión.
- Falsos positivos en 10.000 series nulas: 5,0 % con signo al azar por fecha, 6,1 % por semana (límite 5 %). El exceso no cambia nada en un resultado nulo.
- Las semanas de cambio de contrato ya estaban afuera de la tabla de paredes.

## Alcance
Se cierra el filtro de pared gamma al frente a 0,4 ATR sobre estos módulos de NQ. No se midió ES, ni rebote o ruptura en la pared, ni gamma con signo. Los módulos se armaron afuera, con años que se pisan con éstos.

`soporte.py`, `ruido.py` y `ruido3.py` son la auditoría de walls_03. Los scripts leen tablas de Astra y operaciones que no se publican.
