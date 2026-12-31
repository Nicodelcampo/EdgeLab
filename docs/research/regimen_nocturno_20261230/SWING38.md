# Canasta swing · Precio de entrada y estabilidad

Tanda 38 · Sólo DESC · 130 meses de enero de 2008 a septiembre de 2026

**Conservar la base 37 como referencia.** La versión de espera mejoró el neto y la caída en la simulación, pero ninguna alternativa pasó todos los criterios fijados. La ventaja incremental se pierde al eliminar sus cinco mejores fechas. No abrir reservas.

| Medida | Base 37 | Espera | Cancelación |
|---|---:|---:|---:|
| Operaciones completas | 579 | 579 | 549 |
| Operaciones mensuales | 4,45 | 4,45 | 4,22 |
| USD netos | 18.053 | 20.144 | 19.195 |
| Caída a las 15:55 | 3.352 | 3.079 | 1.960 |
| Caída por minuto | 4.514 | 3.879 | 2.970 |
| Peor rueda | −2.122 | −1.348 | −1.217 |
| Media del peor 5 % de ruedas activas | −722 | −588 | −494 |
| Meses negativos | 30 | 32 | 32 |
| Sharpe mensual anualizado sobre nominal | 0,76 | 0,98 | 0,92 |
| Incremento sin cinco mejores fechas del cambio | — | −1.270 | −2.858 |

## Cómo se ejecuta la espera

Conservar las 579 señales completas de la tanda 37, las mismas salidas, un micro por índice y cuatro plazas. Los 71 lunes complementarios conservan la entrada a las 15:55 y salida a la apertura siguiente.

Para los mínimos de siete y las compras con IBS inferior a 0,10 exigir la misma prima positiva que antes. A las 15:55 NY dejar una compra limitada un cuarto del rango regular por debajo del cierre de las 15:54, redondeando hacia abajo al tick. Si no opera un tick por debajo, comprar a las 09:30 siguientes. Para IBS sin mínimo detectado, si cayó tanto de 18:30 a 09:30 como desde esa apertura hasta 15:54, esperar directamente a las 09:30 siguientes. Si falta el dato nocturno, conservar la orden limitada. El control de cancelación, en ese caso de doble caída, sólo compra si toca con penetración y liquida a las 09:30, manteniendo reservada la plaza original.

Las 224 compras limitadas ahorraron USD 11.393. Los 194 rescates a mercado costaron 8.995 adicionales y las 90 esperas directas restaron 307. Quedaron 230 operaciones abiertas y cerradas en la misma fecha de Nueva York. La cartera ahora mezcla swing e intradía. Hubo 312 fechas de señal y 333 de ejecución. Se excluyeron 14 horizontes incompletos aunque ocuparon plaza.

## Qué tan estable es la mejora

El incremento de USD 2.091 se divide en +998 hasta 2017, +265 en 2018–2021 y +829 desde 2022, con redondeo. NQ aporta 1.652, YM 415, ES 133 y RTY −108. Sin las dos fechas de 2024 que inspiraron el cambio quedan +968. Con remuestreo por bloques de tres meses DESC consecutivos observados, el intervalo descriptivo del 95 % para la mejora mensual va de −20 a +52 dólares. Las variantes se eligieron tras ver datos y no hay corrección por búsqueda.

Con costo adverso quedan USD 19.311, con penetración de dos ticks 20.044 y con un minuto de demora en ambas puntas 19.051. La compra al límite se valora al precio pedido incluso con hueco favorable. M1 no reproduce la cola de órdenes ni la liquidez de MNQ real. La caída minuto a minuto suma cambios sincronizados desde cada entrada hasta el open de salida, incluyendo fricción. No observa extremos entre marcas. No se simulan retiros, margen ni swaps.

Los 51 escenarios tabulados incluyen referencia, controles y reglas repetidas entre fases. Los stops de USD 250 y 500 redujeron el neto base a 6.806 y 10.290. Se admite ejecución peor en huecos. Para el control de las 16:40 se usó la primera barra disponible desde esa hora, en 38 de 508 casos fue posterior. Las órdenes de la versión de espera tienen plazo a las 09:30.

## Auditoría y reproducción

Aplicando las advertencias K85 y K86 del traspaso de Claude, el promedio de USD 34,79 se calcula sobre 579 operaciones con aviso. Promediar las medias de 312 fechas daría USD 21,07 y cambiaría la ponderación. Los meses vacíos se conservan para frecuencia y Sharpe. No se sumaron avisos de miedo ni se usaron los ticks spot en investigación por Antigravity.

Desde esta carpeta en EdgeLab ejecutar con Python los scripts estabilidad38.py, espera38.py, proteccion38.py, limite38.py, final38.py y contraste38.py en orden. Para reconstruir extractos con M1_DIR, ejecutar primero precios38.py y añadir --m1 a espera38.py, proteccion38.py y final38.py. intradia38.py requiere los cuatro parquet M1. CARTERA38.csv incluye sólo la versión de espera completa. En OPS38F excluir cancelada y exigir completo. COMPARACION38.csv conserva todos los controles. Los planes PLAN38 a PLAN38F indican el orden de investigación. REP, HOLDOUT y terminal permanecieron cerrados.
