# El método para buscar factores, y dos activos que se potencian (2026-12-30)

Estado: EXPLORACION, sólo DESC. Planes en `IDEAS.md`, subidos antes de medir.
Frecuencia: la regla del Nasdaq con acuerdo opera 3,9 días por mes; el resto es estudio de método.
Lectura en dos preguntas: **Pregunta 1, ¿gana neto?** Ninguna regla nueva pasa. **Pregunta 2, ¿de dónde sale?** Juntar muchos factores débiles con freno conserva; elegir el mejor, no. Y dos activos relacionados que avisan a la vez dan más que la suma, pero por debajo del costo.

Miradas: 36 combinaciones de forma y objetivo, 24 estrategias, 3 horarios de pares, 12 saldos de acuerdo y 5 variantes del Nasdaq.

## A. Qué forma de buscar conserva (oro, aprendiendo sólo del pasado, promedio de seis objetivos)
| Forma | Correlación con lo que pasó | Objetivos que pasan |
|---|---|---|
| **Todos juntos con freno, sin cruces** | **0,031** | 2 de 6 |
| Los 30 mejores votando | 0,022 | 2 de 6 |
| El mejor de todos | 0,007 | 0 de 6 |
| Todos juntos, con 12.000 cruces | 0,027 | 2 de 6 |
| El mejor cruce | 0,005 | 0 de 6 |

Agregar miles de cruces no suma nada. Es lo mismo que el repo ya había medido por otro camino (`factores_que_se_potencian_20261228`).

## B. Cuántos casos hacen falta (parte recuperada de un efecto plantado de 0,10)
| Lo que hay de verdad | 600 casos | 1.200 | 2.300 | Mejor forma |
|---|---|---|---|---|
| Treinta factores débiles | 1 % | 9 % | 37 % | juntos |
| Un solo factor | 32 % | 45 % | 78 % | el mejor, sin cruces |
| Un cruce | −6 % | 11 % | 42 % | el mejor cruce |

**Con menos de 1.200 operaciones casi nada se puede aprender**, sea cual sea la forma. La mayoría de las estrategias del repo tiene entre 200 y 1.000: buscarles filtros una por una es, casi siempre, elegir ruido. Con un efecto de 0,20 alcanza con la mitad.

## C. Las estrategias del repo (243 factores en el minuto de cada entrada)
- 24 miradas (3 más tienen menos de 150 operaciones); 22 con juicio y 18 con tamaño para juicio propio.
- **En promedio el contexto ayuda algo:** correlación 0,035, a favor en 16 de 22, y 4 de 18 con p de 0,10 o menos contra 1,8 por azar (eran 6 antes de corregir K79). Muchas comparten días, así que no son 22 pruebas independientes.
- **No pasa ninguna.** Corregido por K79: NOCHE_ARRIBA (0,48 brutos en la mitad alta contra 0,22 en la baja) figuraba como la única que pasaba, con p 0,010. Opera varios mercados el mismo día y el azar estaba mal sorteado; bien hecho, la p es 0,070.
- PRIMA_QQQ da p 0,020 pero sólo en años impares. ORB_NQ, 0,149 contra 0,111 (p 0,05): no alcanza para filtrarla.

## D y E. ¿Dos activos relacionados multiplican?
| De 09:46 a 15:55, 178 pares | Bruto |
|---|---|
| Avisa sólo A | 0,0002 |
| Avisa sólo B | 0,0011 |
| **Avisan los dos para el mismo lado** | **0,0210** |

**Sí, más que en proporción:** el excedente es 0,020 y el azar no lo da (p 0,005). De noche no aparece (p 0,68 y 0,56). Pero el costo es 0,042, así que el neto da −0,021.
Con tres o más mercados de acuerdo el bruto sube a 0,035 y el neto queda en −0,005, casi empatado (p 0,035). A las 10:31, −0,010; a las 11:31 se pierde.

**Por qué puede multiplicar el beneficio:** el costo es fijo. Todo lo que el acuerdo agrega por encima va entero al neto. Por eso conviene usarlo donde operar cuesta poco.

## F. En el Nasdaq, el más barato
Neto +0,067 sin stop, el mejor de 15 mercados (p 0,04 contra el mejor por azar). Con stop queda en +0,033, t 1,0; pierde en años pares y sin sus diez mejores días. Se parece a ORB_NQ (correlación 0,44). **No pasa.**

## Cómo usar el método
1. `contexto_minuto.de_operaciones` y `contexto`: qué pasaba en todos los mercados cuando entró cada operación.
2. `barrido.juzgar(..., "juntos")`: pronostica cada año sólo con los anteriores y lo compara con el azar. Con menos de 1.200 casos, sólo como pista.
3. `barrido.en_grupo` cuando se miran varias estrategias.
4. `barrido.barrer` y `eligen_afuera` para saber si un conjunto de miles de factores tiene algo, antes de mirar cuál.

Sigue: usar el acuerdo entre mercados para el tamaño de reglas que ya ganan y tienen costo bajo, juntando T, R, Z y ORB_NQ en una sola tabla para llegar a los casos que pide B.
