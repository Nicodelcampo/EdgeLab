# Lectura previa: tercera fuente en cripto (lista cerrada, escrita antes de medir)

Estado: EXPLORACION, sólo DESC, 25-dic-2026.
## Ya muerto en el repo, no se repite
Carry de funding entre monedas, open interest y posicionamiento, rebote tras liquidación, hueco del lunes de CME, fin de semana (seguirlo y revertirlo), hora del día, máximos y mínimos de 5 a 20 días comprados en intradía, listados nuevos, pánico de índices en BTC, altcoins rezagadas, continuación tras CPI/NFP/FOMC, gestión de la canasta. Premio de Coinbase, stablecoins, vencimientos y DVOL no tienen antecedente.
## Leído afuera
- CryptoQuant (Coinbase Premium, 2020-2026, 2.533 días): el signo solo no predice; los extremos algo, con 15 a 30 casos. Parte del premio es el precio de USDT, hay que corregirlo.
- Ante, Fiedler y Strehle (Finance Research Letters 2021; leí sólo el resumen de RePEc): 565 emisiones, retorno anormal positivo en las 24 h alrededor.
- Schmeling, Schrimpf y Todorov (BIS WP 1087, resumen): carry alto anticipa caídas.
- Quantpedia (BTC 2015-2024): seguir el máximo de 10-20 días aguantó en 2022-2024; comprar mínimos, no. No informa costos.
- Lee y Wang (JFQA, resumen): la varianza realizada predice con signo negativo. Almeida y otros (arXiv 2410.15195): premio de varianza grande en BTC.
- DWF Labs (694 días): flujo de ETF contra las 5 ruedas siguientes, correlación 0,03. Con eso y sin fuente gratuita que responda (Farside da 403), **los flujos de ETF no se miden**. Desbloqueos de tokens: sin historia gratuita, no se miden.
## Reglas comunes
Decisión 00:00 UTC con velas cerradas; tenencia hasta la 00:00 siguiente. BTC y ETH mitad y mitad, 1x bruto como máximo. Toda ventana hacia atrás tiene que caer entera en días DESC seguidos: si no, sin posición. Costo: 6 pb por lado BTC/ETH, 10 las demás, por rotación, más funding (3 pb por día donde no hay dato, antes de may-2020; siempre en contra); al terminar un tramo DESC se cierra y se paga.
LS = comprado o vendido; LF = comprado o afuera.

| Id | Mecanismo | Dato y hora | Regla | Variantes | Por qué sería distinta |
|---|---|---|---|---:|---|
| A PREMIO | El comprador de EE. UU. tarda días en completar su compra | Coinbase y Binance 1h, al cierre de la vela; USDT corregido | Comprado si el premio medio de 24 h supera su media de N días | N 7/14 × LS/LF | Mira de dónde viene la demanda, no el precio |
| B EMISION | Dólares nuevos que entran a cripto | DefiLlama, foto diaria; se usa con un día entero de atraso | Comprado si USDT+USDC crece > 0,05 % por día en N días | N 7/14 × LS/LF | Dato lento de fuera del mercado |
| C MIEDO | Se cobra por sostener BTC cuando el seguro está caro | Deribit DVOL 1h, al cierre | Comprado si DVOL / volatilidad de 7 días > k | k 1,2/1,5 × LS/LF | Mercado de opciones |
| D VENCIMIENTO | La cobertura frena el precio antes del viernes 08:00 UTC y lo suelta después | Calendario | Antes: mié 08 a vie 08 contra el movimiento de 5 días. Después: vie 08 a sáb 08 a favor de las últimas 24 h | antes/después × todos/mensual | Calendario, pocas horas |
| E TENDENCIA | Entrada lenta de información y de flujos | Precio | Signo del retorno de N días, tamaño a 40 % anual | N 10/20 × LS/LF | Direccional; COMBO es neutral |
| F ETH-BTC | Rotación lenta entre las dos | Precio | Signo del retorno relativo de N días, neutral | N 7/14 × diario/lunes | Un par, no 20 monedas |
| G ALTS-BTC | Ciclos de apetito por riesgo dentro de cripto | Precio, universo del mes | Las 10 más líquidas contra BTC, signo de N días | N 7/14 × diario/lunes | Tamaño; COMBO no lo tiene |
| H APALANCAMIENTO | Funding alto = posición amontonada que cae | Funding de Binance, cada 8 h | Media de 3 días contra la base de 3 pb por día: comprado debajo, vendido encima | LS, LF, y LF sólo si sube en 3/7 días | Costo del apalancamiento |

Son 32 variantes. Elección en 2022-2026 (días de COMBO): se elige con años pares y se mira impares, y al revés. Los días DESC de 2017-2021 son la prueba que no eligió nada (A desde 2019, C desde may-2021, G y H desde may-2020). El sello reparte los meses de cualquier año con la misma función, y campañas previas ya usaron contado 2017-2020: acá sólo se leen sus meses DESC.
## Vara para seguir
Sharpe neto 2022+ > 0,5; le gana a su placebo (la misma señal corrida de fecha, misma exposición y rotación) con p < 0,10; positiva sin los 3 mejores meses; mismo signo en pares e impares y en 2017-2021; q sobre las 32. Recién ahí, suma con COMBO y RUPTURA y cuenta Hyro.
