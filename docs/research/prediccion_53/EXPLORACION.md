# Auditoría de funding y contratos BTC, tanda 53
Estado: EXPLORACION. Sólo DESC con embargo del SDK, sin reabrir REP ni HOLDOUT.

## Auditoría independiente de Antigravity a0b57119
[Fuentes y scripts](https://github.com/Nicodelcampo/EdgeLab/tree/a0b57119/docs/research/e0_cripto_hl_binance_altcoins_desc_20270101). [Archivo Kaggle privado](https://www.kaggle.com/datasets/nicolasbuttaro/edgelab-hl-binance-funding-audit-20270101). Kaggle expandió los zip. auditar53.py abre únicamente hl_binance_alt_cache dentro del zip principal. Los checksums publicados de los zip internos no son verificables directamente.

En 60 ficheros Binance DESC, 41 afectados. De 77.742 registros únicos, round(8h) y last omiten 30.137. En 6.936 bloques el pago seleccionado llega más de una hora después de la marca asignada. Son conteos previos al cruce de precios, no operaciones. El mismo patrón aparece en altcoins_rep.py y altcoins_holdout.py. Suspender la interpretación confirmatoria de ambos endpoints hasta corregirlo.

|regla y reloj|n|bruto bp|neto M12|neto T24|
|---|---:|---:|---:|---:|
|ALL original|362|33,96|21,96|9,96|
|ALL suma|351|27,36|15,36|3,36|
|ALL demora|352|23,47|11,47|-0,53|
|S1 original|118|32,02|20,02|8,02|
|S1 suma|67|16,75|4,75|-7,25|
|S1 demora|68|18,37|6,37|-5,63|

Original reproduce la lógica en fechas estrictas. Difiere de 387/128 publicados porque se filtran insumos por fecha antes de agregar y se aplica embargo diario, ausente en is_desc_ymd. Suma usa intervalos vencidos tras truncar segundos al minuto, exige ocho pagos HL y continuidad de señal. Cambian varios controles a la vez. Demora desplaza la decisión una vela de 8h, con horizonte de tenencia intacto. S1 aplica también demora a la salida dinámica. Se mantienen el filtro de cobertura futura de 21 bloques y la exclusión de fin de mes para comparar. No es simulación operable.

ALL suma M12 por año +19,25/+8,76 bp. S1 -0,14/+12,96. M12 y T24 son escenarios heredados, no costos medidos. HL candleSnapshot y Binance markPriceKlines mezclan referencias. Falta liquidar cada flujo sobre nocional vigente y medir spread, latencia y profundidad de ambas patas. Prioridad ALL con libro sincronizado y registros forward nuevos. No reutilizar validaciones publicadas para seleccionar ajustes.

## BTC 15 min
249 pares en 83 días hábiles de calendario DESC. 11 divergencias de liquidación (8 Kalshi abajo y Poly arriba, 3 al revés). [Kalshi BRTI promedios de 60s](https://external-api-read.kalshi.com/trade-api/v2/historical/markets/KXBTC15M-26JUL101215-15) y [Poly Chainlink extremos](https://polymarket.com/event/btc-updown-15m-1783699200). No asumir cobertura perfecta. Sin libro Poly, sin PnL allí.
En Kalshi favorito por punto medio al minuto 5, compra a ask de cierre del 6, NO a 100 menos bid YES. [Taker estimado](https://kalshi.com/docs/kalshi-fee-schedule.pdf) por un contrato, multiplicador 1. Favorito bruto/neto -6,65/-8,39 centavos. Opuesto +5,21/+3,43, con 1 centavo adicional +2,43. Error estándar por día 2,91 centavos, compatible con cero. Sin garantía de ejecución. K=2, mantener sólo como pista.

Desde raíz con PYTHONPATH=. ejecutar auditar53.py con el zip de Kaggle como argumento y btc53.py sobre muestra.csv. datos53.py permite volver a descargar BTC. pagos.csv y operaciones.csv contienen diagnósticos y resultados por escenario.
