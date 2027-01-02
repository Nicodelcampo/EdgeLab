# Estrategias de positionalpha.io: ¿alguna sirve acá?

Estado: EXPLORACION, sólo DESC. Nada nominado. Peso cero.
Frecuencia: no agrega operaciones; ninguna queda para operar.
Lectura en dos preguntas: ¿gana neto? De 38 reglas en 16 futuros, sólo 5 quedan arriba de cero juntando mercados y ninguna pasa el listón de haber mirado 38. ¿De dónde sale lo que gana? La única intradía con bruto firme es la misma ruptura del NQ que ya tenemos.

## Qué se pudo sacar de la web
Tiene 86 estrategias; una es gratis por cuenta y el resto pide plan pago, y el código sólo se entrega en el plan de 99 USD. No se descargó ningún archivo ni se entró con una cuenta. Se usó lo que está abierto: artículos, patrones y el dibujo de reglas del enlace que pasó Nico. Con eso se reescribieron 38 reglas: 19 desde su descripción (en los patrones diarios el objetivo y algún largo los fijé yo) y 19 «de manual», donde la web sólo da nombre y vela. Quedaron afuera dos ambiguas (bloque de órdenes y Fibonacci) y las que no aparecen en páginas abiertas.

Ellos mismos publican el problema: 340 pruebas entre 2023 y 2026, 31 % en ganancia, y el mejor mercado de la primera parte siguió ganando en 17 de 34. El hueco invertido no figura entre sus 34 publicadas.

## Cómo se midió
Velas armadas desde M1 con su reloj (NY + 7 h), ejecución minuto a minuto, costo de `edgelab/costos.py` (micro donde hay), serie ajustada en cada cambio de contrato y 2008–2026 sólo DESC. Control: la deriva del mercado con el mismo tiempo y lado. El motor da un perfil parecido al publicado en oro (medias 9/21: acierta 31 %, ellos 33 %; tortugas: 36 % y 36 %; rango asiático: 46 % y 50 %).

## Resultado (R neto por operación, 16 mercados juntos)
| Grupo | Bruto | Costo | Neto | Lectura |
|---|---|---|---|---|
| Hueco invertido (el enlace), H1 | −0,047 | 0,430 | −0,477 | no hay ventaja antes del costo; en NQ, en su mismo período, −0,04 |
| Rangos asiático, Londres y NY | −0,005 a +0,021 | 0,15 a 0,22 | −0,15 a −0,20 | el stop chico deja el costo enorme |
| Barrida de liquidez, silver bullet, medias de 5 min | −0,003 a +0,024 | 0,30 a 0,69 | −0,28 a −0,70 | ídem |
| Momentum lento (medias, tortugas, Donchian, Ichimoku, Supertrend) | +0,030 a +0,061 | 0,06 a 0,12 | −0,01 a −0,08 | hay bruto y se va en costo |
| Trampa del rango, diaria | +0,142 | 0,044 | +0,097 (t 2,3) | la mejor; ver abajo |

De 584 pares regla-mercado ganan neto 122, y 52 en las dos mitades. Su estrella, el rango asiático en oro, pierde −0,076 R (t −3,2) en los años que ellos no muestran.

## Las que miré más a fondo (113 variantes en `meseta.py`)
- **Trampa del rango:** 27 variantes diarias. El bruto es positivo en 26 de 27, pero el neto fuerte está sólo en caja de 10 días y ancho 3; a los costados cae a cerca de cero. En 4 horas y 1 hora pierde. Es un pico, no una meseta. Además es de varios días.
- **Ruptura de volatilidad (intradía):** 8 de 8 variantes con bruto positivo, t 3,3 a 4,6. El costo se lo come en casi todos los mercados. En NQ desde 2020 gana +0,025 a +0,028 ATR por sesión (t 1,5 y 1,7 en dos tramos). No es nueva: los días sin ORB ni ruptura previa pierde (−0,011) y sobre las dos agrega +0,012 (t 1,1).
- **Momentum lento:** 24 variantes de canal y medias en 4 horas y diario. Ninguna llega a t 1,3 sin deriva; los canales diarios largos (55 y 100) ganaban antes de 2018 y pierden después.

## ¿Conviene indagar en momentum?
Sólo de precio, no. El historial del repo ya lo dice de tres maneras: la última hora sigue al día pero paga 0,01 R (F-EOD-MOM-M1-FRICCION), la tendencia no se anticipa (F-DIA-TENDENCIA-NO-ANTICIPABLE) y las grillas de ruptura no superan su nulo. Lo que sí vive ya está adentro: ruptura del NQ desde 2020 y momentum mensual de bonos y metales (F-FABRICA-FRECUENTE-PROP-V4). Lo que falta probar no es otra regla de precio sino momentum con un motivo: quién está obligado a seguir comprando.

## Correcciones durante el trabajo
Una tabla por hora se armó con la duración de la operación, que depende del resultado, y se descartó. Otra promediaba variantes con distinta cantidad de entradas y también se sacó.

Reproducir: `biblioteca.py`, `tablas.py`, `meseta.py` y `volatilidad.py` (menos de un minuto cada uno).
