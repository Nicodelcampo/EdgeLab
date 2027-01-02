# Sinapsis: un modelo que aprende de todas las corridas

Estado: EXPLORACION, sólo DESC. Nada confirmado.
Frecuencia: no es una estrategia; no opera.
Lectura en dos preguntas: ¿gana neto? No aplica, ordena pruebas. ¿De dónde sale? De estados del mercado que mueven a muchas estrategias a la vez.

## Qué se probó
| Idea | Medida en años no vistos | Queda |
|---|---|---|
| Red sobre los días del mercado (3 versiones, 88 estados, 15 combinaciones de clase y ventana) | correlación −0,06 a +0,08, neto cero o negativo | No |
| Red sobre las palabras y la conducta de 1.040 series | mezclando fechas 0,28 a 0,45; prediciendo sólo hacia adelante y sin nombres que delatan, +0,06, +0,19 y −0,04 | No |
| Estrategia × estado, en neto | 0,124 | Reemplazada por la de bruto |
| **Estrategia × estado, en bruto** (472 estrategias, 29 campañas, 166 estados) | **0,130** contra 0,066 del mejor gemelo | **Sí** |
| Filtro elegido por la red para cada estrategia | +0,019 contra +0,027 del 95 % de los gemelos | No |
| Tamaño según lo que dispara cada día | Sharpe −0,01 en promedio | No |
| **Clima común de los índices**, sin la campaña medida ni reglas parecidas | bueno +0,093, malo +0,037; 96 % de los gemelos | **Sí, modesto** |
| 60 fichas mecánicas nuevas × 14 mercados (811 con datos, 1,08 millones de operaciones) | 14 netas positivas, una con t mayor que 2: nada para seguir | No |

## El error que casi pasa
La red parecía anticipar las 811 reglas que nunca había visto (0,043 contra 0,012 de los gemelos). En bruto dio −0,005: había aprendido que con miedo el rango crece y el costo pesa menos. Por eso la memoria ahora entra sólo en bruto y descarta los archivos que guardan sólo el neto en R.

## Qué muestra
Las estrategias intradía de índices rinden más después de caídas (S&P bajo su precio de hace 200 días, Alemania y Japón débiles, crédito débil) y menos cuando la volatilidad de 9 días está baja contra la de 30, o en días de la Fed. Es la misma causa que PÁNICO, vista en 22 campañas; no es un edge nuevo.

## Segunda vuelta (mismo día)
Correlación con años no vistos, promedio de los tres cortes. Base: 0,130.

| Cambio | Resultado | Queda |
|---|---|---|
| Resumir todo en 2 a 16 ejes comunes, elegidos dentro del entrenamiento | 0,139 en la memoria (empata en el corte hasta 2018 → desde 2019); en las 51 auditadas, de 0,105 a 0,124 | **Sí, mejora chica** |
| Vecinas por la firma de cada regla (cómo le va según se mueve su mercado) | 0,124; en reglas nuevas −0,008 | No |
| Sumar a la memoria las auditadas o las 811 mecánicas | 0,130 y 0,124 | No |
| Estados nuevos: opciones (skew, put/call, prima del QQQ) y anuncios macro | 0,129; opciones 0,051 y anuncios 0,076, los dos con un corte negativo | No |
| Un peso por familia de estados | baja de 0,119 a 0,097 | No |
| Quitar lo que explican miedo, tendencia e índices y aprender del resto | −0,004 y 0,013: no queda nada | No |
| Filtro por estrategia con la red resumida | +0,001 contra +0,019 del azar | No |
| Usar el clima en neto y en una cuenta prop | no le gana al azar (`docs/research/clima_en_props_20261226/`) | No |

**Lo que enseña:** la red sabe casi todo por miedo y tendencia, algo por crédito y tasas, y no hay prueba de que sepa de calendario ni del precio de la víspera. Cambiar el algoritmo mueve poco: falta información que no sea miedo.

**51 auditadas:** se examinan aparte, pero salieron del mismo repo y se eligieron en DESC; no son una prueba independiente del todo.

## Qué sigue
**Hecho el mismo día** (`docs/research/cerebro_cot_y_flujo_20261226/EXPLORACION.md`): COT no agrega nada y el flujo agresivo no muestra señal.
Datos que no sean miedo: posiciones de operadores (COT, sólo en la máquina de Nico) y flujo de órdenes. No repetir algoritmos sobre los mismos estados. `REGLAS_NUEVAS.csv` y `FICHAS_MEDIDAS.jsonl` evitan repetir las 60 fichas.

Rehacer: `python -m edgelab sinapsis --forzar` y `reglas_nuevas.py`. Las dos primeras filas y la del tamaño se midieron con programas descartables que no se guardaron.
