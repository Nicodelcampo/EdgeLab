# Qué protege a la canasta cuando caen los índices

EdgeLab · Tanda 39 · Sólo los 46 meses DESC entre enero de 2020 y septiembre de 2026

**Priorizar la prueba de ejecución de RUPTURA_PREVIA con posición neta en Nasdaq.** La simulación mejoró el beneficio y redujo las caídas en ambas versiones swing. No hay evidencia suficiente para asegurar que protege mejor que una distribución aleatoria de sus operaciones en el mismo mes. No abrir reservas ni financiar una evaluación por este resultado.

## Comparación en el mismo período

Se fijaron tres complementos y dos referencias antes de medir. Cada fila suma una sola estrategia. El yen utiliza un contrato entero 6J. Las rupturas usan un micro MNQ. Los importes en USD incluyen fricción. La caída M1 se mide entre marcas por minuto, no entre extremos de cada vela.

| Canasta | Neto | Caída M1 | Caída diaria | Aporte en las 10 peores ruedas de la base | Meses negativos |
|---|---:|---:|---:|---:|---:|
| Swing 37 | 12.482 | 4.514 | 3.352 | — | 10 |
| + ORB_NQ | 26.007 | 4.257 | 4.059 | +840 | 17 |
| + RUPTURA_PREVIA | 25.557 | 3.591 | 2.721 | +1.202 | 12 |
| + YEN_PAGO | 15.517 | 3.743 | 2.777 | +338 | 13 |
| Espera 38 | 13.666 | 3.879 | 3.079 | — | 11 |
| + ORB_NQ | 27.191 | 3.486 | 3.215 | +2.526 | 15 |
| + RUPTURA_PREVIA | 26.740 | 3.235 | 2.092 | +1.475 | 12 |
| + YEN_PAGO | 16.700 | 3.236 | 2.630 | +338 | 14 |

ORB_NQ dio más dólares y aumentó la caída al cierre en ambas bases. YEN_PAGO tuvo 77 operaciones y aportó poco en las peores ruedas. La correlación diaria de RUPTURA_PREVIA con espera fue −0,081. Su aporte fue positivo en cada año parcial observado. Desde 2020 es el tramo común porque la serie de ruptura empieza ahí, una fecha seleccionada en investigación anterior. No extrapolar al historial completo ni sumar estos beneficios a las cifras de la tanda 38.

## Control posterior de capacidad

Para la ruptura de 09:00–09:15, se usa la señal publicada con filtros, entrada a partir de las 09:31 y salida hasta las 15:55 NY. Se mantienen sus reglas y las órdenes swing. Si hay un MNQ largo y la ruptura vende, la posición agregada pasa a cero y se restaura al terminar la ruptura si sigue vigente la compra. Si ambas compran, sumar un MNQ sólo cuando el total absoluto de contratos no exceda cuatro. Contabilizar las dos estrategias por separado y cobrar ambas fricciones. Es una simulación contable con cantidades equivalentes, pendiente de probar en el motor de órdenes y frente a reglas de cada firma.

- Entraron 427 de 429 señales. Hubo 12 ventas que neutralizaron un largo y dos compras omitidas por capacidad. El complemento sumó USD 12.642 y conservó USD 7.542 al quitar sus cinco mejores fechas.
- **Espera más ruptura con tope** produjo USD 26.308 netos, 25.572 con costos adversos. La caída M1 fue USD 3.235 y la peor rueda perdió USD 1.217. El Sharpe anualizado de los resultados mensuales en dólares subió de 1,42 a 2,10. Difiere del Sharpe en puntos básicos de las tandas anteriores. La cartera tuvo 12 meses negativos frente a 11. Escalada a la volatilidad diaria observada de espera dio USD 20.917 y caída M1 de 2.572. Este último diagnóstico requiere cantidades fraccionarias y usa volatilidad de toda la muestra.
- **Base 37 más ruptura con tope** produjo USD 25.125 y caída M1 de USD 3.591. Su peor rueda perdió USD 1.558.
- Si se prohíbe operar ante cualquier posición Nasdaq existente, quedan fuera 20 señales. Con costos adversos, un dólar extra y stops redondeados en contra, el aporte en las diez peores ruedas de espera pasa a −19 y el de la base 37 a −147. No implementar la omisión como sustituto de la neutralización.

## Incertidumbre y alcance

Se barajaron 9.999 veces las fechas del complemento dentro de cada mes, preservando la cantidad de ruedas malas de la referencia. La probabilidad unilateral nominal de igualar o superar el aporte de ruptura sin tope fue 0,060 en la base y 0,059 en espera. ORB_NQ dio 0,174 y 0,010. Ninguna alternativa pasó 0,05 en ambas referencias. No se ajustó por comparaciones múltiples. Los meses son discontinuos y se eligieron estrategias con evidencia previa. El tamaño de 6J no es comparable al de MNQ. La simulación no incluye márgenes, reglas de evaluación, cuotas o retiros.

Se usaron operaciones DESC existentes, sin recalibrar entradas ni mezclar días sin señal con operaciones. Las barras M1 se filtraron a DESC antes de materializar precios. Para cada instrumento se valorizó el recorrido de cierre a cierre de minuto, con precios de salida publicados y costo cargado al entrar. Ocho rupturas terminan en su minuto de entrada. El orden dentro de la vela y el precio de ejecución real no quedan demostrados. ORB_NQ lleva USD 2 adicionales por operación. Los controles posteriores mantienen la convención del estudio de origen para empalmes. Las carteras requieren tenencia nocturna y no corresponden a una cuenta exclusivamente intradía.

Desde la carpeta del estudio ejecutar con M1_DIR y el entorno de EdgeLab los scripts aporte39.py, control39.py y capacidad39.py. APORTE39.csv contiene las comparaciones, DIAS39.csv y ANUAL39.csv las series, CONTROL39.csv y CAPACIDAD39.csv los diagnósticos posteriores. PATAS39.csv.gz contiene las operaciones complementarias. Filtrar una regla por vez porque tope4 reutiliza las entradas de ruptura. REP, HOLDOUT y terminal siguieron cerrados.
