# Acciones «en juego», intradía: lectura previa y lista cerrada (2026-12-25)
Estado: EXPLORACION, sólo días DESC.
Escrito ANTES de medir retornos. Carril EXPLORAR, sólo días DESC.

## Qué dice lo leído
| Trabajo | Qué dice | Qué me llevo |
|---|---|---|
| Zarattini, Barbon y Aziz 2024 (SSRN 4729284, leído) | ORB de 5 min en las 20 con más volumen relativo, stop 10 % del ATR: Sharpe 2,81 (2016-2023) con comisión y SIN deslizamiento; 30 min da mucho menos | el stop es tan corto que el costo manda |
| Repetición con ticks (github OMV0601/ORB, RESULTS.md) | 2016-23: +0,16 R a 0 pb y −0,23 R a 5 pb; 2024-26: 0,00 R aun sin costo | mi esperanza previa para la familia 1 es «no» |
| QuantConnect 18444 | Sharpe 2,4, sólo 2016 y sin costo declarado | no prueba nada fuera de 2016 |
| Blog Tradoki | 4 centavos de ida y vuelta borran los 0,08 R medios | mostrar curva neto contra costo |
| Heston, Korajczyk y Sadka 2010 (arXiv 1005.3535, leído) | misma media hora del día previo: 3 pb brutos por media hora (11 en la primera, 8 en la última) | sirve para elegir hora, no paga el spread |
| Baltussen, Da y Soebhag 2024 (resumen); Vidovich y Zerjal 2026 (leído en parte) | las que cayeron rebotan en la última media hora: 3 a 4 pb brutos por día; desde 2020, 1,7 pb | sólo podría pagar en extremos |
| Berkman y otros 2012 (resumen) | sube de noche y cae de día, más con atención minorista: 20 a 40 pb | familia 7: contra el salto alcista muy mirado |

En el repo: ORB en índices (`F-ORB5-BRUTO-ESTABLE`, NO_REPETIR), saltos en índices (`F-GAP-Y-RUPTURA-PREVIO-M1`, NO_REPETIR). En acciones sueltas no hay nada medido.

## Universo de cada día (con datos hasta ayer)
Cierre de ayer > 5 USD, ATR de 14 días > 0,50 USD, volumen medio de 14 días > 30 M USD, sin ETF ni símbolos de prueba, sin día de división. Los 14 días previos deben ser DESC y contiguos; si no, no hay operación. Días con menos de 385 minutos en SPY: afuera (incluye medias ruedas y huecos del proveedor).

## Datos para ELEGIR y para PROBAR (por bloques de meses; se fijó antes de medir; ver `extraer.py`)
- Elegir: 2010-07/09, 2010-11/2011-04, 2012-05/07, 2013-06/10, 2014-05/06, 2014-09/2015-02, 2016-05/06, 2017-04/08, 2018-06/08, 2019-06/07, 2019-10/11, 2020-08/10, 2021-05/06, 2022-01/03, 2023-07/10, 2024-10/12, 2025-06/08.
- Reservados (tanda 3, una sola lectura): 2011-06/08, 2012-11/12, 2013-12/2014-01, 2015-04/07, 2016-08/10, 2017-12/2018-01, 2019-02/04, 2020-05/06, 2021-08/09, 2022-05/07, 2023-12/2024-02, 2025-02/04, 2026-02/03.
- Los meses DESC sueltos no se bajan: con 14 días previos dejan 4 a 7 días útiles.

## Ejecución supuesta
Señal con la apertura del minuto t; se entra en la apertura del minuto t+1 (y se repite en t+2). Salida en el último cierre (15:59) o en la apertura del minuto dicho. Stops: peor orden dentro de la vela. Costo en pb por operación completa: 0, 5, 10, 20, 30.

## Lista CERRADA de familias
1. ORB 5/15/30 min en las 20 de más volumen relativo; stops 10 %, 25 %, 50 % y 100 % del ATR; volumen relativo ≥ 1 y ≥ 3.
2. Salto nocturno (en ATR): seguir o ir en contra, según volumen de apertura alto o bajo; entrada 09:31, 09:36, 10:01; salida 12:00 y 15:59.
3. Primera hora extrema: reversión sin volumen anormal, y su contraria con volumen.
4. Misma media hora de ayer y de 14 días (Heston): las 13 medias horas.
5. Último tramo: extremos del día a las 15:00 y 15:30, reversión, según volumen.
6. En juego que ya se definió: seguir la dirección desde la apertura a las 10:00, 10:30, 11:00, 12:00, 13:00 en las de más volumen relativo, sin stop corto.
7. Salto alcista con mucha atención antes de abrir (volumen previo a la apertura): vender en contra.
8. Día siguiente: extremos de ayer, seguir o ir en contra desde 09:31.
Cada una se mide sola y neutral al mercado (contra la media del universo en la misma ventana).

## Placebo y cuenta
Mismo día y misma hora con acciones del mismo universo elegidas al azar, igual cantidad y lado. El error estándar se agrupa por día. Se informa el total de variantes y la mejor de otras tantas señales al azar.

## Segunda ronda (congelado el 2026-12-25 antes de abrir los meses nuevos; datos ya vistos: `R2_T1_LIQUIDEZ.csv`, `R2_T3_VISTOS.csv`)
**Mecanismo:** noticia grande en una acción seguida por muchos; el que no puede salir en 5 minutos sigue vendiendo todo el día. En lo ya visto,
en líquidas sólo aparece en los cortos: los largos de más de 100 M USD no dan nada.
- **R1:** volumen medio de 14 días ≥ 100 M USD y volumen relativo de 5 min ≥ 4, primera vela de 5 min roja; corto al romper el mínimo de esos 5 min,
  stop 1 ATR (peor orden), salida 15:59. En lo visto: bruto 19 pb, costo 6, neto 13 (t 2,0); un minuto tarde, neto 3,5.
- **R2:** mismas acciones; corto 09:36 si a las 09:35 está más de 0,25 ATR bajo la apertura; sin stop. En lo visto: neto 5,6 (t 0,6).
- Costo por acción y día en `R2_comun.py` (Roll por acción con piso de 1 centavo, comisión y deslizamiento). Placebo: vender en ese momento
  todas las acciones de ≥ 100 M USD hasta el cierre.
- **Reglas de venta en corto:** la SSR vigente (caída ≥ 10 %, hoy o ayer) se adoptó en 2010 y se aplica acá a TODOS los años. De 2003 a julio de 2007 regía
  la «uptick rule» (y la prueba del bid en Nasdaq): una orden stop de venta en corto no se habría llenado así. Esos años prueban el efecto, no la
  ejecución. Se saca la veda de financieras (2008-09-19 a 2008-10-08).
- **Datos nuevos:** DESC de 2003-01 a 2010-05 y los meses DESC sueltos de 2012 a 2025 (72 meses, `R2_extraer.py`). Una lectura.
- **Pasa** con neto > 0 a costo por acción, exceso con t ≥ 2 por día y mismo signo en 2 de 3 tramos (2003-06, 2007-10, 2012-25). Con ~500 días con
  señal la potencia es baja: ~40 % si el efecto es como en lo visto, ~15 % si es la mitad.
- Extra ETF: se elige en los bloques de «elegir» y se prueba en los «reservados» de la primera ronda, donde los ETF no se miraron.
