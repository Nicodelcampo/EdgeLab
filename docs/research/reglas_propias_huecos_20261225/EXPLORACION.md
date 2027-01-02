# Reglas propias para los huecos de la cartera intradía

Estado: EXPLORACION (sólo DESC; REP y HOLDOUT sin abrir; nada confirmado)

> **Corregido el 2026-12-26** (`vix_formas_20261226`): con el historial entero, `HUECO_RECHAZADO` en NQ desde 2020 baja de +0,114 a +0,063 (t 1,8). Deja de ser candidata a papel.

**Respuesta: ninguna de las 12 reglas pasa la vara escrita antes de medir. No hay reemplazo para el conjunto de módulos.**
Queda una pista para papel, `HUECO_RECHAZADO` en NQ: mañana direccional distinta de la ruptura, 4 operaciones por mes. Sólo gana desde 2020, y ese corte y el mercado se eligieron después de ver los números.
Los huecos de reversión que compense a ORB, tarde, noche y otros mercados siguen vacíos.

Neto en rangos medios de 20 sesiones, con costo de `edgelab/costos.py` y sin días de cambio de contrato. Metales no se midieron: los estudia el agente principal. El yen tampoco: falta el archivo de 6J.

## Las 12 reglas (parámetros centrales; el resto en `TABLA.csv`)
| Regla | Hueco | Ops/mes | Bruto | Costo | Neto | t | Neto hasta 2019 / 2020+ | t pares / impares | Veredicto |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 Tarde tras miedo, compra 14:00 a 15:30 | d | 7,5 | 0,043 | 0,032 | +0,012 | 0,1 | +0,020 / −0,034 | −0,1 / 0,3 | no |
| 2 Noche tras miedo, compra 18:05 a 03:00 | e | 7,2 | 0,050 | 0,031 | +0,020 | 1,5 | +0,036 / +0,013 | 0,8 / 1,4 | es PANICO |
| 3 Caída de hoy con miedo, compra 14:01 | d | 2,2 | −0,004 | 0,031 | −0,035 | −0,3 | +0,040 / −0,107 | 0,0 / −0,5 | no |
| 4 Corto de la suba en mercado bajista | a | 3,0 | −0,066 | 0,029 | −0,095 | −2,3 | −0,120 / −0,108 | −2,0 / −1,2 | no, va al revés |
| 5 **Hueco rechazado, 4 índices** | a | 13,7 | 0,055 | 0,038 | +0,017 | 0,7 | −0,019 / **+0,068** | −0,8 / 1,8 | sólo desde 2020 |
| 6 Lo mismo en CL, NG, ZN, ZB, 6E y 6B | f | 20,5 | 0,002 | 0,045 | −0,043 | −4,1 | −0,045 / −0,039 | −2,2 / −3,6 | no, bruto cero |
| 7 Noche entera de un lado, en contra | c | 11,8 | 0,001 | 0,038 | −0,037 | −1,9 | −0,022 / −0,022 | −1,8 / −1,0 | no, bruto cero |
| 8 Corto sin protección comprada | a | 7,5 | 0,024 | 0,037 | −0,013 | −0,6 | −0,050 / +0,050 | −1,0 / 0,2 | no |
| 9 Vender bonos tras salto del VIX | f | 4,9 | 0,136 | 0,080 | +0,055 | 1,5 | +0,071 / +0,055 | 1,8 / 0,3 | bruto real, costo alto |
| 10 Devolver la liquidación de ayer, 6 mercados | f | 24,1 | 0,010 | 0,043 | −0,033 | −2,6 | −0,026 / −0,043 | −2,9 / −0,9 | no |
| 11 Contra la primera media hora con miedo | c | 4,7 | −0,018 | 0,032 | −0,050 | −1,4 | −0,096 / −0,004 | 0,2 / −2,7 | no |
| 12 Energía: noche y primera hora coinciden | f | 6,3 | 0,013 | 0,028 | −0,015 | −1,0 | −0,010 / −0,028 | −0,5 / −0,8 | no |

El neto es por operación; t y épocas son por día, por eso no siempre promedian igual. La mejor vecina de la 2 (salir 09:25) da +0,045, t 1,9.
Su p corregido, 0,028, sólo dice que le gana a otras fechas: esas fechas pierden el costo. No prueba que pague.

## La pista: HUECO_RECHAZADO
**Regla (NQ, 1 MNQ):** si a las 09:30 abre a más de 0,2 rangos del cierre de 16:00 de ayer, y a las 10:30 el precio está a más de 0,1 rangos de la apertura en contra de ese salto, entrar a mercado 10:31 para el lado del rechazo. Salir 15:55. Sin stop. No operar con cambio de contrato.
**Por qué pagaría (hipótesis):** quien compró el salto queda atrapado y tiene que cortar durante el día.

| NQ | Ops | Neto | t | Pares / impares | Años + | Sin 3 mejores meses |
|---|---:|---:|---:|---|---:|---:|
| 2020 en adelante | 128 | **+0,114** | 2,9 | 1,2 / 2,9 | 5/7 | +0,073 |
| Lo mismo, un minuto tarde | 128 | +0,112 | 2,9 | 1,2 / 2,8 | 5/7 | +0,073 |
| Lo mismo, stop 0,6 / 0,3 | 128 | +0,096 / +0,064 | 2,4 / 1,8 | | 5/7 | +0,055 / +0,031 |
| NQ y ES, 2020 en adelante | 245 | +0,121 | 2,5 | 0,8 / 2,5 | 6/7 | +0,049 |
| Toda la historia | 439 | +0,027 | 1,2 | 0,3 / 1,5 | 10/21 | +0,012 |

A favor
- **El rechazo es lo que importa:** en los cuatro índices desde 2020, seguir la primera hora cuando confirma el salto deja +0,005, y sin salto +0,004.
- **Meseta en NQ desde 2020:** 20 de 20 vecinas positivas, de +0,015 a +0,139. Ganan compras (+0,066) y ventas (+0,152).
- **No es ORB:** correlación diaria 0,17. De 128 días, 76 no tienen ORB y ahí deja +0,123.
- Una segunda implementación, vela por vela, da las mismas 128 operaciones y +0,1142.

En contra
- **Hasta 2019 no gana:** 14 de 15 vecinas negativas. Es el mismo quiebre de época que tiene ORB.
- **Elegir a ciegas la achica:** lo elegido en impares rinde +0,056 en pares (t 1,2); lo elegido en pares, +0,092 en impares (t 1,1).
- p corregido por 62 variantes desde 2020: 0,024 contra otras fechas, pero 0,09 contra cero. Ninguno descuenta haber elegido 2020.
- Es pariente de `F-GAP-Y-RUPTURA-PREVIO-M1` (relleno y continuación del salto, NO_REPETIR). Lo distinto es esperar una hora a que el salto falle.
- **No cubre la reversión:** en 28 días malos de ORB pierde 0,030. 2020 y 2026 dan casi cero (−0,03 y −0,02).
- En plata: 63 USD por MNQ y operación, desvío 292, peor −731. Para planear, la mitad.

## Descartada tras profundizar: vender ZN y ZB después de la huida
Si el VIX subió más de 8 % ayer y el bono subió más de 0,2 rangos, vender 18:30 a 15:55: bruto +0,201 (t 3,8), neto +0,126 (t 2,4), 20 de 20 vecinas positivas.
No va a papel sola: 142 días en 21 años, t 1,0 en impares y neto +0,078 (t 1,5) con costo adverso. El 39 % de sus días son de PANICO; afuera de ellos queda t 1,1. El segundo filtro se agregó después de ver la tabla. Es la otra cara de PANICO.

## Anatomía de las pistas viejas (`anatomia.py`)
- **Sí, la mayoría es la misma apuesta larga con miedo.** PANICO, REVERSION_DE_DIA, IBS_CON_MIEDO, SKEW25 y PRIMA_QQQ se parecen entre 0,25 y 0,49 por día contando ceros. En los días que coinciden, entre 0,71 y 0,98.
- Con VIX 10 % sobre su media, REVERSION_DE_DIA da +0,305 R bruto contra +0,049 sin miedo; DEVUELVE +0,229 contra +0,044; NOCHE_ARRIBA +0,697 contra +0,107. SKEW25 y PRIMA_QQQ no dependen de eso.
- **ORB_NQ es lo contrario:** sólo 12 % de sus días tienen miedo y su correlación con todas es de 0,00 a 0,03.
- **En una sola parte de la sesión:** PANICO reparte mitad de noche (18:05 a 09:25, +0,086, t 2,4) y mitad de día (+0,093, t 1,6). REVERSION_DE_DIA y DEVUELVE viven de día. La tarde sola no pasa de t 1,4 en ninguna.
- En los días malos de ORB la mejor con más de 30 casos es PRIMA_QQQ (+0,098 R bruto, 36 días). Es poco para llamarla cobertura.

## Cuántas cosas se miraron
52 variantes en la tabla, 33 cortes en la segunda vuelta, unos 80 en el remate y 98 celdas de anatomía: **unas 260**. El p corregido cubre 52 (toda la historia) o 62 (desde 2020).

## Límites y qué sigue
- Bonos, divisas y gas van con contrato entero: el micro no tiene costo medido. No corrí cuentas.
- A las 18:05 el spread suele ser mayor que el canónico: las reglas 2 y 9 están algo favorecidas.
1. Anotar `HUECO_RECHAZADO` en papel, con y sin ORB el mismo día. No gastar REP: la ventaja depende de una época elegida mirando.
2. Pieza que falta: señal `HUECO_RECHAZADO` en `senales.py`, conocida 10:30, con `salto`, `rechazo` y `hora`.
3. No insistir con cortos de índices por régimen, tarde tras miedo ni reversión de apertura.

Fuentes: [Baltussen y otros, 2021](https://doi.org/10.1016/j.jfineco.2021.04.029) y [Jones y otros, 2016](https://faculty.marshall.usc.edu/Christopher-Jones/pdf/jones_pyun_wang_2016.pdf). Se leyeron extractos, no los trabajos completos.
Reproducir: `reglas.py <z.pkl>`, `tabla.py <z.pkl> TABLA.csv`, `fondo.py`, `remate.py`, `verifica.py <z.pkl>`, `anatomia.py`.
