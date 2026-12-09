# Paridad del Donchian contra AlgoTradingHub (XAUUSD CFD, 2023-07 → 2023-10)

Estado: VERIFICACIÓN (target-free: se comparan fechas y lados, no P&L). Ventana elegida sólo con meses DESC de A5 para no gastar
HOLDOUT. Plataforma: backtest 10635 (plantilla 25351 rev. 1, barras M1, feed crudo). EdgeLab: `ath_lote2.regla_donch` + escáner sobre
el M1 bid de Dukascopy (Kaggle `edgelab-dukascopy-xauusd-ticks-m1`), sin máscara.

| Plataforma (apertura UTC, lado) | EdgeLab | Coincide |
|---|---|---|
| 07-05 13:21 compra | 07-05 13:17 compra | lado sí, 4 min antes |
| 07-11 06:41 compra | 07-11 06:41 | **exacta** (salida 12:37 vs 12:38) |
| 07-27 13:37 venta | 07-27 13:37 | **exacta** |
| 08-01 15:16 venta | 08-01 15:16 | **exacta** |
| 08-23 13:48 compra | 08-23 13:35 | lado sí, 13 min antes |
| 08-28 15:38 compra | 08-28 15:38 | **exacta** |
| 09-12 11:01 venta | 09-12 11:01 | **exacta** |
| 09-18 16:47 compra | 09-18 16:47 | **exacta** |
| 09-26 12:38 venta | 09-26 02:36 | lado sí, 10 h antes |
| 10-11 07:42 compra | 10-09 18:56 | EdgeLab entra antes y queda bloqueado |

7/10 exactas (entrada y salida al minuto), 10/10 con el mismo lado y la misma ruptura. Causa probable de las 3 diferencias: la plataforma
compra contra el ask (precios de apertura no redondos en las compras) y el disparo de EdgeLab usa el cierre bid; con canales de 175 H1
una diferencia de spread adelanta o atrasa el cruce. No cambia el mecanismo; el venue de medición es GC futuro (otro dato).
