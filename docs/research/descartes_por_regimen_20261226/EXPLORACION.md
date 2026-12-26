# Descartes por costo, partidos por la volatilidad del propio mercado

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Respuesta:** en general el promedio no tapaba reglas buenas. De ocho descartes rehechos, siete siguen sin pagar con volatilidad alta. Aparece uno: **ir contra la sesión de ayer si tuvo volumen extremo y la volatilidad propia está alta**, y sólo se ve claro en índices.

Unidad: ATR = rango medio de 20 sesiones. Volatilidad alta: `VOLATILIDAD_PROPIA`, percentil mayor a 0,70. Costo base, con micros donde hay.

## La pista: contra el volumen extremo de ayer, en índices
Regla: ayer el volumen pasó 1,6 veces su media de 20 sesiones y el precio se movió más de 0,3 ATR (18:05 a 15:55). Hoy, contra ese movimiento de 09:31 a 15:55, sin stop. ES, NQ, YM y RTY, promedio por día.

| Corte | Días | Neto por día | t |
|---|---:|---:|---:|
| **Regla** | 76 | **+0,269** | 2,9 |
| Antes de 2020 / desde 2020 | 47 / 29 | +0,212 / +0,360 | 1,9 / 2,3 |
| Volatilidad baja | 104 | +0,068 | 1,1 |
| Control: alta y mismo golpe, volumen menor a 1,3 | 491 | −0,010 | −0,4 |
| Con VIX mayor a 22 / hasta 22 | 49 / 27 | +0,371 / +0,084 | 3,3 / 0,5 |
| Control: VIX mayor a 22 y golpe, volumen menor a 1,3 | 374 | +0,033 | 1,2 |
| Sin semanas de vencimiento | 60 | +0,274 | 2,5 |
| Compras / ventas | 59 / 17 | +0,198 / +0,512 | 2,0 / 2,3 |
| Sin los 10 mejores días | 66 | +0,061 | |

A favor
- Las 45 vecinas (volatilidad 0,6 a 0,8; volumen 1,3 a 2; golpe 0,2 a 0,5) ganan, y las 45 ganan antes y desde 2020. Media +0,248.
- La misma señal en 664 corrimientos de fecha da −0,028 de media y ninguno la iguala.
- 13 de 18 años. Los cuatro índices ganan.

En contra
- **Índices se eligió después de mirar cinco grupos.** Los 12 futuros juntos: +0,086 por día (t 2,0), 201 días, y +0,002 sin los 10 mejores. Metales −0,029, divisas −0,020, bonos −0,148; energía +0,160 (t 1,3).
- 76 días en unos 18 años de muestra partida: **complemento, no motor**. Los índices se mueven juntos, así que son 76 casos y no 140.
- Las 45 vecinas comparten casi los mismos días: no son 45 pruebas.
- **Se pisa en parte con lo conocido.** En ES y YM (57 días, +0,291), coincide con `DEVUELVE`, `REVERSION_DE_DIA` o `PANICO` en algo más de la mitad de los casos. En los 26 días en que ninguna avisa queda +0,245, t 1,8.
- `F-VOLUMEN-REVERSION-DIARIA` ya probó algo parecido a 24 horas en materias primas, tasas y divisas, y perdió. En índices no se había medido.

Con stop (ES y YM, 57 días): 0,35 ATR +0,190 (t 1,9); 0,5 ATR +0,222 (t 2,1); 1 ATR +0,229 (t 2,0). Sirve para una cuenta de fondeo. No modela el salto por encima del stop.

## Los ocho rehechos
| Descarte | Bruto original | Ops en alta | Bruto alta / baja | Neto en alta | t | Lectura |
|---|---|---:|---|---:|---:|---|
| Volumen extremo ayer, en contra (12 mercados) | +0,050 | 346 | +0,141 / +0,046 | +0,112 | 2,0 | **sigue** |
| Compra 01:30–03:30 tras venta | +0,130 R | 828 | +0,026 / +0,004 | +0,003 | 0,0 | mejora (p 0,007) pero queda en cero |
| Metal hacia la liquidación | +0,027 | 372 | +0,013 / +0,012 | −0,012 | −1,2 | no |
| Venta de oro al fix PM | +0,021 | 586 | +0,012 / +0,018 | −0,010 | −0,8 | no |
| Cobre de noche a índices | +0,018 | 1.026 | +0,012 / +0,022 | −0,007 | −0,4 | no |
| Londres revierte Asia, 6E y 6B | +0,029 R | 444 | +0,019 / +0,030 | −0,002 | −0,4 | no |
| Gas tras inventario | +0,091 R | 57 | −0,012 / +0,039 | −0,034 | −0,6 | no, va al revés |
| Seguir 10 min a la Fed (6 mercados) | +0,072 | 87 | −0,014 / +0,153 | −0,043 | 0,6 | no, va al revés |

Neto y bruto por operación; t por día. Aparte, el relevo de Londres (CL, HG, SI) también falla: −0,038. Los controles están en `PARTIR.csv`.
**Lo que enseña:** el bruto en ATR casi no crece con la volatilidad. Lo que baja es el costo relativo, y no alcanza si el bruto es de 0,01 a 0,03.

## Orden para reabrir
«Sin partir» quiere decir que la nota original no trae corte por VIX ni volatilidad.

| # | Descarte y número original | Por qué ayudaría la volatilidad | Estado |
|---:|---|---|---|
| 1 | Volumen extremo ayer, en contra (`CIEN-IDEAS` 121): bruto +0,050, neto +0,016, 3,5 desvíos sobre placebo | ventas forzadas que después se devuelven | medido: **sigue** |
| 2 | Golpe de 0,5 ATR en horas flacas (`HORAS-FLACAS-GENERAL`): bruto +0,079 y +0,047, neto +0,034 y +0,009 | menos liquidez, se paga más por darla | sin medir |
| 3 | El crédito (HYG) contradice a las acciones (`CIEN-IDEAS` 81), 18:05: bruto +0,073, neto +0,040, t 1,7 | el crédito avisa más con estrés | sin medir |
| 4 | ISM servicios, en contra (`CIEN-IDEAS` 9): bruto +0,065, neto +0,023, 3,6 desvíos | reacción exagerada con nervios | sin medir |
| 5 | Ruptura de 60 min con sesgo (`OPTION-ALPHA` OA5): bruto +0,052 R, neto −0,093 R | costo contra el stop más chico | sin medir; ORB60 suelto ya dio +0,006 desde 2020 |
| 6 | Dual Thrust (`EXTERNAS28`): bruto +0,03 a +0,05 R, neto −0,01 a +0,006 R | costo relativo menor | sin medir; desde 2020 daba −0,006 |
| 7 | Compra 01:30–03:30 tras venta (`DERIVA-APERTURA-EUROPEA`): bruto +0,130 R, costo 0,227 R, p 0,0025 | inventario que se descarga en Europa | medido: cero |
| 8 | Metal hacia la liquidación (`FLUJOS-HORA-FIJA`): plata +0,022 (t 3,3), costo 0,045 | más rebalanceo de ETF | medido: no |
| 9 | Fed, seguir 10 min (`CIEN-IDEAS` 17): bruto +0,072, neto +0,027 | sorpresas más grandes | medido: no |
| 10 | Gas tras inventario (`NG-EIA`): bruto +0,091 R, neto +0,034 R, p placebo 0,003 | sorpresas más grandes | medido: no |

Del 5 para abajo no vale gastar tiempo. **Fuera de la lista porque ya se habían partido:** ORB de 5 minutos (terciles +0,073, +0,140 y +0,011), VWAP banda 3 (volatilidad de 20 días, sin orden) y Franklin (ATR alto, no mejora).

## Fichas
Casi ninguna entra hoy en `armar`: falta la señal. Piezas que harían falta:
- `VOLUMEN_EXTREMO` (veces=1.6, golpe=0.3, lado=-1), se conoce antes de abrir.
- `GOLPE_HORA_FLACA`, `CREDITO_HYG` y `DATO_SIGUE` (evento, minutos, lado).

Con la primera pieza:
`python -m edgelab armar volumen_extremo --senal VOLUMEN_EXTREMO:veces=1.6,golpe=0.3 --mercados ES NQ YM RTY --ventana 09:31-15:55 09:31-12:00 --stop no 0.5 1.0 --filtro VOLATILIDAD_PROPIA '!VOLATILIDAD_PROPIA' MIEDO --correr`

Lo que ya entra (5, sin el sesgo; una vez por lado):
`python -m edgelab armar orb60_vol --senal SIEMPRE SIEMPRE:lado=-1 --mercados ES NQ YM --ventana 09:30-15:55 --entrada ruptura:rango=60 --stop estructura --filtro VOLATILIDAD_PROPIA '!VOLATILIDAD_PROPIA' --correr`
En la terminal, `!` va entre comillas simples. Ninguno de los dos comandos se corrió.

## Cuántas se miraron
9 reglas y 6 controles partidos en dos; de la que quedó, 14 cortes y 45 vecinas en 12 mercados, y 16 cortes y las mismas 45 en índices, más 3 stops y 7 cortes de solape. Son reconstrucciones con los umbrales originales, no copias: la salida y la unidad pueden diferir.

## Qué sigue
Agregar `VOLUMEN_EXTREMO`, medirla con otros índices (DAX, FTSE, Nikkei), que es la prueba sin gastar REP.

Factor propuesto: `F-VOLUMEN-EXTREMO-CONTRA-INDICES`, PISTA_VIVA.

Rehacer: `partir.py`, `volumen.py`, `indices.py`, `solape.py` (uso en la primera línea de cada uno).
