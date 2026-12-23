# Matriz, capas de precio y de relaciones: búsqueda masiva de ideas

Estado: EXPLORACION (sólo DESC A5 desde 2008; no confirma nada). Pedido de Nico, 2026-12-22: volumen y diversidad de ideas y combinaciones, y seguir mejorando la matriz.

38 series en barras de 15 minutos (16 futuros y 22 de Dukascopy), todo plano en el día, con costo real. Siempre se elige en unos años y se mide en otros (pares, impares, y antes o después de 2021), contra los mismos estados corridos en el calendario.

## Qué se miró
| Tanda | Casillas por corte | Lo mejor, en los años que no eligieron |
|---|---:|---|
| Un mercado × regla × hasta 2 estados del día previo | ~3,5 M | neto −0,005 a −0,026 ATR; control −0,013 a −0,025 |
| Canasta de la clase × los mismos estados | 1,39 M | de −0,08 (bonos) a +0,003 (un corte de metales); parecido al control, a veces algo mejor y a veces peor |
| Canasta × estado conocido al entrar (propio y de otros 5 mercados) | 0,41 M | 23 de 24 cortes negativos; el restante +0,001 |
| Fuerza relativa entre mercados de la clase | 9.264 | neto −0,04 a −0,05 ATR, igual al control; ninguna pasa las dos mitades |
| Canasta de la mejor ruptura de cada mercado | 9 | Sharpe 1,6–2,6 en la elección, −0,4 a −1,5 en la medición |

Las casillas se superponen mucho: no son pruebas independientes.

## Qué queda en pie
- **La ruptura existe, pero no paga el costo.** El precio sigue al romper un rango en casi todos los mercados: bruto +0,008 ATR de media contra 0,035 de costo. Petróleo y gas a la mañana (+0,026; t 3,7), euro a las 04:00 (+0,025; t 5) y los índices desde las 09:30 son lo más firme. Neto, petróleo +0,007 (t 1,0) y euro ≈ 0 en futuros y +0,010 (t 1,5) en Dukascopy.
- Filtrar días con costo chico o alargar la salida no lo arregla.
- **El DAX es el único mercado donde el bruto esperado supera al costo** (+0,017 contra 0,013), pero la diferencia (0,004) es menor que su error (0,005). No es una ventaja probada.
- **Estrategias de SQX:** las 153 reales con datos suficientes rinden como sus 925 controles (t > 1 en las dos mitades: 1,3 % contra 1,7 %).
- **Combinar patas guardadas:** carteras de 6 patas poco parecidas elegidas en unos años dan Sharpe 1,0–1,3 en los otros; patas al azar de las mismas campañas, 0,0–0,7. No supera a T+R+Z (2,39, medido en DESC) y varias duermen con posición o ya fallaron en REP, así que no sirven para props. Además muchas de esas reglas se habían elegido mirando todo DESC: el número está inflado.

## Lectura
Con reglas de precio de 15 minutos, mirar más casillas no va a dar la pata que falta: lo que se repite es más chico que el costo. Lo que puede cambiarlo es recorrido por operación (más movimiento con el mismo costo), entrada pasiva que ahorre parte del costo, o una causa que no esté en el precio.

## Límites
- La salida por stop de la barra de entrada se juzga sólo por su cierre: las rupturas salen algo optimistas.
- La búsqueda detecta mal efectos raros: exige 2 a 3 operaciones por mes y resolución de 15 minutos. No descarta patrones de minutos ni de flujo.
- El examen de la capa se hace con los mismos años que ya se miraron; las casillas vecinas comparten operaciones.
- El peso de Dukascopy usa 1,25 veces el spread propio más 0,6 puntos básicos.

Código: `barras.py` y `base.py` arman los datos; `examen.py`, `clases2.py`, `vivo.py`, `cruzado.py` y `canasta.py` son las tandas; `costo.py` y `carteras.py`, los seguimientos; `exportar.py` escribe `PRECIO.csv`, que lee `python -m edgelab matriz`.
