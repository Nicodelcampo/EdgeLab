# Zona LuxImb y valle entre dos campanas de volumen: no paga el costo

Estado: EXPLORACIÓN cerrada el 2026-12-26. Sólo DESC; REP y HOLDOUT sin mirar. Regla y límites en `DISENO.md`.

**Resultado: la idea no deja ventaja.** En los 16 mercados el bruto ronda cero y el costo es de 0,05 a 0,17 R según el stop. Refutada según el criterio fijado antes de medir (bruto menor que el costo).

## Qué se miró
- 16 futuros, velas de 1 minuto con volumen real, desde 2006 o desde que hay datos. Tres entradas: límite en el valle (A), toque de la campana lejana y ruptura de la cercana (B1 y B2), y densidad de velas (C). Cinco stops y diez objetivos.
- **Variantes: 4.320 por mercado y por tamaño de vela (1, 5 y 15 minutos).** Quedaron 113.820 casos con 30 operaciones o más; 11 % neto positivo. Además, 396 cortes por rasgos y 48 selectores.

## Resultado por entrada (velas de 1 minuto, 16 mercados juntos, stop 1 `D`, objetivo la zona)
| Entrada | Operaciones | Bruto R | Costo R | Neto R | Mercados que ganan |
|---|---|---|---|---|---|
| A, valle | 80.456 | −0,024 | 0,059 | −0,083 | 0 de 16 |
| B1, toca el área lejana y rompe | 48.933 | −0,012 | 0,060 | −0,072 | 0 de 16 |
| B2, toca el POC lejano y rompe | 33.348 | −0,014 | 0,060 | −0,074 | 0 de 16 |
| C, densidad | 17.869 | 0,000 | 0,064 | −0,063 | 1 de 16 |

## ¿La ventaja estaba en otro lado? (segunda vuelta, pedida por Nico)
Nada de esto usa las zonas falsas para decidir.
- **Deriva pura, sin stop ni objetivo:** lo mejor es B2 en velas de 5 minutos, +0,70 costos a las dos horas (t 2,0). No llega a pagar un costo.
- **Velas más grandes:** el costo pesa menos (0,05 R con stop 1 `D`), pero el neto sigue abajo de cero en A, B1 y C. B2 en 15 minutos sin objetivo da +0,007 R, y la zona falsa +0,004.
- **Selector con todos los rasgos de las notas, juzgado en años que no usó:** de 48 casos ninguno llega a t 2. El mejor (C en 15 minutos) da +0,126 R con t 1,0 y gana en 9 de 16 mercados.
- **Rasgos sueltos:** 12 de 396 cortes con neto positivo y ninguno con t de 2. Lo mejor es la densidad con pierna grande contra el costo: +0,069 R, t 1,1.

## Tocó la zona o se quedó cerca
Tocarla sin atravesarla sale algo mejor en B y en C sin objetivo (−0,003 y −0,002 R contra −0,050 y −0,053), pero apenas empata.

## Lo que más se acercó
Russell en velas de 5 minutos, B2, `N` 240, r 0,25, objetivo a mitad de camino: +0,056 R neto, t 3,0, 3,4 operaciones por mes, 8 de 10 años a favor. **No pasa:** la misma regla pierde en los otros 13 mercados con casos, no llega a 4 por mes y sale de 113.820 casos. El t más alto de las zonas reales (5,6) es menor que el de las falsas (6,0).

## Controles
- 1.780 operaciones de A y B y 3.291 decisiones de C, en seis mercados y en velas de 1, 5 y 15 minutos, rehechas con otro código: todas iguales (`probar.py`).
- Borrar el futuro no cambia lo decidido.
- En velas de signo sorteado, sin ventaja posible, B y C quedan cerca de cero. A da de −0,02 a −0,05 R, porque el llenado exigido es exigente (el límite tiene que ser pasado por un tick). Aun devolviéndole esos 0,05 R, A no llega a pagar 0,06 de costo.
- **Ticks reales** (`TICKS.jsonl`; 6 mercados, meses DESC desde agosto de 2025): el perfil armado con velas coincide en si hay dos campanas entre 81 y 96 % de las veces, y el valle queda a menos del 5 % del alto en 70 a 86 %. La entrada A rehecha tick por tick da lo mismo que el motor (correlación 0,995 o más). **Con el valle verdadero tampoco gana:** −0,04 R bruto en NQ, YM, GC y RTY. ZB tuvo 3 operaciones: no dice nada.
- No se usaron los ticks de Dukascopy: su volumen no es real y las velas de futuros ya lo tienen.

## Límites
- La densidad se midió como velas dividido distancia; la nota decía «cantidad de velas x distancia». Si era otra cuenta, C hay que repetirla.
- Las B y la C no se rehicieron con ticks; entran a mercado en la apertura, donde el orden dentro de la vela pesa poco.
- En GC se descartó el 14 % de las ventanas porque ticks y velas no tenían el mismo precio.
- Muchas operaciones se pisan entre sí; el t agrupa por día.

## Qué no repetir
Perfil de volumen dentro de la pierna hacia una zona LuxImb, con salida intradía, en cualquiera de las tres entradas. Factor `F-LUX-CAMPANAS-NO`.
