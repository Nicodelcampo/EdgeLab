# Lectura previa: ¿la ejecución sube el neto de lo que ya tiene bruto?

Estado: EXPLORACION, sólo días DESC.
Escrito el 2026-12-25 antes de medir. Señales congeladas; sólo cambia cómo se entra, cómo se sale y con qué contrato.

## Qué ya estaba dicho
- `F-LIMITE-RESPALDO-SELECCION-ADVERSA` (NO_REPETIR): límites a 0,15-0,25 ATR en cuatro señales diarias empeoran; las no llenadas eran las mejores (+0,65 a +1,05 R). No se repiten esas distancias.
- `orb_rentable_20261224`: 12 entradas con límite en el ORB (retroceso al rango, a mitad de camino) empeoran. Acá sólo se prueba el límite pasivo pegado al precio de la señal.
- `F-IBS-RETROCESO-FILL-REAL`: con relleno «atraviesa» se pierden 9 de 631; el límite sirve si la señal es de reversión.
- `metales_reapertura_maximizar_20261225`: el límite en metales mejoró algo, con el rango medio mal calculado y si abría pasado llenaba al precio de apertura. Se rehace.
- `F-SPREAD-HORA-NO-PALANCA`: en índices la hora no baja el costo.

## Pronóstico
El límite pegado ayuda en señales de reversión (metales) y daña en rupturas (ORB, V), porque lo que no vuelve es lo que gana. Yen y subasta: gana medio spread y pierde parte del movimiento.

## Relleno
- Se llena si el máximo o mínimo de una vela posterior al aviso pasa el nivel por al menos un tick. Precio de llenado = el nivel, nunca mejor. No llenada = operación perdida, neto cero.
- Pesimista: pasar 2 ticks y perder al azar (semilla 7) la mitad de las llenadas que terminan ganando.
- Velas m1 de NT8: última operación, no compra y venta. Un límite puede haberse pasado sólo por el rebote entre puntas; el tick extra lo cubre en parte. Yen: sólo hay aperturas de minuto de HistData (precio de compra), así que se exige que una apertura pase el nivel.
- Costo a mercado por pata: medio spread de esa hora + 1 tick + media comisión. Pata límite: sólo media comisión.

## Pistas y variantes (base a mercado, un micro; no más de 6 por pista)
| | Metales 0,2 y 0,3 ATR (GC, SI, HG) | ORB NQ con contexto | V con contexto (NQ, ES) | Yen tras el fix | Subasta 10:30 Londres, oro |
|---|---|---|---|---|---|
| Base | cruza ±k desde 18:05 entre 18:06 y 20:00; a mercado al minuto siguiente; sale 02:00 | apertura siguiente al cierre de 5 min; stop 0,4 ATR; VWAP o 15:55 | operaciones guardadas | 09:55 Tokio a 02:00 NY, 6J | vender 10:25, comprar 10:31 |
| 1 (a) | límite puesto a las 18:05 en ±k | límite en el precio de la señal, 5 min | ídem, 5 min | límite al precio de 09:55, 10 min | límite al precio de 10:25, 3 min |
| 2 (a) | ídem en ±(k+0,05) | 0,02 ATR mejor, 15 min | 0,02 ATR mejor, 15 min | 0,02 ATR mejor, 30 min | puesto a las 10:15 al precio de 10:15, hasta 10:25 |
| 3 (b) | la 1 y salida: límite desde 01:30 al precio de 01:30; si no, 02:00 a mercado | a mercado; salidas de 15:55 con límite desde 15:45 | a mercado; salida con límite 5 min y después a mercado | la 1 y salida límite desde 01:30 | la 2 y salida límite al precio de 10:31, 10 min y después a mercado |
| 4 (b/c) | la 1 y salida 03:00 | contrato grande | contrato grande | salida límite sola | contrato grande |
| 5 (c) | la 1 con contrato grande | la 1 con contrato grande | la 1 con contrato grande | contado (spread medido de Dukascopy) | la 2 con contrato grande |
| 6 (d) | la 1 y saltear | base y saltear | base y saltear | base y saltear | base y saltear |

Son 6 × 6 = 36 variantes (metales cuenta como dos pistas), más las bases.
- Saltear: no se opera si el costo previsto dividido por el rango medio previo (sólo sesiones anteriores, por tramo) supera el bruto medio de la regla en años impares. Es el corte que maximiza el total si el bruto no depende del costo.
- El spread nocturno de GC no está medido: se usa el de MGC por hora × 3,43/2,72 (la relación canónica). MJY no tiene costo medido y no se usa. No hay costo medido de ETF ni CFD de metales: no se prueban.

## Elección y vara
- Se elige en años impares la variante con mayor neto **por señal** (las no llenadas y salteadas cuentan cero), en ATR. Se mira una vez en años pares.
- Sirve si en pares le gana a la base por señal, con t de la diferencia por día mayor a 1,5, y si el neto en pares es positivo. La versión pesimista se informa aparte.
- Control: la misma ejecución en días o ventanas sin señal (metales 20:00-22:00; ORB y V con 0 o 1 contexto; yen días sin pago; subasta una hora antes). Si la mejora es igual, es sólo costo ahorrado y no información.
- La elegida se repite con un minuto de atraso, a costo doble y a precio de hoy. Valor para planear: la mitad de lo medido.
- El rango medio se corta en cada hueco entre tramos. El de ORB y V viene de `orb_senal_20261224`, que usa sesiones seguidas.
