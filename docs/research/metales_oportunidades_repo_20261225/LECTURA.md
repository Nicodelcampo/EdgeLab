# Metales: huecos que el repo dejó sin medir

Estado: EXPLORACION, sólo días DESC.
Escrito el 2026-12-25 antes de medir.

## Datos y reparto
- **Elegir:** GC, SI y HG de `data/m1nt8`, años PARES (2008 a 2026; HG desde 2012).
- **Probar, una sola vez:** los mismos en años IMPARES, y platino y paladio de OANDA (2005 a 2026) donde la regla se pueda escribir igual. Los impares de futuros están limpios para estas reglas, no para la de la reapertura.
- Unidad: ATR = rango medio de las 20 sesiones previas. t agrupado por día (los tres metales juntos cuentan una vez).
- Costo de MGC, SIL y MHG: comisión y deslizamiento del repo, más medio spread de la hora de entrada y medio de la de salida. Platino y paladio no tienen costo medido: se muestran en bruto.
- Señales y promedios usan sólo sesiones DESC ya cerradas; «ayer» exige una sesión a 4 días o menos. Por eso no se puede medir acá una tendencia larga (55 días): los meses DESC están salteados.

## Lista cerrada (116 variantes, los tres metales juntos)
| Familia | Mecanismo | Variantes |
|---|---|---|
| A. Ruptura de la apertura COMEX con contexto (la regla viva de NQ) | a las 08:20 entra la mesa de EE. UU.; con ayer de ida y vuelta, miedo quieto y noche a favor la ruptura sigue | rango 15, 30, 60 min × salida 13:25 o 15:55 × todas o 2 de 3 contextos, stop 0,4 ATR = 12 |
| B. Sobreventa y cierre que cayó (la regla viva de índices) | venta forzada en la liquidación de 13:30, se devuelve | comprar tras IBS bajo o vender tras IBS alto × 0,10 o 0,20 × con o sin tramo final (12:55 a 13:25) mayor que 0,1 ATR × 18:31 a 08:15 o 08:21 a 13:25 = 16 |
| C. Comprado de noche con condición | demanda física de Asia y venta de la mañana de Londres | entrada 18:31 o 20:01 × salida 03:00 o 08:15 × siempre, ayer cayó más de 0,5 ATR, 10 sesiones en alza, VIX subió más de 5 %, dólar cayó = 20 |
| D. Golpe de ayer en otro mercado | ES, euro, bono a 10 años o VIX se movieron más de 1,5 desvíos; los metales ajustan tarde | 4 × 18:31 a 08:15 o 08:21 a 13:25 × seguir o ir contra = 16 |
| E. Apertura de Shanghái, 21:00 | la primera media hora china manda | movimiento de 21:00 a 21:30 mayor que 0,1 o 0,2 ATR, seguir hasta 02:00 o 08:15 = 4 |
| F. Calendario | flujos de fin de mes, vencimiento de opciones COMEX (cuarto hábil antes de fin de mes), viernes | últimos 2 hábiles, primeros 3, vencimiento, día siguiente, viernes, lunes × 18:31 a 15:55 o 08:21 a 13:25 × compra o venta = 24 |
| G. Swing corto | reversión de varios días | IBS menor que 0,2; tres caídas; 10 sesiones en alza y ayer cayó, comprar × 1, 3 o 5 sesiones, más la misma con venta simétrica en IBS mayor que 0,8 (3) = 12 |
| H. Razón oro/plata y oro/cobre | el que quedó atrás alcanza, o sigue | diferencia de 10 sesiones mayor que 1,5 desvíos × 2 pares × converger o seguir × 1, 3 o 5 sesiones = 12 |

## Cómo se decide
1. En los pares se nomina, como mucho una por familia, la de mayor t neto si es 1,5 o más, y su neto le gana al placebo.
2. Se congela y se abre la prueba una vez. Vara de pista: neto positivo en los dos lados, ganarle al placebo en los dos, no depender de 10 días ni de un metal, aguantar un minuto tarde.
3. Placebo: la misma ventana y el mismo lado en días al azar, la misma cantidad. La mejor de 116 al azar se informa siempre.
4. Todo se muestra también sin 2025 y 2026.

## Segunda vuelta (escrita después de ver los pares y antes de abrir los impares)
Con el costo de cada año **no se nominó nada**: la mejor de 116 da t neto 1,48 y al azar la mejor da 1,43 de mediana. Pero el costo está fijo en ticks y el ATR no: en oro la ida y vuelta de día baja de 0,055 ATR en 2018 a 0,021 en 2024 y 0,005 en 2026. Se vuelven a ordenar las mismas 116 con el **costo de hoy**: la mediana de 2024 a 2026 en ATR, por metal y ventana, aplicada a todos los años. Es otra mirada (232 en total) y responde a otra pregunta: si el efecto existe, ¿lo paga el mercado actual?
- Se nominan como máximo 3, una por familia, con t neto a costo de hoy de 1,5 o más y placebo p menor que 0,05.
- Se abren los impares una sola vez, con el costo de cada año y con el de hoy. Platino y paladio, en bruto.

## Congelado antes de abrir los impares
- **Nominada, la única que cumple:** `H|GC/SI|sigue|5`. Si la suma de 10 sesiones de oro menos plata (en ATR) pasa 1,5 desvíos de las 60 previas, comprar el que viene ganando y vender el otro, un ATR cada uno, de 18:31 a 15:55 de la quinta sesión. Como las posiciones se superponen, el t que manda es el agrupado por mes. En metales no usados: platino contra oro, paladio contra oro y platino contra paladio, en bruto.
- **Pregunta de conocimiento, no nominada (neto t 1,0):** si los 3 contextos del ORB de NQ separan rupturas buenas de malas también en metales: `A|orb30|15:55`, bruto con 2 o más contextos menos bruto con 0 o 1. En metales no usados: platino y paladio, todos los años.

## Corrección y tercera lectura (escrita antes de abrirla)
- **Error propio:** el movimiento de cada sesión exigía una vela entre 18:00 y 18:59. Falta en cerca del 3 % de los días y cada hueco anulaba la suma de 10 sesiones y la vara de 60: se perdía más de la mitad de las señales de razón. Corregido en `base.py` (primera vela de la sesión) y repetido todo.
- Con el panel corregido `H|GC/SI|sigue|5` ya no cumple la vara en pares. La única que cumple es `H|GC/HG|converge|5` (pares: t 1,80 a costo de hoy, placebo p 0,01). Sus años impares siguen sin abrir: se leen una vez, misma vara, con un minuto tarde y calendario corrido.

## Cuarta y última lectura (escrita antes de abrirla)
Oro/cobre no pasó en impares. En los pares, `G|tres|3` (comprar tras tres caídas) pierde bruto 0,39 ATR, t −4,45: la lista no tenía el lado contrario. Se agrega el espejo, elegido por ese signo: **después de tres sesiones seguidas en baja, vender de 18:31 a 15:55 de la tercera sesión siguiente** (ibs, tres y alza espejados: 9 variantes más; total 125 por 2 costos = 250 miradas). En pares se miran sus vecinas (dos y cuatro caídas; 1, 2, 3 y 5 sesiones). Prueba, una vez y sólo con tres caídas y 3 sesiones: GC, SI y HG en impares; platino y paladio en todos los años; oro, plata y cobre de OANDA anteriores a la muestra de futuros. Placebo: vender en días al azar. t agrupado por mes, porque se superponen.

**Aclaración antes de abrir la prueba:** al programar las vecinas el signo salió invertido y se midió por accidente «vender tras tres SUBIDAS» en pares (12 vecinas; tres subidas y 3 sesiones: neto +0,19, t por mes 2,3). Se cuenta (12 más). Se leen entonces las dos en la prueba, con la misma vara: vender tras tres caídas y vender tras tres subidas, 3 sesiones.
