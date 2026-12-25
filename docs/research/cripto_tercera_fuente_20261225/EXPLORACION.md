# Tercera fuente de ganancia en cripto

Estado: EXPLORACION, sólo DESC, 25-dic-2026. Nada confirmado.
## Respuesta
**No apareció una tercera fuente que valga sumar hoy.** De 8 ideas (32 variantes) la mejor es comprar BTC y ETH cuando crece la emisión de dólares digitales (USDT + USDC). Mide Sharpe 1,19 neto y sube la suma con COMBO y RUPTURA de 1,90 a 2,15, pero **toda esa mejora sale de 2024**: sin ese año la suma da 2,12 con ella y 2,12 sin ella. En 2018-2021, que no eligieron nada, da 0,12. Queda como pista para anotar en papel, con peso cero.

Variantes: 32 declaradas en `LECTURA.md` y 30 miradas después (24 vecinos, 4 cambios de dato o atraso, 2 por moneda). Costo: 12 pb ida y vuelta BTC/ETH, 20 las demás, más funding.
## 1. Las 8 ideas (mejor variante de cada una, 2022-2026)
| Idea | Variante | Rotación por mes | Bruto pb/día | Neto pb/día | Sharpe | Sin 3 mejores meses | Pares / impares | 2017-2021 | p placebo |
|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| Emisión de stablecoins | 7 días, comprado o afuera | 2,5 | 32,8 | 30,0 | **1,19** | 0,20 | 1,29 / 1,06 | 0,12 | 0,015 |
| Tendencia lenta | 20 días, comprado o afuera | 2,4 | 16,4 | 13,9 | **0,96** | −0,23 | 0,71 / 1,44 | 0,29 | 0,045 |
| DVOL contra volatilidad real | 1,2, comprado o afuera | 3,4 | 15,3 | 12,8 | 0,70 | −0,07 | 0,71 / 0,71 | −1,31 (80 días) | 0,13 |
| Premio de Coinbase | 14 días, comprado o afuera | 8,6 | 15,2 | 11,3 | 0,59 | −0,23 | 0,27 / 1,10 | 0,32 | 0,12 |
| ETH contra BTC | 14 días, diario | 5,9 | 4,5 | 3,0 | 0,47 | −0,48 | −0,14 / 1,34 | 1,32 | 0,12 |
| Funding bajo y precio en alza | 3 días | 7,9 | 12,4 | 9,2 | 0,42 | −0,33 | 0,53 / 0,26 | −0,24 | 0,23 |
| Vencimiento de opciones | Después, todos los viernes | 8,3 | 24,6 | 12,6 | 0,33 | −0,78 | 0,74 / −0,57 | −1,00 | sin medir |
| Altcoins contra BTC | 14 días, los lunes | 3,4 | 3,1 | 1,5 | 0,21 | −0,21 | 0,13 / 0,31 | −0,34 | 0,29 |

- Los pb son por día con posición. El placebo es la misma señal corrida de fecha: misma exposición y misma rotación.
- **Contando todo no pasa:** q 0,69 en las mejores. La mejor de 28 señales corridas de fecha al azar da 0,93 en la mediana y supera a la real (1,19) en 23 % de los casos.
- **Elección cruzada:** en años pares gana emisión y en impares da 1,06. En impares gana tendencia de 20 días y en pares da 0,71. Es lo mejor que se ve a favor.
- Vender cuando la señal se da vuelta empeora las cinco familias que lo permiten: casi todo es «cuándo estar comprado».
- ETH contra BTC anduvo bien en 2017-2021 (1,32), pero en los años pares desde 2022 no gana nada.
- Ninguna pasa la vara escrita antes de medir. Emisión falla en q y casi en «sin los 3 mejores meses»; su 0,12 previo tiene el signo correcto pero no es evidencia.
## 2. Emisión de stablecoins, de cerca
Regla: a las 00:00 UTC, si USDT + USDC creció más de 0,05 % por día en 7 días (con un día entero de atraso), comprar BTC y ETH mitad y mitad; si no, afuera.
- **A favor:** los 19 vecinos con ventana de 5 a 14 días dan entre 0,52 y 1,29; los 5 de 3 días caen (−0,12 a 0,50). Entrar 1 o 3 días más tarde: 1,20 y 1,24. Sólo USDT 1,13; sólo USDC 1,12. Sólo BTC 0,94; sólo ETH 1,26.
- **En contra:** neto por año −8,0, +9,6, **+75,8**, +28,3 y +7,0 %. Sin 2024 el Sharpe es 0,53. Caída máxima 35 % a 1x.
- **2021 dio −45 %**: la emisión crecía casi siempre y no avisó nada. Parte es del método: al empezar cada tramo DESC faltan 8 días de ventana y ahí hubo subas fuertes.
- Comparando días con y sin señal, la diferencia es casi igual en los dos períodos (31 pb en 2022-2026, 29 en 2018-2021), pero con t 1,4 y 0,7. Descontando lo que ya subió el precio, en 2018-2021 cambia de signo (`EMISION_CON_Y_SIN.csv`).
- Se parece a la tendencia de 20 días (correlación 0,57) y a tener BTC y ETH (0,60): no son dos hallazgos.
## 3. Suma con COMBO y RUPTURA
La pata nueva entra con la mitad del riesgo de lo que ya hay (`SUMA.csv` tiene las 32 y otros dos pesos).

| Cartera | Corr. diaria COMBO / RUPTURA | Sharpe | Sin 2024 | Sin 3 mejores meses | p de no mejorar |
|---|---|---:|---:|---:|---:|
| COMBO + RUPTURA | | 1,90 | 2,12 | 1,07 | |
| + Emisión 7 días | −0,02 / 0,23 | 2,15 | 2,12 | 1,28 | 0,15 |
| + Tendencia 20 días | 0,00 / 0,13 | 2,08 | 2,13 | 1,22 | 0,27 |

Poco parecidas sí son (por mes, emisión y COMBO 0,36). Lo que falta es ventaja propia. Las otras 6 ideas dejan la suma entre 1,72 y 1,96 en su mejor variante.
## 4. HyroTrader un paso 10K, 500 USD, 24 meses, 15 % de volatilidad
Rotación existente, promedio de 3 sorteos de 300 caminos. Neto en USD.

| Ventaja | Cartera | Medio | Mediano | Pierde |
|---|---|---:|---:|---:|
| Mitad | COMBO + RUPTURA | 1.528 | 1.442 | 0,13 |
| Mitad | + Emisión | 1.678 | 1.545 | 0,11 |
| Mitad | + Tendencia | 1.736 | 1.627 | 0,10 |
| Mitad | + Emisión, **si resulta no tener ventaja** | 1.248 | 1.053 | 0,19 |
| Cero | COMBO + RUPTURA | 316 | 47 | 0,48 |
| Cero | + Emisión | 271 | −51 | 0,52 |
| Cero | + Tendencia | 168 | −208 | 0,59 |

**La apuesta no conviene:** si la pata es real a mitad de lo medido suma unos 100 USD de mediana, y si no lo es resta unos 390. La mediana cambia unos 200 USD según el sorteo, así que la mejora no se distingue del ruido.
## Límites
- Sólo días DESC, y toda ventana hacia atrás tiene que caer en días DESC seguidos. Por eso las señales de 14 y 20 días pierden el comienzo de cada tramo, y cada tramo paga su cierre.
- 2017-2021 usa sólo los meses DESC de esos años. Cada idea empieza cuando hay dato: contado ago-2017, stablecoins dic-2017, premio feb-2019, funding may-2020, altcoins sep-2020, DVOL may-2021. En 2017-2021 hay sólo 80 días comprados con DVOL.
- El precio es el contado de Binance más el funding del perpetuo; no se midió el deslizamiento en Bybit.
- La historia de DefiLlama es la de hoy: puede haber sido corregida. El atraso de 3 días da lo mismo, pero no prueba que no lo esté.
- Al vencimiento no se le calculó placebo; con −0,57 en años impares no hacía falta.
- No se midieron: flujos de ETF (Farside rechaza la descarga y DWF Labs mide 0,03 de correlación con los 5 días siguientes) ni desbloqueos de tokens (sin historia gratuita).
- El mínimo diario de la suma es la suma de los mínimos: exagera el riesgo.
## Qué sigue
1. No sumar nada a la cuenta Hyro. Quedarse con COMBO y RUPTURA.
2. Anotar en papel, cada día, si la emisión de 7 días supera 0,05 %, junto a RUPTURA. No gastar REP: son unos 10 meses y con medio efecto la potencia ronda 14 %.
3. No insistir con más señales de «cuándo estar comprado en BTC»: chocan entre sí y todas dependen de 2024. Una fuente distinta de verdad tendría que cobrar un premio neutral (venta de volatilidad, contado contra perpetuo) y eso pide otra cuenta, no Hyro.

Reproducir, con una carpeta temporal como argumento: `bajar.py`, `medir.py` (200 placebos), `cierre.py`, `lectura_emision.py`, `cuenta_hyro.py`. Serie: `SERIE_EMISION_7D_DESC.csv`.

Fuentes leídas: [CryptoQuant](https://cryptoquant.com/blog/6b045e2925900016f066580b-Coinbase-Premium-Index-Explained-How-to-Read-US-Spot-Demand-for-Bitcoin), [Ante, Fiedler y Strehle](https://www.blockchainresearchlab.org/wp-content/uploads/2020/05/The_Influence_of_Stablecoin_Issuances_on_Cryptocurrency_Markets_BRL_Working_Paper_No_11.pdf) (comienzo), [Quantpedia](https://quantpedia.com/revisiting-trend-following-and-mean-reversion-strategies-in-bitcoin/), [DWF Labs](https://cointelegraph.com/news/bitcoin-etf-flows-follow-price-trends-dwf-labs). Sólo por el resumen del buscador: [BIS 1087](https://www.bis.org/publ/work1087.htm), Lee y Wang (JFQA), [arXiv 2410.15195](https://arxiv.org/html/2410.15195v2).
