# ¿Se devuelve el golpe en otras horas flacas y otros mercados? Casi nada paga

Estado: EXPLORACION, sólo días DESC. REP y HOLDOUT sin leer. 2026-12-25.
Unidad: ATR (rango medio de 20 sesiones). Agrupado por día. Entrada a mercado un minuto después, con el spread medido a esa hora.

## Respuesta
1. **No hay con qué sumar frecuencia a la regla de metales.** Ninguna de las dos reglas nominadas pasa la vara.
2. **El mecanismo existe a medias.** La devolución en bruto es mayor en horas flacas, pero queda por debajo o al ras del costo, y el volumen que acompaña al golpe ordena al revés de lo que pide la teoría.
3. **Hay un error de cálculo que también toca a la regla de metales** (abajo). Corregido, su neto baja de +0,028 a +0,023 y su t de 2,2 a 1,6; en años pares queda en +0,006.

## Las dos reglas (impares eligen, pares prueban una vez)
N1: golpe de 0,5 ATR en 90 minutos, en cualquier hora con volumen esperado menor a 0,4 del promedio, 13 mercados. N2: índices, golpe de 0,2 ATR de 23:00 a 01:30. Las dos salen cuando vuelve el volumen (en N2, casi siempre 09:30).

| Corte | Días | Bruto | t | Neto | t | Sin 10 mejores días |
|---|---|---|---|---|---|---|
| N1 sin metales, impares | 334 | +0,079 | 3,6 | +0,034 | 1,5 | -0,003 |
| **N1 sin metales, pares** | 387 | +0,047 | 2,1 | **+0,009** | 0,4 | -0,024 |
| **N1 en mercados nuevos** (Brent, 5 divisas; costo supuesto) | 174 | **-0,020** | -0,6 | -0,076 | -2,1 | -0,124 |
| Placebo de N1, hora cargada, pares | 1.414 | +0,018 | 5,2 | -0,024 | -6,9 | |
| N2, impares, como se eligió | 179 | +0,098 | 3,3 | +0,052 | 1,7 | -0,002 |
| N2, pares, como se eligió | 228 | +0,073 | 2,6 | +0,041 | 1,4 | -0,002 |
| N2, impares, rango corregido | 140 | +0,080 | 2,4 | +0,030 | 0,9 | -0,035 |
| **N2, pares, rango corregido** | 169 | +0,029 | 1,1 | **-0,003** | -0,1 | -0,044 |
| Placebo de N2, 09:35, pares | 1.400 | +0,009 | 0,8 | -0,028 | -2,7 | |

**N1 no aguanta:** neto cero en pares y bruto negativo en mercados nuevos. El azúcar no dio ninguna señal.
**N2 tampoco:** parecía pasar, pero la ventaja estaba en las sesiones con el rango mal calculado.

## El error
Los días DESC vienen en tramos separados por meses. «Las 20 sesiones previas» cruzaban el hueco y usaban el rango de otra época. En N2, las operaciones con 20 sesiones previas seguidas daban +0,014 (t 0,6); el resto, +0,083 (t 2,5). En vivo ese segundo grupo no existe.
`metales_reapertura_afuera_20261225/probar.py` y `futuros_flujos_hora_fija_20261225/flujos.py` calculan el rango del mismo modo. Efecto en la regla base (oro, plata y cobre, 0,2 ATR):

| Regla base de metales | Días | Neto antes | t | Días | Neto corregido | t |
|---|---|---|---|---|---|---|
| Todos | 723 | +0,028 | 2,2 | 530 | +0,023 | 1,6 |
| Pares | | sin medir | | 270 | +0,006 | 0,4 |
| Desde 2019 | 278 | +0,057 | 2,4 | 173 | +0,050 | 2,0 |

Platino y paladio no se rehicieron.

## ¿Ordena el volumen?
Bruto por hora esperada, golpe de 0,5 ATR, sin metales, salida 3 horas después (rango viejo):

| Volumen esperado contra el promedio | <0,15 | 0,15-0,4 | 0,4-1 | 1-2 | >2 |
|---|---|---|---|---|---|
| Impares | +0,109 | +0,095 | +0,036 | +0,027 | +0,018 |
| Pares | +0,089 | +0,036 | +0,050 | +0,030 | +0,017 |

- La hora ordena en promedio, pero la pendiente sólo es clara en impares (t -2,4); en pares cambia de signo (t +0,7). Con golpes de 0,2 ATR no hay relación (t -1,1 y -1,2).
- **El acompañamiento va al revés:** el golpe con mucho volumen devuelve +0,026 y +0,030; con poco, -0,005 y -0,018. No es «un golpe sin nadie detrás».

## Cerradas en una línea (impares, neto)
- Mediodía: negativo en promedio en las cinco clases; la mejor, euro y libra con 0,5 ATR, +0,056 con t 1,4 y 51 días.
- Después del cierre: bonos devuelven en bruto (t hasta 5,2), pero son 0,6 a 1,5 ticks, compatible con el rebote entre compra y venta: neto -0,04 a -0,07. Petróleo con 0,5 ATR: 15 casos.
- Domingo: sólo metales, que es la regla base. Feriados: nada.
- Reapertura fuera de metales: nada pasa el filtro.

## Relación con lo ya cerrado
N2 toca la misma noche de índices que `F-ASIA-NQ-NOCHE-MOVIDA`, `F-DERIVA-APERTURA-EUROPEA-APAGADA` y la noche tras cierre vendedor. La señal es otra (golpe de 23:00 a 01:30, no el día previo), pero llega al mismo lugar. Además sólo ganaban las compras (+0,090; ventas -0,006): se parece más a la deriva nocturna de los índices que a una reversión. Con salida 03:30, cuando abre Londres, el neto es -0,014.

## Cuenta y correlación (N2 con el rango viejo, o sea favorable)
Con 1 MES: +21 USD por operación desde 2019 (desvío 191), 2,4 por mes, peor caída -1.162. Correlación con ORB -0,06 y con metales -0,07. En Lucid Flex 50K, neto a 12 meses a mitad de ventaja: T+R+Z 988; con MES 772; con MES y MNQ 264. **No suma.**

## Costos: dato útil
SIL y MHG **sí** están medidos de noche (`spread_no_equity_20261217/RESULTADO_LOTE2.json`), en ticks: SIL 3,55 / 2,35 / 1,95 y MHG 3,81 / 1,97 / 2,34 a las 18, 19 y 02 NY.

## Cuántas se miraron
274 filas por franja, 96 de la regla general, 24 de la tabla del mecanismo y 4 en pares; dos reglas en la prueba; 22 vecinas y placebos y 12 cortes de N2 después. La mejor de N con el lado al azar da t neto 1,2 de mediana y 2,1 en el 5 % más alto: el 1,7 de N2 al elegir no se distinguía del azar.

## En contra de este trabajo
- Las tablas T1 a T9 usan el rango viejo. La elección no se rehízo con el corregido: se cortó antes de terminar. Una franja descartada podría cambiar, aunque el sesgo visto en N2 y metales era a favor.
- N1 corregida no se corrió entera; en pares, sólo con sesiones seguidas, da +0,019 (t 0,6).
- El spread es de 2025-26 y carga de más al pasado. El de los mercados nuevos es supuesto.

## Qué sigue
1. Rehacer con el rango corregido la prueba de platino y paladio y la regla base: decide si la pista de metales sigue viva.
2. Revisar qué otras exploraciones calculan rangos cruzando huecos DESC.
3. No buscar más franjas flacas a mercado.

Reproducir T1 a T9 con `RANGO_VIEJO=1`: `elegir.py`, `mecanismo.py`, `prueba.py`, `remate.py`, `bajar.py`, `afuera.py`, `cuentas.py`, `controles.py`. T10 sin esa variable: `controles2.py`.
