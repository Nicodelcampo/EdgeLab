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

## Qué sigue
Usar el clima al diseñar: medir las próximas ideas de índices por separado en clima bueno y malo. `REGLAS_NUEVAS.csv` y `FICHAS_MEDIDAS.jsonl` evitan repetir las 60 fichas.

Rehacer: `python -m edgelab sinapsis --forzar` y `reglas_nuevas.py`. Las dos primeras filas y la del tamaño se midieron con programas descartables que no se guardaron.
