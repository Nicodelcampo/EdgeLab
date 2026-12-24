# IBS: más frecuencia, lado corto y mejora del swing (2026-12-22)

Estado: EXPLORACION

Sólo DESC (144 meses, 2006-2026; RTY desde 2017), ES/NQ/YM/RTY. **No queda ningún candidato.** Neto con costo canónico de micros; en las ventanas intradía se suma el spread extra por hora. La regla con giro 0,5 ATR y stop 1 ATR no se tocó: es la vara.

**Variantes:** 350 reglas y 124 recortes (días nuevos, dentro o fuera de caída fuerte): 474 miradas. BH por lote.

**Vara (IBS < 0,10, 18:30-16:35):** sin stop bruto +0,180 / neto +0,136 R, Sharpe 0,92, 2022+ −0,01; con giro +0,213 / +0,163 R, Sharpe 1,10, 1,8 días/mes.

## Qué se miró
Días nuevos = ningún índice con IBS < 0,10 ese día. En esos días el mejor q es 0,94.

| Mecanismo | Mejor versión en días nuevos, bruto / neto | Lectura |
|---|---|---|
| Cierre 0,40 ATR bajo el VWAP | sin stop +0,285 / +0,235 R, 0,9 d/mes, Sharpe 0,66, p 0,013, placebo 0,002; stop 1,5: Sharpe 0,52, 2022+ 0,04 | Todos los vecinos (0,25-0,60) positivos sin stop, pero con stop no paga desde 2022. En el total (1,2 d/mes con umbral 0,45) paga +0,264 R dentro de los días de caída fuerte y +0,076 fuera |
| RSI de 2 días < 5 o < 10, tres cierres abajo | stop 1,5: +0,141 / +0,108 R, Sharpe 0,52 (RSI < 5) | Todo sale de los días de caída fuerte (+0,36 R); fuera pierde −0,02 a −0,04 R |
| IBS de sesión entera, de la tarde, de 5 días; cierre bajo el mínimo previo; venta de la última hora | nada con p < 0,10 | IBS de la noche es el mismo día que IBS10; el de la tarde pierde |
| Sobreventa del mismo día (noche −0,5 ATR, apertura bajo el mínimo previo, fondo del rango a las 11, 13 y 15, giro sin señal diaria) | negativo neto salvo el giro de 1,5 ATR en R/mes (+0,02) | Comprar la caída el mismo día no paga; a las 15:00 pierde (el movimiento sigue) |
| Corto con IBS > 0,90 o > 0,95, bajo media de 20, 5 días, RSI > 95 | IBS > 0,95: +0,055 / +0,011 R, Sharpe 0,04 | 0 de 20 con p < 0,30; pierde menos que un corto a ciegas (−0,11 R), nada más |

`CAIDA_FUERTE` ya perdió en REP (`F-CAIDA-FUERTE-SESION-NO-REPLICA`): lo que vive dentro de esos días no merece otra lectura. Acá se reconstruyó con el cierre de 15:55 del ES, no con el de 16:00.

**Uniones con IBS10:** la mejor (IBS10 con giro + VWAP 0,40 con stop 1,5) pasa de Sharpe 1,10 a 1,26 y de 1,8 a 2,7 días/mes (diferencia +0,074 R/mes, p 0,038 sin ajustar por 24 uniones). En 2022+ baja de 0,92 a 0,87. Con las tres señales se llega a 4,8 días/mes, pero el Sharpe vuelve a 1,12.

## Swing (compra 15:55)
- **Original:** IBS10 bruto +0,195 / neto +0,154 R, Sharpe 0,77; IBS20 +0,162 / +0,120 R, Sharpe 0,76.
- **Salir en el primer cierre con ganancia:** Sharpe 1,04 y 1,09, pero sólo con tope de 5 días (con 3 empeora, con 8 casi nada en IBS20) y en 11 ETF, sin elegir nada, empeora: 0,90 → 0,67 en IBS20. Descartada.
- **Sólo tras un día amplio (rango > media de 20):** IBS20 +0,249 / +0,204 R, Sharpe 1,00, 2022+ 0,96; tras un día angosto −0,03 R. Se ve bien, pero casi lo mismo (> 1,2 ATR) ya se leyó en REP y restó (`F-MOTOR-ESTADOS-EXTREMO-EXPANSION-REFUTADA`). Descartada.
- **Stop de 1,5 o 2,5 ATR:** Sharpe 0,20 y 0,41-0,50. **Sumar al día siguiente si baja:** 0,63-0,66 y más caída. Salidas a plazo fijo: 0,42-0,68. IBS > 0,7 u 0,8 y media de 5: sin mejora distinguible (q ≥ 0,79). La original sigue.

## Qué queda
- IBS llega a 1,8-2,2 días/mes; las otras sobreventas no son otra fuente. Para 4 o más hay que sumar otro mecanismo.
- **Aviso:** la sesión sin stop rinde cero desde 2022 (Sharpe −0,01, con stop 1,5 −0,18); lo reciente depende del giro.

## Límites
- 1 R es la distancia al stop, o un ATR sin stop. En el swing se excluyen entradas con empalme o hueco en las 5 sesiones siguientes; no lleva spread por hora. En ETF no se descontó la tasa libre de riesgo, igual para las salidas comparadas.
- El placebo del swing usa 60 corridas de calendario.

Reproduce: `operaciones.py <tmp> <mercado> [2]` por mercado, después `medir.py`, `uniones.py`, `swing.py`, `amplitud.py` y `salidas.py`, cada uno con `<tmp>`. Resultados en `RESULTADOS_*.json`.
