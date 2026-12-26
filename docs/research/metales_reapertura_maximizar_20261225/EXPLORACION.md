# Metales de la reapertura: no se gana más, se arriesga mucho menos

Estado: EXPLORACION, sólo días DESC; REP y HOLDOUT sin leer. 2026-12-25. 167 variantes para elegir, 2 congeladas, una lectura afuera.

> **Corrección del 2026-12-25 (tarde).** El rango medio cruzaba los huecos entre tramos DESC. Rehecho con sesiones seguidas y el spread nocturno medido de SIL y MHG (`regimenes_oro_20261225/CORREGIDO.txt`): V1 queda en neto +0,085 (t 1,9) y a precio de hoy sin 2025-26 en +0,086 (t 1,9). El filtro de la víspera ya no agrega nada: 0,3 ATR sin filtro da +0,078 (t 2,9) y +0,090 (t 3,2). Las tablas de abajo son las anteriores. Ver `docs/incidents/RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md`.

## Respuesta
**Ninguna de las 167 variantes sube con claridad la ganancia por mes. Lo que mejora es la calidad: operar sólo golpes de 0,3 ATR después de un día agitado (V1) gana lo mismo que la base con la cuarta parte de las operaciones y menos de un tercio de la caída.** En datos que no la eligieron el resultado es mixto: en platino y paladio pasa (t 2,6); en oro, plata y cobre viejos sale al revés, con sólo 26 operaciones. Por la vara escrita antes, que pedía las dos cosas, **V1 no pasa: queda como candidata para papel, no como reemplazo confirmado.**

**V1:** referencia 18:05 NY; si entre 18:06 y 20:00 el precio atraviesa 0,3 ATR **y la sesión previa tuvo un rango de al menos 1 ATR**, entrar en contra al minuto siguiente; salir 02:00; sin stop.

## En futuros (donde se eligió, así que está inflado)
ATR por noche, con el spread medido por hora. Meses DESC: 129.

| | Ops (por mes) | Bruto | Neto | t | Costo x1,5 | Costo doble | 1 min tarde | Sin 10 mejores | Años + | Caída |
|---|---|---|---|---|---|---|---|---|---|---|
| Base 0,2 | 1.069 (8,3) | +0,075 | +0,030 | 2,3 | +0,008 | −0,015 | +0,030 | +0,014 | 12/19 | 13,8 |
| **V1** | 256 (2,0) | +0,170 | **+0,132** | 3,4 | +0,113 | +0,093 | +0,127 | +0,067 | 16/19 | 3,9 |
| V1 oro / plata / cobre | 119 / 90 / 47 | | +0,157 / +0,243 / +0,124 | 3,1 / 3,5 / 1,5 | | | | | | |
| Base desde 2019 | 449 | | +0,065 | 2,7 | +0,048 | +0,031 | +0,066 | +0,026 | | |
| V1 desde 2019 | 152 (2,9) | | +0,184 | 3,4 | +0,168 | +0,152 | +0,178 | +0,068 | | |

Ganancia: base 0,31 ATR por mes, V1 0,36. Sharpe mensual 0,61 contra 0,87.

## Afuera (OANDA, una lectura; costo supuesto 0,045 ATR, no medido)
| | Ops | Bruto de lo que queda | Bruto de lo que se deja | Diferencia, t | Neta por noche contra la base, t |
|---|---|---|---|---|---|
| **V1, platino y paladio** | 197 | +0,138 (t 4,2) | +0,045 | **+0,093, 2,6** | +0,031, 2,4 |
| V1, oro, plata y cobre viejos | 26 | −0,014 | +0,126 | **−0,141, −1,7** | −0,050, −1,8 |
| V2 (0,25 y el euro no acompaña), platino y paladio | 418 | +0,075 (t 3,7) | +0,048 | +0,027, 1,0 | +0,021, 2,0 |
| V2, viejos | 40 | +0,051 | +0,149 | −0,098, −1,7 | −0,070, −2,7 |
| Placebo V1 a las 12:00, platino y paladio | 541 | +0,035 | +0,045 | −0,010, −0,6 | |

- V1 aguanta en los dos períodos de platino y paladio: +0,099 hasta 2018 y +0,199 desde 2019. La mejora es propia de la reapertura: al mediodía no aparece.
- **Qué parte hace el trabajo** (mirado después, `PARTES.csv`): en platino y paladio el umbral solo sube el bruto de 0,043 a 0,111; la víspera agitada lo lleva a 0,138, contra 0,062 tras un día tranquilo. El umbral es lo más firme.
- V2 no pasa: el filtro del euro no se sostiene.

## Qué se aprendió de cada familia
| Familia | Resultado |
|---|---|
| Umbral | De 0,2 a 0,35 la ganancia por mes es casi pareja (0,26 a 0,36) y el neto por operación sube de 0,04 a 0,11. Con 0,1 y 0,15 el costo se la come |
| Umbral en ruido propio de la franja | Igual o peor que en ATR del día |
| Ventana corta | Más por operación, menos en total. Lo de antes de 18:20 es lo mejor (+0,14) |
| Referencia a las 16:59 | Peor con 0,2; igual con 0,3 |
| Límite que el precio atraviesa | Algo mejor siempre (base +0,043 contra +0,030; V1 +0,143 contra +0,132); la diferencia mensual no es firme (t 1,1) |
| Por partes, esperar el giro | No suman; esperar el retroceso empeora (t −3,2) |
| Salida | De 02:00 a 08:20 da parecido; 22:00 y 00:00 peor. 08:20 gana más por mes, con más varianza |
| Objetivo en la referencia, stops | El objetivo quita más de la mitad de la ganancia: vuelve y sigue de largo. El stop baja la ganancia; el de 0,8 cuesta poco |
| Golpe solo contra acompañado | En futuros, solo +0,048 y acompañado +0,025: va para el lado de la hipótesis, pero a 0,3 casi se empareja (+0,13 y +0,10) |
| Euro acompaña | +0,000 contra +0,059 en la elección; afuera no se repite |
| Volumen | Al revés de lo esperado: con volumen alto devuelve más (+0,059 contra +0,007) |
| Oro contra plata y apartamientos | Pierden: dos costos y el bruto se va. Lo que devuelve es el movimiento común, no el relativo |
| Domingo, noche de la Fed, compras contra ventas | Sin diferencia firme |
| Tamaño por golpe, sin cobre, riesgo por noche | No cambian el resultado |

## Azar
Con el signo de cada noche al azar, la mejor de 110 variantes da t 2,1 en el 5 % de los casos; la observada, 3,9. Pero eso prueba la ventaja, no la mejora: la mejor diferencia contra la base (t 1,1) es menor que la mediana del azar (2,0). Y si la víspera se cambia por 167 filtros al azar del mismo tamaño, el mejor iguala a V1 el 54 % de las veces. **En futuros el filtro solo no prueba nada; su única prueba es platino y paladio.**

## En dólares, desde 2019, un micro, movimiento llevado a precios de julio de 2026 (`USD_2019.csv`)
| V1 | Ops por mes | USD por operación | Desvío por noche | Peor noche (peor momento) | Peor caída | USD por año |
|---|---|---|---|---|---|---|
| MGC | 1,3 | +170 | 359 | −572 (−1.799) | 871 | 2.612 |
| SIL | 0,9 | +804 | 1.537 | −1.536 (−4.629) | 2.145 | 9.103 |
| MHG | 0,6 | +71 | 288 | −436 (−486) | 734 | 543 |
| MGC + MHG | 1,9 | +137 | 404 | −704 (−1.799) | 1.174 | 3.155 |
| Los tres | 2,9 | +356 | 1.329 | −1.584 (−6.224) | 2.606 | 12.259 |

A los precios de cada momento, los tres dan +269 por operación. De los 40.871 USD, 26.403 son de 2026, y sin las 10 mejores noches quedan 5.024. Correlación diaria con ORB +0,05; con T+R+Z −0,03.

## Dónde rinde (`CUENTAS_MITAD_6_SEMILLAS.csv`)
Neto a 12 meses a **mitad** de la ventaja, una cuenta, 1 micro por estrategia; entre paréntesis, chance de perder.

| Lucid Flex | T+R+Z | + V1 MGC | + V1 MGC y MHG | + V1 SIL |
|---|---|---|---|---|
| 50K | 1.086 (0,42) | **1.276 (0,40)** | 1.269 (0,42) | 564 (0,68) |
| 100K | 576 (0,51) | 727 (0,48) | **797 (0,48)** | 607 (0,63) |
| 150K | 210 (0,66) | 371 (0,60) | **417 (0,59)** | 415 (0,67) |

- **V1 con un MGC es la primera versión que suma en la 50K** (+189; la base restaba). V1 sola en una prueba no sirve: opera poco. Si la ventaja fuera cero, resta unos 20 a 40.
- **SIL:** en 50K hace daño. En 100K empata en media y pierde más seguido. Recién en 150K suma en media, sin bajar la chance de perder y sin ganarle a MGC más MHG. Un SIL se movió hasta −4.629 USD en una noche, más que la pérdida máxima de cualquiera de esas cuentas: no conviene en ninguna. No se probó con más micros de T+R+Z.
- **Capital propio, el mejor lugar para la plata:** los tres, un micro de cada uno, son 12.259 USD por año con 10.438 de desvío. Para un desvío de 10 % hacen falta unos 105.000 USD: 12 % por año a ventaja medida, 6 % a la mitad. Sin plata, unos 23.000 USD: 14 % y 7 %.

## En contra
- V1 falla el signo en los metales viejos y ése era un requisito escrito. Son 26 operaciones de 2006 a 2012; la base también era cero en platino y paladio hasta 2011.
- El corte de vara (juzgar riesgo y no ganancia) se escribió después de elegir y antes de abrir la prueba.
- Dos operaciones por mes: rinde poco sola y tarda en probarse.
- MGC de 20:00 a 23:59 no está medido (se usó 4,0) y SIL y MHG tampoco: con SI y HG por 1,5 V1 sigue en +0,221 y +0,105. El costo de platino y paladio es un supuesto.

## Qué sigue
1. Papel con V1 en MGC (y MHG), anotando también la base y el umbral 0,3 sin filtro para comparar. Entrada con límite si la plataforma lo permite.
2. Medir ticks de SIL y MHG de 18:05 a 20:00 y a las 02:00.
3. No gastar REP todavía: calcular potencia antes. Dos por mes dan pocas noches; conviene pre-registrar umbral 0,3 y dejar la víspera como corte secundario.
4. No repetir: pares oro y plata, objetivo en la referencia, esperar el giro, filtros de compañía.

Reproducir: `elegir.py`, `elegir2.py`, `probar.py <OANDA>`, `rematar.py <canon.npz>`, `controles.py <OANDA> <canon.npz>`, `partes.py <OANDA>`. Motor: `motor.py` (corrige un detalle de las corridas previas: si la primera vela tras 18:05 llega tarde, lo anterior no dispara). Serie de V1: `SERIE_V1_USD.csv`.
