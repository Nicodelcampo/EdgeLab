# ¿La mordida sirve según el contexto? (2026-12-30)

Estado: CERRADA, sin ventaja. Sólo DESC, diez mercados, ticks de julio de 2025 a julio de 2026. Dos vueltas en `IDEAS.md`, cada una subida antes de medir; la segunda, después de ver la primera.
Frecuencia: 9.064 mordidas en 130 días; no hay regla para operar.
Lectura en dos preguntas: **Pregunta 1, ¿gana neto?** No aparece un contexto en que gane por la mordida. **Pregunta 2, ¿de dónde sale lo que asoma?** De ir contra lo que el mercado hizo ayer, que pasa igual en campanas sanas y no existe en los años anteriores.

Miradas: 28 (14 contextos por 2 momentos); después 199 factores y cruces por 2 momentos y 2 plazos, en mordidas y en campanas sanas.

## Un contexto por vez
| Contexto | t contra campanas sanas |
|---|---|
| Empuje de 60 minutos hacia la mordida | 2,4 |
| Tamaño de la mordida, al tocarla | 1,7 |
| Los otros 26 | 1,3 o menos |
| **Lo que da el azar mirando 28** | **3,1** |

No es falta de casos. En el mejor tercio de cada contexto el movimiento a favor es de 0,02 anchos de campana o menos, y el costo típico es de 0,04 a 0,15. La excepción son grupos chicos. No importan ni la compra neta dentro de la mordida, ni si se hizo en un solo paso, ni su edad, ni su hondura.

## De a dos y con el estado del día
Se eligen los 30 mejores en una mitad de los meses y se miden en la otra:

| | t afuera, mordidas | p | t afuera, sanas | p |
|---|---|---|---|---|
| 1 o 2 horas, al verla | −0,3 | 0,74 | −0,1 | 0,50 |
| 1 hora, al tocarla | −0,3 | 0,69 | −0,8 | 0,80 |
| Hasta 16:55, al verla | +2,4 | 0,07 | +0,4 | 0,37 |
| Hasta 16:55, al tocarla | +2,2 | 0,08 | +0,6 | 0,36 |

El pronóstico con todo junto hasta el cierre gana en las mordidas (+0,22 neto en el cuarto más fuerte, t 1,4 por día) y **más todavía en las sanas** (+0,29): no lo trae la mordida.

Casi todo lo elegido son versiones de «ir contra lo de ayer». Se pudo probar en velas M1, sin ticks, en índices desde las 03:00:

| Época | Días | Bruto en rangos | t |
|---|---|---|---|
| Año de los ticks | 140 | +0,096 | 2,3 |
| 2020 a junio de 2025 | 786 | +0,003 | 0,1 |
| Antes de 2020 | 1.925 | −0,007 | −0,6 |

Fue ese año. No es una regla.

## Error propio, corregido
La primera corrida daba p 0,003 hasta el cierre. El azar corría filas, y con 70 casos por día eso mezcla compras y ventas del mismo día (K79). Bien sorteado, p 0,07. `barrido` ahora obliga a declarar el día. Al rehacer lo afectado, el contexto de NOCHE_ARRIBA dejó de pasar (p 0,010 a 0,070).

## Qué se saca
- La mordida dice cómo se armó la campana, no adónde va el precio. No buscarle más filtros de dirección.
- Un año de ticks son 130 días: lo que asome ahí se busca primero en los años de velas M1.

Sigue: nada con la mordida como señal de dirección. Queda la decisión sobre la regla del oro.
