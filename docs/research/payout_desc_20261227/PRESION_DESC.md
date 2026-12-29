# Cuándo evitar una compra de Nasdaq al cierre

Estado: EXPLORACION · Tanda 16 · Sólo DESC · Se mantienen reservados REP, HOLDOUT y terminal.

**La pista más útil apareció en las compras.** Cuando el Nasdaq subió menos que el S&P 500, las 27 compras disponibles en la canasta perdieron USD 32,66 por micro en promedio. Al retirarlas, el neto medio de la regla pasó de USD 21,33 a 29,25. El filtro se eligió mirando estos resultados y cinco fechas explican la pérdida del grupo descartado. Conservar ambas reglas en papel.

## La decisión a las 15:00 de Nueva York

La regla de referencia sigue el movimiento de NQ de 09:30 a 15:00 si en la rueda previa VIX cerró sobre 22 o VIX9D sobre VIX. Se entra a las 15:02 si la base no mantiene MNQ abierto. Salida a las 15:55 o por stop nominal de hasta USD 240 incluida fricción base. Un micro equivalente, con posibles saltos. Se usan precios del futuro principal y costos de edgelab.costos. Se exigen las dos últimas ruedas NYSE en DESC y se mantienen las exclusiones de empalmes de la tanda 14.

La variante conserva las ventas. Para comprar exige además que el cambio porcentual de NQ desde las 09:30 supere el de ES en la misma ventana. Los empates y datos ausentes no habilitan compra.

| Cierre libre desde 2020 | Entradas | Por mes | Bruto USD | Neto USD | Adverso USD | Demora 1 min |
|---|---:|---:|---:|---:|---:|---:|
| Original | 211 | 4,59 | 25,28 | 21,33 | 20,33 | 18,74 |
| Fuerza relativa en ambos sentidos | 155 | 3,37 | 31,38 | 27,42 | 26,42 | 24,30 |
| Sólo filtrar compras | 184 | 4,00 | 33,20 | 29,25 | 28,25 | 26,05 |
| Además exigir aceleración en ventas | 137 | 2,98 | 35,97 | 32,02 | 31,02 | 25,92 |
| Ampliar la anterior con ventas sin tensión, débiles y aceleradas | 188 | 4,09 | 28,14 | 24,18 | 23,18 | 18,87 |

Los importes son medias por operación. El saldo del filtro de compras fue USD 5.381,78 frente a 4.500,00 de la original. Sin sus cinco mejores fechas quedaron 2.601,06 y 1.719,27 respectivamente. El filtro alcanza exactamente el piso mensual pero sólo proyecta 56 entradas en 14 meses. La versión ampliada registró 30 meses positivos de 46 y rindió menos por entrada. No se acreditó potencia alternativa.

## Qué tan firme es la diferencia

Antes de descontar operaciones superpuestas, en 160 compras con tensión desde 2020 la diferencia entre liderar y quedar rezagado fue USD 59,50. La ventaja mantuvo el signo al excluir un año por vez. En 14 pares únicos del mismo año y período, con subas a no más de 10 puntos básicos y rangos a no más de 25, la diferencia media fue USD 30,43. El emparejamiento alcanza pocos casos.

En 107 compras libres hubo 80 líderes (+22,88) y 27 rezagadas (−32,66). Al retirar las cinco peores de las rezagadas, su media subió a +12,23. Al retirar las cinco mejores de las líderes, su media cayó a −7,51. La diferencia libre tuvo p descriptivo 0,15. Antes de 2020, sin descontar solapes, las líderes dieron apenas +1,39 frente a −6,25.

En días de tensión con NQ y el mercado de destino al alza, los otros índices también cerraron mejor cuando NQ superó a ES. Los mercados comparten fechas y exposición. No son réplicas independientes.

| Compra de cierre | NQ supera a ES | NQ no supera a ES |
|---|---:|---:|
| NQ | +27,39 | −32,11 |
| ES | +15,90 | −23,80 |
| YM | +13,01 | −15,70 |
| RTY | +3,56 | −6,94 |

## Pregunta original sobre liquidaciones

En las 130 ventas con tensión desde 2020 ninguno de los cinco factores pasó la corrección de Benjamini-Hochberg. El menor q fue 0,78. Se compararon medias netas por micro mediante 19.999 cambios aleatorios de signo sobre contribuciones centradas agrupadas por mes. El contraste de compras surgió después y queda fuera de esta familia inicial.

| Factor observado | Sí · n | Sí · USD | Resto disponible · n | Resto · USD |
|---|---:|---:|---:|---:|
| También caen ES, YM, RTY, HG y CL | 11 | 29,64 | 32 | 34,29 |
| Aumenta volatilidad realizada | 68 | 47,82 | 62 | 26,55 |
| NQ cae más que ES | 96 | 41,39 | 34 | 27,19 |
| Rebote fallido | 24 | 20,07 | 106 | 41,66 |
| Caen al menos cuatro de cinco acciones | 95 | 40,48 | 32 | 26,78 |

Se comparó la suma de retornos logarítmicos M1 al cuadrado entre las dos medias horas anteriores a las 15:00. El rebote fallido requiere caída hasta las 14:00, recuperación por cierre de más de la mitad del descenso y vuelta por debajo del punto medio a las 15:00. Los faltantes se excluyen por factor. El petróleo limita la muestra común. La aceleración gana fuerza en el tramo posterior a septiembre de 2022 y no se sostuvo igual en el anterior.

Para las acciones se usó [CryptoSpartan/stocks_bars_1m](https://huggingface.co/datasets/CryptoSpartan/stocks_bars_1m), que declara datos de Alpaca. Se leyeron únicamente minutos DESC de 09:30 a 14:59, desde 2016, para AAPL, MSFT, AMZN, GOOGL, NVDA y el control QQQ. La participación en dólares se aproximó con volumen por cierre M1. La correlación de rangos entre el neto y el porcentaje negociado en acciones que acompañaban la caída fue +0,045. La selección retrospectiva tiene sesgo de supervivencia. No representa ponderaciones históricas, órdenes agresoras ni ventas obligadas.

## Control del reloj

El 19, 20 y 22 de octubre de 2020 aparecen simultáneamente en NQ y ES con más volumen de 00:00 a 05:29 que de 09:30 a 14:59. Los cocientes de NQ fueron 9,79, 12,04 y 15,42. El siguiente mayor reciente fue 0,29. El 19 la discrepancia intradía entre QQQ y NQ fue de unos 194 pb. Se sospecha un desfase, sin determinar la causa. Se excluyeron las tres fechas de operaciones y de la base de esta tanda, dejándolas como días sin actividad en el calendario. Las tandas históricas no se reescribieron. La regla de referencia pasa de 214 a 211 casos y el filtro de 187 a 184. Las tres eran ventas.

## Cobros simulados y combinación

El trío suma las reversiones de apertura en oro, Russell y Dow con VIX previo mayor a 22. Al combinar el cierre con compras filtradas y el trío, las adiciones a la base acumulan 503 operaciones en 279 fechas, 10,93 al mes, 23 meses positivos de 46 y USD 18,43 netos por entrada. Se proyectan 153 entradas en 14 meses por calendario. Sin las cinco mejores fechas, el saldo baja de USD 9.271,34 a 4.666,71. El conteo combinado no prueba independencia ni valida las estrategias.

| Lucid Flex 50K, consistencia 50 % | Cobro a 90 ruedas | Caja media USD |
|---|---:|---:|
| Base histórica | 15,11 % | −36,66 |
| Base + cierre original | 18,54 % | −11,10 |
| Base + cierre filtrado | 18,58 % | −6,22 |
| Base + trío + cierre original | 19,09 % | −29,86 |
| Base + trío + cierre filtrado | 20,06 % | −12,34 |

En la última fila, 79,95 % de las trayectorias terminó con caja negativa. Con retención del 30 % la probabilidad de cobrar bajó a 13,24 % y la caja media a −104,73 USD. En FTMO Futures Growth 50K al 50 % el cambio de filtro con trío apenas movió el cobro de 7,54 % a 7,56 %. No hay fundamento para comprar una evaluación por estos resultados.

La tabla usa los supuestos heredados de la tanda 14. Por escenario, 8.000 trayectorias con dos semillas en bloques de cinco ruedas DESC, USD 500 para gastos y una cuenta a la vez. La base incluye ORB_NQ, TERCER_VIERNES, BCE_SIGUE y TESTIMONIO. Se retiene 50 % de la media neta positiva de las patas base y de la bruta positiva de cada complemento antes de pagar toda la fricción. Caja equivale a retiros menos gastos. Parámetros de planes del repo, sin reverificación comercial. Son escenarios descriptivos.

## Reproducción

Con M1_DIR, CIERRE15.csv y OPERACIONES14.csv.gz de las tandas previas, apuntar ACCIONES_M1 al Parquet indicado arriba. Ejecutar presion16.py, medir16.py, relativo16.py, liderazgo16.py, compras16.py y canasta16.py. RELOJ16.csv conserva el diagnóstico y PRESION16.csv las oportunidades tras el descarte. Los demás CSV documentan cinco contrastes principales, 70 cortes, 68 comparaciones de fuerza relativa, 64 de liderazgo, 16 de sensibilidad, cinco variantes y 228 escenarios de cuenta solapados. Ninguna variante se nominó a validación.
