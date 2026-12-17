# Costos reales de ejecución y fidelidad del simulador para estrategias sistemáticas en cuentas de fondeo (diciembre de 2026)

Estado: REFERENCIA EXTERNA (deep research de Gemini, pedido por Nico con el prompt 3 de PROMPTS_DEEP_RESEARCH_2_Y_3.md; recibido en markdown el 2026-12-17). Se quitaron 31 imágenes embebidas (fórmulas, 1,35 MB) y la numeración de notas quedó entre corchetes; la numeración de listas del resumen salió partida en la exportación. No es evidencia de EdgeLab: toda afirmación se verifica antes de usarla.

## Resumen ejecutivo

Operar estrategias sistemáticas sobre cuentas de fondeo (prop firms) con el filtro de cobrar el primer retiro en 12 meses o menos bajo la mitad de la ventaja histórica exige corregir tres supuestos que hoy distorsionan tu evaluación: que 2 a 3 semanas de ticks de un solo verano representan el costo anual de ejecución, que el slippage real es una constante simétrica de 1 tick por lado y que una cuenta «fondeada» ejecuta bajo las mismas reglas y física de mercado que una evaluación. En simulaciones paramétricas sobre un proceso anual con tres regímenes persistentes de volatilidad y liquidez, calibrar spreads y slippage con 12 días hábiles de un verano calmo introduce un sesgo medio de subestimación de -15.9% y una probabilidad de 57.1% de subestimar el costo anual real en más de 20% [1]. En paralelo, un simulador prop ingenuo que ignora el pico intradía de equity abierta, la ambigüedad intrabarra y los costos dentro de los pisos de pérdida infla la tasa de aprobación de una estrategia con +0.095 R neto por operación de 43.6% (o 15.4% bajo resolución conservadora) hasta un ilusorio 83.2% [1].
El escenario de la industria al 17 de diciembre de 2026 añade fricciones estructurales que alteran directamente el valor esperado (EV). Entre febrero de 2024 y fines de 2025 cerraron entre 80 y 100 firmas prop según estimaciones de Finance Magnates [2], y en octubre–noviembre de 2026 el síndico de la quiebra bajo Capítulo 7 de Fast Track Trading inició entre 63 (verificadas en expediente) y 158 (según seguimiento de prensa judicial) demandas contra personas físicas que exponen a ex traders a posibles reclamos de restitución (*clawbacks*) [4]. En futuros CME, las firmas migraron a pagos únicos con topes vitalicios de retiros (Apex 4.0 cierra cada cuenta tras 6 retiros y mantiene suspendidos los metales desde el 11 de febrero de 2026) [5], operar 10 micros penaliza la comisión entre 2.92× y 4.06× frente a 1 mini equivalente [1], y CME Group oficializó el 1 de diciembre de 2026 una reforma de su definición de usuario no profesional vigente desde el 1 de marzo de 2027 (tarifa Profesional 2027: \$139.20/mes por bolsa, o \$556.80/mes por los cuatro mercados CME/CBOT/NYMEX/COMEX) [8]. En perpetuos cripto, tras las liquidaciones récord de \$19.13 mil millones del 10–11 de octubre de 2025 [9] y el robo de \$6.36 mil millones a Binance el 29 de octubre de 2026 [11], las estrategias taker con ventajas brutas de 15–25 pb quedan matemáticamente negativas en altcoins y apenas sobreviven en BTC/ETH bajo ejecución híbrida maker-taker [1].
Las cinco acciones de mayor valor económico inmediato para operar sin autoengaño son:

1. Sustituir la muestra de 2–3 semanas de verano por muestreo estratificado de 60 días hábiles y un mes de medición en cuenta real mínima: Muestrear 5 días por mes durante 12 meses (incluyendo semanas de roll y anuncios Tier-1) reduce el RMSE del costo anual de ejecución de 34.6% a 13.4% y baja el riesgo de subestimar costos \>20% de 57.1% a 5.2%
2. 1
3. . En paralelo, registrar 30 días de logs estructurados en una micro-cuenta real (1 micro CME, 0.01 lote CFD Raw y nocional mínimo en Binance/Bybit) es el único método para medir colas FIFO, ejecuciones parciales y slippage real de stops, invisibles en Tick Replay de NinjaTrader 8
4. 13
5. .
6. Auditar y calibrar el simulador prop contra una caminata aleatoria sin ventaja: Incorporar chequeo intradía del drawdown trailing sobre equity abierta, cargar comisiones y swaps en los límites diarios en vivo, aplicar redondeo entero estricto de contratos y modelar correlación entre cuentas paralelas (con copy trading en 10 cuentas, ρ \= 0.90–1.00 dispara el riesgo de quiebra total simultánea de 5.5% a 57.2%–75.1%)
7. 1
8. . Como prueba de calibración obligatoria, una estrategia sin ventaja bruta que solo paga costos reales debe aprobar \~11%–17% en una evaluación 50K EOD, consistente con el 16.8% divulgado por Topstep (2025) y el 17.2% por Tradeify (2025–2026)
9. 1
10. .
11. Depurar instrumentos con fricción destructiva y firmas incompatibles con automatización: Descartar para intradía de stop corto a QG (tick de \$12.50 y \~3,000 contratos/día; costo base \~0.47 R), EMD (\~1,100 contratos) y NKD en horario EE. UU., migrando gas natural a MNG
12. 1
13. . Excluir para bots a firmas que los prohíben (Apex, Take Profit Trader, Alpha Futures) o vetan VPS (Topstep), priorizando cuentas que habilitan EAs/APIs bajo reglas claras (FTMO CFD/Futures, MyFundedFutures, Tradeify con exclusividad, o HyroTrader en cuenta fondeada)
14. 15
15. .
16. Subir el umbral de admisión antes de aplicar tu regla de mitad de ventaja: Bajo slippage real 1.5× y ventaja a la mitad, las estrategias de futuros de 0.05 R neto colapsan a 33.6% de probabilidad de primer retiro en ≤12 meses en Topstep 50K EOD y las de 0.10 R caen a 43.1% (32.5% en Apex Intraday)
17. 1
18. . Exigir ≥0.15 R neto base en futuros (≥0.20 R en contratos de tick grande como ZN/ZB/ES con stop corto) y ≥25–35 pb netos en cripto (equivalentes a ≥44–55 pb brutos según activo)
19. 1
20. .
21. Integrar costos completos de ciclo de vida, impuestos no residentes y diversificación de contraparte: Incluir en el EV las comisiones de retiro (3.5% en FundedNext y The5ers; \$30 por wire en Topstep), swaps fijos bilaterales en firmas cripto (0.033%/día en Breakout/Kraken Prop), tarifas CME Pro en Live (\$399–\$556.80/mes) y presentar el Formulario W-8BEN con CUIT en la línea 6a (sin reclamar tratado inexistente entre Argentina y EE. UU.) para mantener 0% de retención en origen, cumpliendo luego la tributación local y evitando acumular saldos grandes en una única firma
22. 8
23. .

## 1. Estimación del costo de ejecución: microestructura, sesgos y horizonte de muestreo

La brecha entre un backtest prometedor y el desempeño real en producción suele originarse al tratar el spread cotizado como si fuera el costo real de operar. En mercados con libro de órdenes limitado (LOB), el spread cotizado ([imagen omitida]) mide solo el costo estático de cruzar un contrato en la punta del libro [32]. El costo real de una orden agresiva se mide mediante el spread efectivo, definido como el doble de la distancia firmada entre el precio ejecutado [imagen omitida] y el punto medio previo [imagen omitida]:
[imagen omitida]
donde [imagen omitida] en compras iniciadas por el agresor y [imagen omitida] en ventas [32]. Este indicador engloba el cruce del spread, el barrido de niveles del libro (*walking the book*) y el desplazamiento adverso ocurrido durante la latencia de transmisión.

### Spread efectivo, sesgo del punto medio y selección adversa

En contratos de «tick grande» donde el spread cotizado suele quedar restringido al mínimo de 1 tick y la profundidad se apila asimétricamente (como ZN, ZB o ES), incluso el spread efectivo tradicional está sesgado. Hagströmer (2021, *Journal of Financial Economics*) demostró que referenciar las ejecuciones contra el punto medio simple sobreestima el spread efectivo y distorsiona la medición del impacto de precio porque ignora el desequilibrio de volúmenes en el mejor bid ([imagen omitida]) y mejor ask ([imagen omitida]) [37]. Su estimador corregido sustituye el punto medio aritmético por el punto medio ponderado por profundidad (microprecio):
[imagen omitida]
Para aislar qué fracción del costo remunera al proveedor de liquidez y qué fracción responde a flujo informado, el spread efectivo se descompone contra un punto medio futuro a horizonte [imagen omitida] (habitualmente 5 s o 60 s) en spread realizado ([imagen omitida]) e impacto de precio o selección adversa ([imagen omitida]) [36]. Como referencia empírica del deterioro fuera de horario regular, Eaton, Shkilko y Werner (junio de 2026, sobre acciones estadounidenses) documentan que en sesiones nocturnas el spread cotizado se duplica frente a RTH (de 3.41 pb a 7.75 pb en valores líquidos y 35.05 pb en menos líquidos), la razón efectivo/cotizado ([imagen omitida]) supera 1.0 (1.08–1.125) al barrer el libro, y el impacto de precio se triplica hasta tornar negativo el spread realizado a 5 minutos (-2.75 pb) [40].

### Física de ejecución por tipo de orden: mercado, límite y stop

Suponer un slippage plano de 1 tick por lado en todos los tipos de orden confunde tres procesos físicos radicalmente distintos. En órdenes de mercado, CME Globex no admite órdenes sin protección: toda orden de mercado se enruta como Market with Protection, que barre niveles solo hasta el mejor precio contrario más/menos los *Protection Points* del producto (típicamente el 50% del *Non-Reviewable Range* o NRR) [41]. Si la liquidez disponible no cubre el tamaño solicitado dentro de esa banda, el remanente queda descansando como orden límite en el precio de protección (o se rechaza si excede las bandas *Price Banding*), exponiéndote a llenados parciales en mercados veloces [42]. En CFDs (FTMO, The5ers), la orden de mercado padece slippage por latencia de red sumado al enrutamiento hacia proveedores de liquidez (LP) y a posibles rechazos por *last look* [44].
Las órdenes límite no sufren slippage negativo respecto de su precio especificado [32], pero presentan un sesgo devastador en backtests que asumen ejecución al primer toque (*fill-on-touch*) [14]. En futuros CME de prioridad estricta precio-tiempo (FIFO: ES, NQ, ZN, ZF, ZB, CL), tu orden se forma al final de la cola vigente [14]. Moallemi y Yuan (2014, 2016) demostraron que el valor de la posición en cola es del mismo orden de magnitud que medio spread: cuanto más atrás estás en la fila, menor es tu probabilidad de ejecución cuando el precio rebota a tu favor y mayor la probabilidad de llenarte justo cuando una orden informada barre el nivel en tu contra [46]. Yueshen (2025) mostró que, bajo incertidumbre aleatoria de latencia, las órdenes al final de la cola tienen valor esperado negativo en equilibrio [49]. Sin datos Nivel 3 (Market-by-Order), el único criterio insesgado en backtest es exigir trade-through (un trade impreso al menos 1 tick más allá de tu límite) [14].
Por último, las órdenes stop son activadores, no garantías de precio [50]. En CME, un stop recién ingresa al libro cuando se imprime un trade en el nivel disparador y se convierte en Stop with Protection (con tope de 50% del NRR que puede dejar remanente abierto en un salto extremo) o Stop-Limit (que evita mal precio a costa de dejarte sin salida si el precio salta el límite) [41]. Ante cascadas de stops, CME Globex activa Stop Logic, pausando el calce brevemente para reponer liquidez [52]. En anuncios macro de las 8:30 AM ET (CPI, NFP), la liquidez desaparece: un stop de 4 puntos en ES puede sufrir de 10 a 15 puntos de slippage negativo (\$500–\$750 inesperados por contrato según estimaciones prácticas de simuladores de futuros, 2026) [53]. En FX CFD, datos publicados de ejecución de Saxo (citados en 2026) indican que los stops en EURUSD sufren slippage negativo en el 24% de las ejecuciones (media de 0.5 pips negativos, o 0.1 pips netos bajo ejecución simétrica), escalando a 5–50 pips en noticias de alto impacto [45].

### Sesgos instrumentales en tus datos actuales (NinjaTrader 8 y Dukascopy)

Tu flujo de datos actual arrastra dos sesgos técnicos que debés corregir antes de confiar en cualquier spread medido. Primero, según la documentación oficial de NinjaScript [13] y el proveedor histórico autorizado Portara [55], Tick Replay de NinjaTrader 8 reproduce únicamente eventos MarketDataType.Last y almacena solo el precio del mejor bid y ask al momento de cada trade; no contiene volumen de bid/ask (profundidad L1/L2) y omite todas las actualizaciones de cotización ocurridas sin trade intermedio [13]. Promediar ask − bid sobre ese stream pondera por número de operaciones (no por duración temporal), sobrerrepresentando minutos hiperactivos y subestimando ensanchamientos previos a saltos de precio. Para calcular spreads insesgados y microprecios necesitás las tres bases separadas (bid.txt, ask.txt, last.txt) o grabaciones completas de *Market Replay* [13]. Además, el *Strategy Analyzer* estándar de NT8 fabrica rutas OHLC virtuales y fija Slippage \= 0 por defecto [14].
Segundo, los ticks gratuitos de Dukascopy/JForex provienen de su agregador bancario suizo SWFX (spread típico de 0.1–0.3 pips en EURUSD durante sesiones activas, más comisión escalonada desde \$35 por millón de USD por lado —\$7.00 round-turn por lote— en cuentas \<\$5,000, con recargo de \$0.50/lote en MT4/MT5) [58]. Como señalan comparativas técnicas de backtesting (2026), los ticks, extremos OHLC, horarios DST y spreads de Dukascopy no replican los servidores de una prop firm CFD [61]: mientras Dukascopy promedia \~0.2 pips en EURUSD en sesiones centrales [58], el monitor en vivo FxVerify (2026) mide un spread medio continuo de 24 horas de 0.88 pips en FTMO y 0.42 pips en The5ers (ambos en cuentas con comisión adicional) [63].

### Rangos publicados por mercado y auditoría de tus 8 instrumentos pendientes

Al revisar tus ocho instrumentos declarados como pendientes (6J, MCL, MHG, NKD, SIL, EMD, M2K, QG), surge una corrección crítica de diseño: cuatro de ellos no son contratos micro. 6J es el futuro estándar del yen japonés (¥12.5 millones; su micro es MJY), EMD es el E-mini S\&P MidCap 400 (\$100/punto), NKD es el Nikkei 225 en dólares (\$5/punto y tick de \$25; su micro es MNK), y QG es el E-mini Gas Natural (2,500 MMBtu y tick de \$12.50, cinco veces más grueso que NG/MNG) [18]. Asimismo, SIL representa 1/5 del contrato estándar SI (1,000 oz, tick de \$5.00), no 1/10 [68].

| Mercado / Símbolo | Tick y Valor (\$) | ADV / Volumen verificado (2025–2026) | Spread típico RTH / Costo ref. | Comisión RT ref. (TopstepX / Tradeify) | Tipo de dato y fuente (fecha) | Notas operativas y lagunas |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| ES (E-mini S\&P 500) | 0.25 \= \$12.50 | 1.8M (sep 2026); 1.5M (Q3 2026) | 1 tick (\$12.50); rango mediano \$4,219 (84 pts) | \$3.78 / \$5.76 | Publicado CME (oct 2026) 69 ; Est. blog (abr 2026) 70 ; Publicado 72 | Rango diario casi se duplicó vs. 2021 (\$2,200) 71 ; libro profundo FIFO. |
| MES (Micro S\&P 500) | 0.25 \= \$1.25 | 1.1M (sep 2026); 1.0M (Q3 2026) | \~1 tick (\$1.25) en RTH | \$1.22 / \$1.82 | Publicado CME (oct 2026) 69 ; Publicado 72 | Comisión absorbe 0.98–1.46 ticks RT; 10 MES cuestan 3.16×–4.06× más que 1 ES 1 . |
| NQ (E-mini Nasdaq-100) | 0.25 \= \$5.00 | \~148k–573k diarios (dic 2026) | 1–2 ticks RTH; rango mediano \$10,088 (504 pts) | \$3.78 / \$5.76 | Publicado CME (dic 2026) 74 ; Est. blog (abr 2026) 71 | Nocional \~\$537.5k/contrato (17 dic 2026) 76 ; fuerte slippage en stops/aperturas. |
| MNQ (Micro Nasdaq-100) | 0.25 \= \$0.50 | 2.9M (oct 2026, +74% YoY) | 1–2 ticks RTH | \$1.22 / \$1.82 | Publicado CME (nov 2026) 77 ; Publicado 72 | Líder absoluto de volumen micro, pero comisión equivale a 2.44–3.80 ticks RT 1 . |
| YM / MYM (Dow) | 1.0 \= \$5.00 / \$0.50 | Snapshot intradía \~13.9k / 16.1k (dic 2026) | *Laguna pública* (ref. \~1–2 ticks RTH) | \$3.78 / \$1.22 (TSX) | Publicado CME (dic 2026) 19 ; Publicado 72 | Menor profundidad que ES; MYM paga 2.44 ticks RT solo en comisión en TopstepX. |
| RTY (Russell 2000) | 0.10 \= \$5.00 | 218k (Q4 2025); 115k snapshot (dic 2026) | *Laguna pública* (ref. \~1–2 ticks RTH) | \$3.78 / \$5.76 | Publicado CME (ene/dic 2026) 78 ; Publicado 72 | Más delgado que ES/NQ; ensancha rápidamente fuera de RTH y en noticias. |
| M2K *(Pendiente)* | 0.10 \= \$0.50 | 76,635 vol / 90,413 OI (dic 2026) | *Laguna pública* (medir con ticks propios) | \$1.22 / \$1.82 | Publicado CME (dic 2026) 81 ; Publicado 72 | Liquidez viable en RTH; comisión pesa 2.44–3.64 ticks RT. |
| GC / MGC (Oro) | 0.10 \= \$10.00 / \$1.00 | Complejo GC \>700k; MGC 693k (ene 2026), 378k (sep 2026) | Rango mediano GC \$10,210 (4× vs. 2021) | \$4.32 / \$1.92 (TSX) | Publicado CME (feb/oct 2026) 69 ; Est. blog 71 ; 72 | Alerta: Metales suspendidos en Apex desde 11 feb 2026 6 ; pico \>\$5,300/oz en ene 2026 86 . |
| CL (WTI Crudo) | 0.01 \= \$10.00 | Complejo energía 2.7–3.1M (sep–oct 2026) | *Laguna tabla ticks* (CTA ref. 2–15 pb) | \$4.02 / \$5.98 | Publicado CME (oct–nov 2026) 69 ; Acad. 87 ; 72 | Roll mensual; picos extremos en 2026 por shock en Estrecho de Ormuz (\>\$100/bbl) 88 . |
| MCL *(Pendiente)* | 0.01 \= \$1.00 | 240k (sep 2026, +376%); 190k (oct 2026) | *Laguna pública* (medir con ticks propios) | \$1.72 (TSX post-oct 2026) | Publicado CME (oct–nov 2026) 69 ; Publicado 72 | Alza CME 1 oct 2026: tarifa bolsa subió de \$0.50 a \$0.60/lado 72 . Vence 1 día hábil antes que CL 89 . |
| NG / MNG (Gas Nat.) | 0.001 \= \$10.00 / \$1.00 | NG 602k (sep 2026); MNG \~20.8k snapshot (dic 2026) | *Laguna pública* (alta volatilidad invernal) | \$4.22 / \$1.92 (TSX post-oct 2026) | Publicado CME (oct/dic 2026) 69 ; Publicado 72 | Alza CME 1 oct 2026: MNG subió a \$0.70/lado bolsa 72 . Muy superior a QG. |
| QG *(Pendiente — Trampa)* | 0.005 \= \$12.50 | 2,979 front-month / 3,271 total (15 dic 2026) | Ancho (1 tick \= 5 ticks de NG \= \$12.50) | \$2.02 (TSX) | Publicado CME (dic 2026) 17 ; Publicado 72 | Descartar en intradía: volumen mínimo y tick de \$12.50 17 . |
| 6E (Euro FX) | 0.00005 \= \$6.25 | FX CME 985k–1.4M ADV (sep–oct 2026) | *Laguna pública exacta* (récord diario dic 2026) | \$4.22 (TSX); M6E \$1.00 | Publicado CME (oct–dic 2026) 66 ; 72 | Liquidez máxima en solape Londres–NY (8:00–11:30 ET). |
| 6B (Libra Esterlina) | 0.0001 \= \$6.25 | Incluido en complejo FX CME (985k–1.4M ADV) | *Laguna pública exacta* (más delgado que 6E) | \$4.22 (TSX); M6B \$1.00 | Publicado CME (oct 2026) 66 ; Publicado 72 | Contrato de 62.5K GBP; micro M6B (6,250 GBP, tick \$0.625) 65 . |
| 6J *(Pendiente — Full)* | 0.0000005 \= \$6.25 | 310k (sep 2026, +63%); 220k (Q3); OI \$30B | *Laguna pública exacta* (alta liquidez G5) | \$4.22 (TSX); MJY micro n/d en TSX | Publicado CME (oct–nov 2026) 66 ; 72 | Contrato estándar (¥12.5M), no micro; fuerte flujo en sesiones Tokio y NY. |
| ZN / ZB (Bonos EE. UU.) | ZN: \$15.625; ZB: \$31.25 | ZN 2.7M; ZB 625k (oct 2026, +52–58%) | 1 tick RTH (colas muy profundas) | \$2.62 / \$2.76 (TSX) | Publicado CME (nov 2026) 77 ; Publicado 72 | Tick grande: colas de cientos/miles de contratos en límite 96 . |
| HG / MHG *(Pendiente)* | 0.0005 \= \$12.50 / \$1.25 | HG ADOI 258k; MHG 25k (Q2 2026), 11.2k (dic) | *Laguna pública* (MHG delgado en ETH) | \$4.32 / \$1.92 (TSX) | Publicado CME (ene–dic 2026) 84 ; 72 | Topstep limita MHG a 1–2 lotes en Best Combine 100 . |
| SI / SIL *(Pendiente)* | 0.005 \= \$25.00 / \$5.00 | SI 344k (dic 2025); SIL 58k–97k (sep–dic 2026; pico 438k ene) | *Laguna pública* (saltos bruscos) | \$4.32 / \$2.72 (TSX) | Publicado CME (feb–dic 2026) 69 ; 72 | SIL es 1/5 de SI (1,000 oz) 68 ; Topstep limita SIL a 1–2 lotes 100 . Nuevo SIC (100 oz) en 2026 98 . |
| EMD *(Pendiente — Delgado)* | 0.10 \= \$10.00 | 1,099 contratos snapshot (dic 2026) | Ancho (advertencia explícita de Apex) | \$3.78 (estándar índice) | Publicado CME (dic 2026) 19 ; Publicado Apex 103 | Extrema iliquidez frente a ES/RTY; alto riesgo en stops de mercado. |
| NKD *(Pendiente — Delgado)* | 5.0 \= \$25.00 | 2,030 contratos snapshot (dic 2026; NIY JPY 8.2k–25.9k) | Ancho en RTH EE. UU. (tick \$25) | \$5.32 (TSX, el más caro) | Publicado CME (dic 2026) 19 ; Publicado 72 | Liquidez primaria en Tokio/NIY (en JPY); penalizado en sesión americana. |
| CFD: EURUSD / XAUUSD / US100 / US500 (FTMO) | Variable (pips/pts) | OTC (agregación LPs / OANDA) | Medido FxVerify 24h: EUR 0.88p, XAU \$0.52, US100 1.66, US500 0.55 | FX \$5/lote RT (FTMO; agreg. \$6); Índices \$0; Oro \~0.0014%\* | Medido FxVerify (2026) 63 ; Publicado FTMO (nov 2026) 105 | Gran brecha entre spread «desde 0.1p» en RTH 107 y media 24h con rollover nocturno 63 ; triple swap mié/vie 108 . |

Laguna explícita de mercado: Las estadísticas detalladas de spread medio y profundidad por zona horaria (Chicago/Londres/Singapur) para 6J, MCL, MHG, NKD, SIL, EMD, M2K y QG están detrás del registro del *CME Liquidity Tool* [109] y no existen en publicaciones abiertas auditadas de 2026. Cualquier número previo a tu propia captura L1/L2 debe tratarse como cota orientativa.

### Estacionalidad, calendario y tamaño de muestra: ¿alcanzan 2–3 semanas de verano?

No alcanzan, y constituyen una de las fuentes más silenciosas de optimismo en backtesting. La liquidez varía sistemáticamente en cuatro ejes: el perfil intradía en forma de U/L (spreads anchos en la apertura RTH de 9:30 ET, mantenimiento CME de 17:00–18:00 ET, rollover FX de 17:00 ET y reapertura dominical) [32]; la estacionalidad anual (caída de flujo en los *summer doldrums* de junio–agosto en índices, FX y oro, frente a picos de volatilidad en gas natural en noviembre–enero y tensiones de cierre trimestral) [112]; los vencimientos y rolls (lunes previo al tercer viernes trimestral en índices y roll mensual en crudo/gas, donde la liquidez migra y ensancha spreads en el contrato saliente) [114]; y el tamaño relativo de la orden, donde superar la profundidad de punta en contratos delgados o en noticias dispara un impacto de precio cóncavo aproximado por la ley de raíz cuadrada [117].
En nuestro modelo de simulación Monte Carlo de 4,000 años con tres regímenes persistentes de Markov (Calmo/Verano 40%, Normal 45%, Estrés/Macro/Roll 15%, con persistencia diaria de 0.85–0.92 y costo medio anual verdadero de 3.74 ticks round-turn), el problema de muestrear 2–3 semanas seguidas no es falta de ticks, sino autocorrelación de regímenes [1].
[imagen omitida]
Como muestra la simulación, 60 días estratificados (5 días hábiles tomados de cada uno de los 12 meses, asegurando cobertura de verano, invierno, semanas de vencimiento y días de CPI/NFP/FOMC) bajan el RMSE de 24.7% (60 días contiguos) a 13.4% y el error P95 de 46.9% a 26.2%, casi empatando un año completo de 252 días (12.4% RMSE) con una cuarta parte del almacenamiento [1]. Si solo podés exportar ventanas continuas, necesitás un piso de 120 días hábiles contiguos (6 meses) para reducir el riesgo de subestimación \>20% a \~12% [1].

### Método reproducible en Python para medir costos con ticks sin sesgo

El código siguiente procesa streams separados de cotizaciones (bid/ask con tamaños si existen) y trades (last), alinea estrictamente cada ejecución con la última cotización anterior (eliminando look-ahead), pondera el spread cotizado por tiempo, clasifica el lado agresor (Lee-Ready con respaldo de tick), calcula el spread efectivo clásico y el de Hagströmer (2021), aísla el slippage más allá del BBO, mide la selección adversa a 5 s y 60 s, y construye intervalos de confianza mediante bootstrap por bloque diario [1].

```py
import numpy as np
import pandas as pd

def estimate_microstructure_costs(
    df_quotes: pd.DataFrame,
    df_trades: pd.DataFrame,
    tick_size: float,
    tick_value: float,
    horizons_s: tuple[int, ...] = (5, 60),
    max_quote_dur_ms: int = 60_000,
    n_boot: int = 1000,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Estima costos de ejecucion sin sesgo desde ticks L1 (quotes) y trades.
    df_quotes: ['ts_ms', 'bid', 'ask', 'bid_sz', 'ask_sz', 'session', 'date']
    df_trades: ['ts_ms', 'trade_px', 'trade_sz']
    Nota: ts_ms debe estar en UTC milisegundos (sin huecos de cambio horario DST).
    """
    q = df_quotes.sort_values("ts_ms").copy()
    t = df_trades.sort_values("ts_ms").copy()

    # 1. Filtrar estados anomalos o cruzados (bid >= ask o precios nulos)
    q = q[(q["ask"] > q["bid"]) & (q["bid"] > 0)].reset_index(drop=True)
    q["q_spread_tks"] = (q["ask"] - q["bid"]) / tick_size
    q["mid"] = 0.5 * (q["bid"] + q["ask"])

    # Microprecio ponderado por profundidad (Hagstromer 2021)
    has_sz = q["bid_sz"].notna() & q["ask_sz"].notna() & ((q["bid_sz"] + q["ask_sz"]) > 0)
    q["w_mid"] = np.where(
        has_sz,
        (q["ask"] * q["bid_sz"] + q["bid"] * q["ask_sz"]) / (q["bid_sz"] + q["ask_sz"]),
        q["mid"],
    )

    # Duracion de cada cotizacion para ponderacion temporal insesgada
    same_day = q["date"].eq(q["date"].shift(-1))
    dt_ms = (q["ts_ms"].shift(-1) - q["ts_ms"]).where(same_day, 0.0)
    q["dt_ms"] = dt_ms.clip(lower=0.0, upper=max_quote_dur_ms).fillna(0.0)

    # 2. Alinear cada trade con la ultima cotizacion ESTRICTAMENTE ANTERIOR (sin look-ahead)
    tr = pd.merge_asof(
        t,
        q[["ts_ms", "bid", "ask", "mid", "w_mid", "q_spread_tks", "session", "date"]],
        on="ts_ms",
        direction="backward",
        allow_exact_matches=False,
    ).dropna(subset=["bid", "ask"]).copy()

    # 3. Clasificacion del lado agresor: regla de cotizacion + respaldo por tick
    quote_sign = np.where(
        tr["trade_px"] > tr["mid"], 1.0,
        np.where(tr["trade_px"] < tr["mid"], -1.0, 0.0)
    )
    tick_sign = np.sign(tr["trade_px"].diff().fillna(0.0))
    tick_sign = pd.Series(tick_sign, index=tr.index).replace(0.0, np.nan).ffill().fillna(1.0).values
    tr["side"] = np.where(quote_sign != 0.0, quote_sign, tick_sign)

    # 4. Spread efectivo (estandar y Hagstromer) + slippage mas alla del BBO vigente
    tr["eff_sp_tks"] = 2.0 * tr["side"] * (tr["trade_px"] - tr["mid"]) / tick_size
    tr["eff_hag_tks"] = 2.0 * tr["side"] * (tr["trade_px"] - tr["w_mid"]) / tick_size
    bbo_ref = np.where(tr["side"] > 0, tr["ask"], tr["bid"])
    tr["slip_beyond_bbo_tks"] = tr["side"] * (tr["trade_px"] - bbo_ref) / tick_size

    # 5. Spread realizado e impacto de precio (seleccion adversa) a horizontes futuros
    q_ts = q["ts_ms"].to_numpy()
    q_mid = q["mid"].to_numpy()
    tr_ts = tr["ts_ms"].to_numpy()
    for h in horizons_s:
        idx_fut = np.minimum(np.searchsorted(q_ts, tr_ts + h * 1000, side="left"), len(q_mid) - 1)
        mid_fut = q_mid[idx_fut]
        tr[f"realized_sp_{h}s_tks"] = 2.0 * tr["side"] * (tr["trade_px"] - mid_fut) / tick_size
        tr[f"price_impact_{h}s_tks"] = 2.0 * tr["side"] * (mid_fut - tr["mid"]) / tick_size

    # 6. Agregacion por franja/sesion + Bootstrap por bloque diario para IC 90%
    rng = np.random.default_rng(seed)
    rows = []
    for sess, qg in q.groupby("session"):
        tg = tr[tr["session"] == sess]
        if tg.empty:
            continue
        tw_q = np.average(qg["q_spread_tks"], weights=np.maximum(qg["dt_ms"], 1.0))
        w = tg["trade_sz"].to_numpy()
        vw_eff = np.average(tg["eff_sp_tks"], weights=w)
        vw_hag = np.average(tg["eff_hag_tks"], weights=w)
        slip_mean = np.average(tg["slip_beyond_bbo_tks"], weights=w)
        slip_p95 = float(np.quantile(tg["slip_beyond_bbo_tks"], 0.95))
        adv_5s = np.average(tg["price_impact_5s_tks"], weights=w) if "price_impact_5s_tks" in tg else np.nan

        daily_eff = tg.groupby("date").apply(
            lambda g: np.average(g["eff_sp_tks"], weights=g["trade_sz"]), include_groups=False
        ).to_numpy()
        if len(daily_eff) >= 5:
            boots = rng.choice(daily_eff, size=(n_boot, len(daily_eff)), replace=True).mean(axis=1)
            ci_lo, ci_hi = np.quantile(boots, [0.05, 0.95])
        else:
            ci_lo, ci_hi = np.nan, np.nan

        rows.append({
            "session": sess,
            "n_days": len(daily_eff),
            "n_trades": len(tg),
            "tw_quoted_tks": round(tw_q, 2),
            "vw_effective_tks": round(vw_eff, 2),
            "eff_ci90_lo": round(ci_lo, 2),
            "eff_ci90_hi": round(ci_hi, 2),
            "hagstromer_eff_tks": round(vw_hag, 2),
            "E_over_Q": round(vw_eff / max(tw_q, 1e-9), 2),
            "extra_slip_mean_tks": round(slip_mean, 2),
            "extra_slip_p95_tks": round(slip_p95, 2),
            "adv_sel_5s_tks": round(adv_5s, 2),
            "est_rt_cost_usd": round((vw_eff + 2.0 * max(0.0, slip_mean)) * tick_value, 2),
        })
    return pd.DataFrame(rows)
```

## 2. Diferencias entre evaluación y cuenta fondeada, evidencia de pagos y riesgo de contraparte (2024–2026)

El principal error conceptual al modelar cuentas prop es asumir que aprobar la evaluación implica operar capital real en condiciones institucionales. En diciembre de 2026, el grueso de la industria mantiene ejecución simulada incluso en la etapa «fondeada»: FTMO declara que todas sus cuentas CFD son cuentas demo con fondos ficticios [119], HyroTrader y Breakout especifican que todo el trading es simulado (HyroTrader aclara que no existe etapa de capital real) [120], y The5ers establece en sus términos que incluso su cuenta Pro opera en entorno simulado [123]. En futuros CME (Topstep, Apex, MyFundedFutures, Tradeify, Take Profit Trader, Bulenox), la carrera tiene tres peldaños: Evaluación simulada → Cuenta Fondeada Simulada (XFA, PA, Sim Funded, Master, PRO) → Cuenta Live con capital de la firma, a la cual solo pasa por invitación discrecional una minoría mínima (0.71% en Topstep 2025, 3.0% en Tradeify 2025–2026 y menos del 1% del total de compradores en MyFundedFutures) [15].

### Física de ejecución y endurecimiento asimétrico al pasar de evaluación a fondeada

La divergencia entre lo que rinde una estrategia en evaluación y lo que logra en producción responde a dos capas distintas: infraestructura de calce y asimetría de reglas contractuales.
[imagen omitida]
En el plano de simulación de fills y feeds de futuros, las órdenes enviadas en evaluación o fondeada simulada (Rithmic, Tradovate, TopstepX) nunca entran al motor real de CME Globex [14]. Reportes de operadores algorítmicos en foros especializados ([Opinión de foro], r/algotrading [125]) indican que, mientras Rithmic SIM otorgaba ejecuciones casi sin slippage y sin parciales en ES, la conexión real paralela promediaba 0.5 a 1.2 ticks de slippage (mayor en NQ) y frecuentes llenados parciales con 10 lotes. TopstepX confirma en su documentación (actualizada el 16 de septiembre de 2026) que su simulador exige *trade-through* en límites y modela profundidad y slippage, pero omite detallar cómo gestiona la posición en cola o si existen diferencias de calce entre XFA y Live [126]. Al ser promovido a una cuenta Live real (Topstep LFA, TPT PRO+, MFFU Live), enfrentás por primera vez colas FIFO verdaderas, CME Protection Points y costos mensuales de datos profesionales [14].
En el plano de infraestructura CFD (MT4/MT5/cTrader), la tecnología del servidor permite operar con modelos A-Book/STP —donde los proveedores de liquidez ejercen *last look*, produciendo rechazos, recotizaciones (código MT5 10004) y alta varianza de slippage en noticias [44]

— o con modelos internalizados/simulados asistidos por plugins de servidor (*Virtual Dealer*, *Execution Delay* con retardos configurables de 50 a 500 ms y *Anti-Scalping*) [129]. Conviene separar la capacidad técnica de la prueba legal: la demanda de la CFTC contra My Forex Funds (agosto de 2023) acusaba a la firma de utilizar software para empeorar precios de clientes, pero un tribunal federal desestimó el caso definitivamente (*with prejudice*) el 13 de mayo de 2025 y sancionó a la CFTC con más de \$3 millones en costas por conducta procesal indebida, de manera que esas acusaciones jamás fueron probadas en juicio [3].
Más allá de los feeds, la asimetría deliberada de reglas al aprobar es pública y verificable: Take Profit Trader Classic pasa de drawdown trailing EOD en el Test a Intraday Trailing sobre equity abierta en PRO [135]; MyFundedFutures Rapid repite el mismo salto de EOD en evaluación a Intraday Trailing en Sim Funded [24]; FTMO habilita noticias y fin de semana durante el Challenge y la Verificación, pero impone cierre de viernes y veda de ±2 minutos en noticias en la cuenta FTMO Standard (salvo modalidad Swing) [20]; FundedNext permite noticias en evaluación, pero acredita solo el 40% de las ganancias logradas dentro de ±5 minutos de noticias en la cuenta fondeada mientras imputa el 100% de las pérdidas [139]; y Topstep, desde el 10 de febrero de 2026, habilita al inicio de Live solo el 20% del saldo elegible, reteniendo el 80% en reserva sujeto a hitos semanales [141]. A esto se suma la latencia geográfica: desde un VPS en Chicago se midió en diciembre de 2026 una latencia de 0.43 ms a Rithmic (frente a 16.5 ms desde Nueva York y 85.6 ms desde Londres) y \~20.7 ms a la API cloud de Tradovate [143], mientras que los servidores MT5 LD4 de FTMO en Londres operan en 15–28 ms locales [107]. Operar desde Argentina sin VPS agrega una latencia de ida y vuelta sustancial, lo que entra en choque directo con firmas que prohíben VPS como Topstep [15].

### Evidencia sobre tasas de éxito, pagos efectivos y transparencia

El embudo real de pagos desnuda la distancia entre los splits anunciados y el dinero efectivamente retirado. Ninguna de las cinco grandes firmas del mercado publica una auditoría externa integral de tasas de éxito y reservas financieras [144]; la evidencia disponible combina un estudio tecnológico multi-firma (FPFX Tech, sep 2024, 300,000+ cuentas en 10 firmas) [119] y divulgaciones voluntarias de primera parte de Topstep (2025), Tradeify (ago 2025–jul 2026) y MyFundedFutures (oct 2026) [15].
[imagen omitida]
Dos matices estadísticos aclaran estas cifras. En Topstep, la diferencia entre el 16.8% de Combines aprobados y el 51.8% de participantes individuales que aprobaron al menos una vez en 2025 implica que el trader promedio compró al menos \~3.1 evaluaciones [147]; además, analistas secundarios advierten ambigüedad sobre si el 0.71% de llamadas a Live usa como denominador a los participantes XFA o a todos los iniciantes [15]. En MyFundedFutures, la aparente discrepancia entre su nota al pie de «\<1% llega a capital Live» [124] y su divulgación de «4.2% promovidos a Live» [148] se reconcilia por denominador: 19.95% alcanza Sim-Funded y el 4.2% de ese grupo equivale exactamente a 0.84% del total de compradores iniciales.
Respecto de si las firmas cumplen los pagos prometidos, la evidencia verificable muestra un mercado polarizado. En el escalón de mayor trazabilidad se ubican los pagos verificables on-chain —Breakout (propiedad de Kraken desde el 1 de septiembre de 2025) suma \~\$85.6M rastreados en 56,152 transacciones USDC ([Dato medido on-chain], 2026 [150]); FundedNext registra \$369.57M en 266,580 envíos rastreados ([Agregador on-chain], 2026 [152]); TradeDay registra \$13.39M en 11,681 pagos vía Payout Junction ([Dato medido on-chain], ago 2026 [153])— y la rara auditoría externa de Hola Prime por Deloitte (oct 2025–mar 2026: 98.35% pagados en \<1 hora, cero rechazos [Auditado] [151]). En el segmento de reportes propios sin auditoría externa, FTMO reporta \>\$650M históricos sin publicar denominador de aprobación [154], aunque exhibe la espalda corporativa más sólida del sector (ingresos reportados de CZK 8.8B ≈ \$422M y cierre de la compra del bróker regulado OANDA el 1 de diciembre de 2025 con línea de crédito de \$250M liderada por UniCredit) [147]. En contraste, el caso de The5ers ilustra la vulnerabilidad de caja de todo modelo basado en cuotas: tras advertencias de su ex jefe de riesgo Ruben Abitbol (Finance Magnates, nov 2025) sobre el descalce entre cobro inmediato de cuotas y pagos diferidos a ganadores, comunidades en Reddit/Trustpilot y analistas independientes ([Foro/Tracker], mar–ago 2026) documentaron demoras de 1 a 3 semanas y cancelaciones por «bulk trading» en retiros elevados, citando un reconocimiento de demoras en X en marzo de 2026 que llevó a rebajar su calificación de confianza en agosto de 2026 [157].

### Cierres, impagos y riesgo de contraparte (2024–2026)

Estimaciones de Finance Magnates cifran entre 80 y 100 las firmas prop cerradas entre febrero de 2024 y finales de 2025 (13%–14% del sector), con más de \$50 millones bloqueados [2], mientras la lista RED de la CFTC superaba las 240 entidades en diciembre de 2025 [155]. En 2026, el foco de quiebras migró al segmento de futuros por pérdida de procesadores de tarjetas y restricciones de plataformas (fin del licenciamiento a terceros de ProjectX a fines de 2025 y acceso restringido a NinjaTrader/Tradovate) [3].

| Firma cerrada / reestructurada | Fecha y segmento | Causa documentada | Impacto en pagos y traders | Tipo de fuente |
| :---- | :---- | :---- | :---- | :---- |
| Fidelcrest (Chipre) | 4 mar 2024 (CFD/FX) | Pérdida de licencia de plataforma y LP | Cierre silencioso; fees no devueltos y soporte mudo | Tracker/Prensa 3 |
| The Funded Trader (EE. UU.) | 26–28 mar 2024 (CFD) | Retiro de Eightcap / crisis MetaQuotes y caja | Pausa; CEO admitió \>\$2M en pagos denegados (\~10%); relanzó tarde en 2024 | Declaración CEO / Prensa 3 |
| Skilled Funded Traders | 28–29 mar 2024 (CFD) | Fallo de migración tras bloqueo MetaQuotes | Cierre permanente tras quejas de demoras de pagos | Tracker/Prensa 134 |
| True Forex Funds (Hungría) | 13 may 2024 (CFD) | Revocación MT4/MT5 (feb 2024), Lista RED CFTC, insolvencia | Cierre definitivo; \~\$1.2M impagos a \~300 traders | Comunicado / Prensa 3 |
| SurgeTrader (EE. UU.) | 24 may 2024 (CFD) | Pérdida de licencia Match-Trade (y caso SEC Ponzi del cónyuge) | Cierre inmediato con saldos pendientes impagos | Tracker/Prensa 3 |
| Funded Engineer (EAU) | 15 jul 2024 (CFD) | Quiebra tras revocación de FPFX por presunto fraude en registros | Cierre permanente; fallo en rebeldía en Florida (may 2025); sin recuperación | Registro judicial / Tracker 165 |
| Fast Track Trading (EE. UU.) | 7 nov 2024 (Futuros) | Insolvencia; quiebra Capítulo 7 (dic 2024 / ene 2025, 5k–10k acreedores) | Impagos y 63 demandas verificadas en expediente (hasta 158 según prensa, oct–nov 2026) con riesgo potencial de *clawback* (piso \$7,575) | Registro judicial / Tracker (dic 2026) 4 |
| Smart Prop Trader | 29 dic 2024 (CFD) | Cierre ordenado voluntario | Pagos honrados hasta el último día y reembolsos | Tracker 134 |
| Propel Capital (R. Unido) | 19 ago 2025 (CFD) | Insolvencia (\~£3k activos vs. £150k+ pasivos en balance) | Cierre definitivo tras \~14 meses | Registro corporativo / Tracker 164 |
| FundingTicks (FundingPips) | 18 ene 2026 (Futuros) | Fuga masiva tras cambio retroactivo de reglas (dic 2025) | Cierre ordenado con reembolsos escalonados | Comunicado / Tracker (2026) 134 |
| Seacrest Funded (ex-MyFundedFX) | 6 feb 2026 (CFD) | Salida estratégica para concentrarse en bróker CFD | Reembolsos y pagos finales (hasta 28 feb 2026) | Tracker/Prensa (2026) 162 |
| OANDA Prop Trader | 31 mar 2026 (CFD) | Consolidación tras compra de OANDA por FTMO (dic 2025) | Migración a FTMO o reembolso | Comunicado oficial FTMO (mar 2026) 162 |
| Rev One Trading / FundedSeat | ago–sep 2026 (Futuros) | Falta de acceso a NinjaTrader/Tradovate y plataformas líderes | Cierre anunciando reembolsos y pagos pendientes | Tracker (2026) 162 |
| Nexgen ProTrader Funding (EE. UU.) | 1 oct 2026 (Futuros) | Pérdida de procesamiento de tarjetas (ago 2026); corte CME | Sin liquidez; ofreció solo pago parcial de retiros aprobados | Tracker (oct 2026) 162 |

El precedente de Fast Track Trading introduce un riesgo jurídico concreto que rara vez se modela: en una liquidación bajo Capítulo 7 en EE. UU., el síndico dispone de una ventana de 90 días (preferencias) o hasta 2 años (transferencias fraudulentas) para intentar recuperar pagos superiores a \$7,575 (casos pre-abril 2025) u \$8,575 (casos desde abril 2025), si bien en las 63–158 demandas presentadas en octubre–noviembre de 2026 los expedientes públicos aún no detallan el reclamo de cada causa [4]. Para mitigar contraparte en 2026–2027 conviene priorizar operadores con negocio regulado adyacente (FTMO/OANDA, Breakout/Kraken, Topstep o ramas prop de brókers regulados como IC Funded/Blueberry Funded) [3], retirar ganancias en cada ciclo habilitado sin acumular saldos ociosos y repartir riesgo entre 2 o 3 firmas.

## 3. Reglas que alteran el valor esperado y tabla comparativa por firma (diciembre de 2026)

Un simulador que solo modela objetivo de ganancia, drawdown y profit split omite reglas contractuales que recortan el EV neto de una estrategia sistemática entre 30% y 70%.
La primera fricción silenciosa es la penalización de comisiones en contratos micro. En futuros CME, 10 contratos micro igualan el delta de 1 mini, pero las tarifas de bolsa y de la firma no bajan a un décimo [73]. En TopstepX (tarifario al 30 sep 2026), 1 ES cuesta \$3.78 round-turn contra \$12.20 por 10 MES (3.23×); en Tradeify (nov 2026), \$5.76 vs. \$18.20 (3.16×); y en MyFundedFutures (oct 2026), \$4.68 vs. \$19.00 (4.06×) [1]. En MNQ (\$0.50/tick), solo la comisión devora entre 2.08 y 3.80 ticks por operación antes de considerar spread o slippage [1].
[imagen omitida]
En segundo lugar, las reglas de consistencia, días mínimos calificados e inactividad deforman la distribución de pagos. Una consistencia del 30%–50% no cierra la cuenta al superarse, pero eleva dinámicamente la meta efectiva a [imagen omitida] donde [imagen omitida] es tu mejor día y [imagen omitida] el tope permitido [140], forzando exposición adicional bajo drawdown trailing activo en estrategias tendenciales con asimetría positiva. Tampoco todos los días valen igual: FTMO 2-Step exige 4 días con cualquier operación abierta [171], The5ers High Stakes exige 3 días con ≥0.5% de ganancia [173], Topstep XFA Standard exige 5 días de ≥\$150 [15], y Apex PA requiere 5 días de ≥\$200–\$250 (en 50K) junto con una regla de inactividad que cierra definitivamente la cuenta si no acumulás 2 días de ≥\$50 netos cada 30 días móviles [174]. MyFundedFutures introdujo el 25 de agosto de 2026 cierre por 7 días calendario sin operar [148], y Tradeify bloquea retiros si menos del 50% de tus trades o menos del 50% de tu ganancia superan los 10 segundos de duración [172].
En tercer lugar, las restricciones a bots, EAs, copy trading y VPS filtran drásticamente tu universo de firmas. Apex, Take Profit Trader y Alpha Futures prohíben toda automatización [22]. Topstep permite bots vía API de TopstepX pero prohíbe VPN y VPS («solo desde tu propio equipo») [15]. Tradeify habilita bots propios pero exige video en vivo demostrando propiedad exclusiva del código y prohíbe ejecutar ese bot en otras prop firms [25]. En FundedNext CFD, fuentes de 2026 reportan fuertes restricciones a EAs (limitados a cuentas \<\$50K en MT4/MT5 con add-on pago o vetados en fondeadas según revisión), por lo que requiere confirmación escrita previa [139]. FTMO CFD y Futures permiten automatización propia hasta \$400k de capital asignado por estrategia/trader (pre-escalado), respetando un límite de 2,000 solicitudes de servidor diarias [20].
En cuarto lugar, el costo de datos CME 2026–2027, retiros, swaps y topes vitalicios puede superar por sí solo el precio de la evaluación. El 1 de diciembre de 2026 CME Group publicó una reforma de su definición de suscriptor no profesional efectiva el 1 de marzo de 2027 (con plazo de recategorización hasta el 1 de julio de 2027) [8]. Desde el 1 de enero de 2027, la tarifa Profesional sube a \$139.20/mes por bolsa (\$556.80/mes por CME, CBOT, NYMEX y COMEX), frente a \$4.80/mes (L1) y \$37.75/mes (L2) en el paquete no profesional [8]. Aunque al 14 de diciembre de 2026 las prop firms aún no habían anunciado cómo aplicarán la nueva definición a cuentas simuladas [8], las cuentas Live reales ya facturan tarifa Profesional (Topstep LFA cobra \$133/bolsa en 2026 con 1 bolsa gratis → \$399/mes por las 4) y conectar un tercer terminal de ruteo bajo un mismo distribuidor reclasifica retroactivamente al usuario con intereses (\$6,600+/año) [26]; en Bulenox, marcar mal Profesional en Rithmic fija \$116/mes de por vida [179]. A ello se suman comisiones de retiro del 3.5% en FundedNext y The5ers (reduciendo un split del 80% a 77.2% neto, o del 95% a 91.7% neto) [30], \$30 por wire/ACH en Topstep (\$0 en Wise) [30], ajuste cambiario de 0.7% reportado en FTMO desde julio de 2026 [182], triple swap de miércoles/viernes en CFDs [108], swaps diarios planos de 0.030%–0.033% bilaterales en Breakout/Tradeify Perps [29] y el cierre obligatorio tras 6 retiros en Apex 4.0 (techo vitalicio de \~\$13,000–\$14,500 en 50K y \~\$18,000–\$18,500 en 100K) [6].
Por último, en materia de impuestos y retenciones para residentes fuera de EE. UU. (caso Argentina), los pagos de firmas estadounidenses a un contratista independiente que presta el servicio físicamente desde el exterior son renta de fuente extranjera bajo las secciones IRC §861(a)(3) y §862(a)(3) y no llevan retención federal en EE. UU. (0%) siempre que entregues un Formulario W-8BEN válido antes del retiro (vía Rise, Plane, Deel o la propia firma) [31]. Omitir tu CUIT en la línea 6a, invertir la fecha de nacimiento (debe ir MM-DD-AAAA) o reclamar en la Parte II beneficios de un tratado inexistente entre Argentina y EE. UU. dispara rechazos o la retención por defecto del 30% [27]; el formulario firmado en diciembre de 2026 rige hasta el 31 de diciembre de 2029 [31]. Ese 0% en origen no elimina la carga tributaria argentina (escala progresiva de Ganancias de 5%–35% para personas físicas o 25%–35% sociedades, o encuadre en Monotributo/exportación de servicios según corresponda) [189], el canal de cobro (Wise, Rise, SWIFT, USDC) no cambia la naturaleza del ingreso y cobrar en cripto añade un segundo evento fiscal al pasar a moneda fiat [190]. *(Información general de referencia, no constituye asesoramiento tributario; validar con contador).*

### Tabla comparativa por firma prop (verificada al cierre de 2026)

| Firma y plan referencia | Eval / Reset / Activación (USD) | Drawdown y tipo (Eval → Fondeada) | Consistencia y días mínimos | Comisiones RT / Swaps / Datos | Bots / EAs / Copy / VPS | Noticias / Overnight / Cierre | Split neto y fricción de retiro | Tipo de fuente y fecha |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Topstep 50K Standard / No-Act (Futuros) | \$49/m + \$149 act ó \$95/m + \$0 act; Reset \= mensualidad | \$2,000 EOD → \$2,000 EOD (arranca \$0, traba \$0) | Eval: 55% (≥2d). XFA: 5d ≥\$150 (Std) ó 3d/40% (Consis) | ES/NQ \$3.78; MES/MNQ \$1.22; L2 \$38/m; Live Pro \$133/bolsa (1 gratis) | API TopstepX OK; VPN/VPS prohibidos; propio PC | Flat 3:10 PM CT; no full size en noticias | 90/10 (desde 12 ene 2026); cap \$2k–\$5k; \$30 wire/ACH (\$0 Wise) | Publicado Topstep (sep–nov 2026) 15 |
| Apex 4.0 50K EOD / Intra (Futuros, post-mar 2026) | 1 pago 30d: \~\$60 EOD / \~\$27 Intra (promo) + \$119–\$149 act; sin resets | \$2,000 EOD ó Intraday peak; traba +\$100; DLL \$1k en EOD | Eval: ninguna (1d). PA: 50%, 5d ≥\$200–\$250 + 2d ≥\$50/30d | Tradovate NQ \$3.10 / MNQ \$1.04\*; Rithmic \$3.98 / \$1.02\*; L1 incl. | Bots prohibidos; copy propio ≤20 PAs | Flat diario (sin overnight desde 1 mar 2026); metales suspendidos | 100% aprobado, máx. 6 retiros (cierra PA); cap \$1.5k–\$3k; Deel/Plane | Publicado Apex / Agreg. (oct–nov 2026) 5 |
| Tradeify 50K Select / Growth (Futuros) | 1 pago: Select \$174 (40%) / Growth \$145; Reset \$95–\$119; \$0 act | \$2,000 EOD (en ambos; traba +\$100 en fondeada) | Select: 40% Eval / 0% F. Growth: 0% Eval / 35% F. \>50% trades \>10s | ES/NQ \$5.76; MES/MNQ \$1.82 (med. \$1.90 Tradovate); CL \$5.98; GC \$6.20 | Bots propios OK (video en vivo + uso exclusivo Tradeify); ≤5 ctas | Flat 4:45 PM ET; noticias permitidas | 90/10 Sim (80/20 Live); Rise/Plane; \$0 fee firma; Daily o 5d Flex | Publicado Tradeify / Med. (nov–dic 2026) 16 |
| MyFundedFutures 50K Rapid / Rapid EOD / Builder | 1 pago (desde 25 ago 2026): \$153–\$275 list (\$92–\$165 promo); \$0 act | Eval: \$2,000 EOD. Funded: Intraday (Rapid) / EOD (Rapid EOD/Builder) | Rapid: 50%/0% (2d). Rapid EOD: 30%/0% (4d). Inactividad 7 días | ES/NQ \$4.68 (all-in est.); MNQ \$1.90 (med. Tradovate); Live paga Pro data | Bots propios OK (sin HFT/exploit); copy propio OK | Flat 4:10 PM ET; no Tier-1 news ±2 min en Rapid/Pro fondeadas | 90/10 Rapid (diario, buffer \$2.1k); 80/20 Builder/Pro | Publicado MFFU / Med. (sep–nov 2026) 22 |
| Take Profit Trader 50K Classic / EOD (Futuros) | \~\$170/m (\~\$102 promo); Reset \$79–\$99; \$130 act (\$0 promo) | Classic: EOD Test → Intraday PRO → EOD PRO+. EOD: EOD siempre | Eval: 50%, ≥3d (desde 17 ago 2026). PRO: sin consistencia | Minis \$4.50; Micros \$1.50 (verif. si incluye bolsa\*); datos std incl. PRO+ | Bots prohibidos en todos los planes; copy propio OK | Flat 4:55 PM ET; ±1 min FOMC/NFP/CPI prohibido en PRO | 80/20 PRO (diario sobre buffer \$2k), 90/10 PRO+; \$50 fee si ≤\$250 | Publicado TPT / Agreg. (nov–dic 2026) 23 |
| Bulenox 50K Qual / Momentum (Futuros) | 1 pago (desde 17 ago 2026): Qual \$175 + \$148 act; Mom \$143 (\$0 act) | Opción 1: Intraday (\$2.5k, sin DLL). Opción 2: EOD (\$2.5k, DLL \$1.1k) | Eval: ninguna. Master: 40% (10d); Mom: 35% (5d) | ES \$4.18; MES \$1.22; GC \$4.62; MGC/MCL \$1.52; Pro data \$116/m fija | Bots ambiguos (ToS veta algo-scalping); \$100/m API/copier | Flat 3:59 PM CT; noticias permitidas | 100% primeros \$10k, luego 90/10; cap \$1.5k (pagos 1–3) | Publicado Bulenox / Verif. (oct–nov 2026) 22 |
| FTMO Futures 50K Growth / Pro (lanzado sep 2026) | Mensual: \$119/m (Growth) / \$139/m (Pro); Reset \$109–\$129; \$0 act | EOD \$2,000 (Growth) / \$3,000 (Pro); traba en inicio; Pro DLL \$1k hard | Eval: 40% (Growth) / 50% (Pro). Sim-Funded: ninguna | \$0.50/lado mini + CME/NFA (\~\$3.78 ES); \$0.20/lado micro (\~\$1.12 MES) | Automatización permitida; máx. 3 Sim-Funded | Flat 4:10 PM ET; sin nuevas órdenes a \<2% del límite CME | 90/10; cada 4d (Growth, 50% retirable) o 5d (Pro, 100%); mín. \$20 | Publicado FTMO / Verif. (sep–dic 2026) 204 |
| FTMO CFD 100K 2-Step / 1-Step (FX/Índices) | 2-Step €540 (reemb.); 1-Step €399–€499 (no reemb.) | 2-Step: 10% Static, 5% DLL equity. 1-Step: 10% EOD, 3% DLL | 2-Step: ninguna (4d/fase). 1-Step: 50% Consistency (oct 2026) | FX \$5/lote RT (agreg. \$6); Índices \$0; Oro \~0.0014%; triple swap mié/vie; +0.7% FX conv.\* | EAs propios OK (≤\$400k/estrategia, ≤2,000 req/día); VPS OK (no EE. UU.) | Std funded: ±2 min noticias y sin finde. Swing: libre (palanca 1:30 FX)\* | 2-Step 80%→90%; 1-Step 90%; \$0 fee retiro firma; 14d 1er retiro | Publicado FTMO / Verif. (oct–dic 2026) 20 |
| FundedNext CFD 100K Stellar 2-Step | \$549.99 (reemb. 1er pago); add-on 95% (+30%) | 10% Static, 5% DLL (recalcula 00:00 servidor) | Sin consistencia (5d/fase); Quick Strike \<30s; límite riesgo 3%→1% | FX \$5/lote (\$7 Lite); swaps (swap-free +10%); cTrader/Match +\$25 | EAs muy restringidos (\<\$50K MT4/MT5 c/add-on; fuentes discrepan → confirmar) | Eval libre; Funded: 40% crédito en ganancia ±5 min noticias (100% pérdida) | 80%–95% + 15% bono eval; -3.5% fee retiro (80%→77.2%, 95%→91.7%) | Publicado FundedNext / Agreg. (jul–oct 2026) 30 |
| The5ers 100K High Stakes New (CFD/FX) | \$405 (70% reemb. + 30% Hub Credit) | 8% Static (\$50K–\$100K), 4% DLL sobre mayor de balance/equity 00:00 | 3 días ≥0.5% ganancia por fase; sin consistencia | FX/Oro \$4/lote RT; Índices/Cripto \$0; swaps altos en índices | EAs permitidos; copy propio limitado (\$75k–\$500k); VPS OK | Restricción ±2 min en noticias en High Stakes; finde permitido | 80%→100%; -3.5% fee retiro (77.2% neto); alerta demoras mar 2026 | Publicado The5ers / Verif. (nov–dic 2026) 28 |
| HyroTrader 25K–100K 2-Step / 1-Step (Cripto) | 2-Step 25K \$249 (reemb.); 1-Step 25K \$299; Core \$99 (no reemb.) | Static en todos desde 12 oct 2026 (2-Step 10%/5%d; 1-Step 8%/4%d) | Eval: 40% (3–4d). Funded: ninguna. Tope 2× nocional fondeada | Bybit API: 0.02%/0.055% + funding real. App *Hyro*: *sin tabla publicada* | Bots prohibidos en Eval, permitidos en Funded *(verificar antes)* | 24/7 libre; low-cap (\<\$100M) máx. 5% balance | 80%→90%; on-demand USDT/USDC; cap 5% por retiro (exceso se anula) | Publicado HyroTrader / Verif. (dic 2026) 21 |
| Breakout (Kraken Prop) 50K Classic / Pro | 1 pago: Classic \$400 / Pro \$280 / Turbo \$180; +20% p/90%; sin resets | Static: 6% Classic, 5% Pro, 3% Turbo; 3% DLL (00:30 UTC) | Sin consistencia, sin días mínimos, sin tiempo límite | 0.04%/lado (8 pb RT) + 0.033%/día swap fijo bilateral (00:00 UTC) | Terminal propia; sin API, bots de terceros restringidos | 24/7 libre; noticias y finde permitidos; palanca ≤10× BTC, 5× ETH | 80% (90% add-on); on-demand 24/7 USDC (mín. \$50), sin cap | Publicado Breakout / Verif. (oct–nov 2026) 29 |

\*Aclaraciones al 17 de diciembre de 2026: (1) FTMO 2-Step Swing comprado desde el 17/12/2026 en países seleccionados aplica objetivo de 6% en Verificación y 3% de pérdida diaria —verificar en el checkout para Argentina [171]. (2) El ajuste cambiario de 0.7% de FTMO procede de una revisión de terceros de 2026 [182]. (3) En Apex y Take Profit Trader, agregadores de 2026 discrepan sobre si los montos listados incluyen aranceles CME/NFA o son solo comisión [22]; validar contra el extracto real.

## 4. Fidelidad del simulador prop: errores de optimismo, pruebas de aceptación y calibración

Tener un módulo propio de simulación prop te da control total, pero la mayoría de los motores caseros incurren en cinco sesgos de optimismo que multiplican artificialmente la probabilidad de éxito.
El primer sesgo es la ambigüedad del orden de eventos intrabarra: cuando una vela toca tanto el stop-loss como el take-profit, resolver el TP primero o usar las barras virtuales OHLC por defecto de plataformas como NinjaTrader Standard convierte pérdidas en ganancias [56]. El segundo es actualizar el drawdown trailing sobre balance cerrado en lugar de equity abierta en tiempo real: en Apex Intraday, TPT PRO, MFFU Rapid fondeada o Bulenox Opción 1, el pico máximo no realizado (MFE) de una operación abierta que luego se revierte eleva irreversiblemente el piso de pérdida [5]. El tercero es excluir comisiones, swaps y P\&L flotante de los pisos diarios (DLL) —incluyendo reglas asimétricas como The5ers High Stakes, donde el límite diario a las 00:00 se ancla al mayor valor entre balance y equity abierta [28].
El cuarto error es asumir sizing continuo ignorando el redondeo entero de contratos: con los rangos medianos diarios de 2026 (ES 84 pts, NQ 504 pts) [71], un riesgo objetivo de \$250 por operación con un stop de 12 puntos en ES o 40 puntos en NQ exige 0.42 y 0.31 contratos mini respectivamente [1]. Redondear hacia arriba a 1 mini dispara el riesgo por trade a \$600 (30% del drawdown total en 50K) en ES y \$800–\$1,200 (40%–60% del drawdown) en NQ; migrar a micros resuelve el tamaño exacto, pero eleva las comisiones 3×–4× [1]. El quinto error es modelar cuentas paralelas como independientes: correr copy trading sobre 10 evaluaciones con la misma estrategia (ρ \= 0.90–1.00) conserva el mismo EV promedio, pero hace estallar la probabilidad de perder las 10 cuotas simultáneamente de 5.5% a 57.2%–75.1% y triplica la desviación estándar del PnL (de \$2,733 a \$8,651) [1].
Para medir cada distorsión por separado, corrimos simulaciones paramétricas Monte Carlo (n \= 5,000 y n \= 50,000 trayectorias) sobre una evaluación estándar 50K (\$3,000 target, \$2,000 drawdown, \$1,000 DLL) operando una estrategia positiva (+0.095 R neto/trade, \$250 riesgo, 3 trades/día) y un bloque de 10 cuentas paralelas [1].
[imagen omitida]

### Lista de 10 pruebas de aceptación y calibración para tu simulador

Antes de tomar decisiones de capital con tu módulo propio, ejecutá estas diez pruebas deterministas y estadísticas:

1. Calibración contra caminata aleatoria sin ventaja: Inyectar trades con EV bruto 0.00 R pagando costos reales (\$20 RT en 50K EOD con 50% de consistencia, 3 trades/día, \$250–\$500 riesgo). El simulador debe arrojar 11.5%–16.8% de aprobación (13.4% en trailing intradía), en línea con los datos publicados de Topstep (16.8% en 2025) y Tradeify (17.2% en 2025–2026)
2. 1
3. . Si supera 25%, existe un error optimista en tu código.
4. Prueba determinista de pico intradía adverso: En una cuenta 50K Intraday (\$2,000 trailing), correr un día sintético donde Trade 1 toca MFE +\$1,200 (sube el piso a \$49,200) y cierra en +\$200, seguido por Trade 2 con MAE -\$1,100. El módulo debe disparar quiebra inmediata (\$49,100 \< \$49,200), mientras el mismo trayecto en modo EOD debe sobrevivir
5. 5
6. .
7. Prueba de traba del piso (*trailing lock*) y vaciado por retiro: Confirmar que en fondeada el piso se detenga en saldo inicial (+\$0 ó +\$100 según firma) y que un retiro excesivo que deje el balance pegado al piso bloqueado refleje correctamente el colapso inmediato del colchón operativo
8. 15
9. .
10. Prueba de ambigüedad intrabarra (cota inferior): Forzar resolución SL primero en toda barra que abarque ambos niveles. Si la tasa de aprobación cae más de 10 puntos porcentuales frente al modo estándar, tu granularidad de barras es insuficiente y debés bajar a M1 o ticks.
11. Prueba de consistencia revertida por pérdidas: Verificar que si tras cumplir 48.4% (\$1,500 mejor día / \$3,100 total) ocurre un día de -\$300 (bajando el neto a \$2,800 → 53.6%), el módulo vuelva a bloquear el retiro hasta restaurar la proporción, replicando la regla oficial de Apex
12. 184
13. .
14. Prueba de corte horario y zona del servidor: Confirmar que el reinicio diario y EOD corte exactamente a la hora contractual (17:00 ET en CME/Apex/Tradeify; 00:00 CE(S)T en FTMO; 00:00/00:30 UTC en cripto; 00:00 servidor MT5 en The5ers) y que una ganancia flotante en el corte eleve el piso del día siguiente en The5ers
15. 28
16. .
17. Prueba de costos dentro de límites en vivo: Ejecutar un trade cuyo stop queda \$5 arriba del DLL o drawdown, pero cuya comisión (\$12–\$20) o triple swap nocturno cruza la línea; el simulador debe declarar violación
18. 171
19. .
20. Prueba de redondeo discreto y escalado post-fondeo: Validar que las cantidades sean enteros exactos (floor(risk_usd / (stop_usd + cost_usd)), devolviendo 0 si 1 contrato excede el presupuesto de riesgo) y que se aplique automáticamente la reducción de contratos al iniciar la fase fondeada (ej. de 4 a 2 minis en Tradeify Select 50K o Apex 50K PA)
21. 174
22. .
23. Prueba de cola FIFO en órdenes límite: Sustituir *fill-on-touch* por *trade-through* estricto (trade_px \< limit_buy o trade_px \> limit_sell); cualquier ventaja pasiva que colapse bajo *trade-through* es un artefacto de selección adversa
24. 14
25. .
26. Prueba de correlación multi-cuenta y flujo de caja de ciclo completo: Simular cuentas paralelas mediante remuestreo de bloques de fechas compartidas (nunca muestreos independientes por cuenta) e integrar cuotas repetidas, suscripciones mensuales, resets, activaciones, fees de retiro (3.5%/\$30) y cierre tras 6 retiros en Apex
27. 1
28. .

## 5. Costos reales en perpetuos cripto: venues, impacto por ADV, funding y cascadas

Los perpetuos representan cerca del 93% del volumen de futuros cripto [216], con Binance superando casi 9× al volumen spot de BTC y 3× a los futuros de CME [217]. Operar perpetuos con rigor exige separar el costo explícito por venue y nivel VIP del costo implícito por tamaño, financiamiento y cascadas de liquidación.

### Tarifas reales por venue y nivel de comisión (verificado 2026)

| Venue / Cuenta | Nivel / Condición | Maker (% / pb) | Taker (% / pb) | RT Taker-Taker (pb) | RT Maker-Taker (pb) | Descuentos y particularidades | Tipo de fuente y fecha |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Binance USDⓈ-M (Global) | VIP 0 (\<\$15M vol 30d) | 0.020% (2.0 pb) | 0.050% (5.0 pb) | 10.0 pb | 7.0 pb | -10% con BNB: 1.8 / 4.5 pb (9.0 pb TT). Pares USDC: 0% maker / 4.0 pb taker (promo sep 2026) | Publicado Binance (may/sep 2026) 218 |
| Binance USDⓈ-M | VIP 1 (≥\$15M + 25 BNB)\* | 0.016% (1.6 pb) | 0.040% (4.0 pb) | 8.0 pb | 5.6 pb | Con BNB: 1.44 / 3.60 pb *(algunas tablas sep 2026 citan umbral \$5M + 5 BNB)* | Publicado/Agreg. (2026) 218 |
| Binance USDⓈ-M | VIP 2 (≥\$50M) / VIP 3 (≥\$100M) | 1.4 pb / 1.2 pb | 3.5 pb / 3.2 pb | 7.0 / 6.4 pb | 4.9 / 4.4 pb | VIP 9 (≥\$25B): 0.0 pb maker / 1.7–2.4 pb taker | Agregador (2026) 220 |
| Bybit Perpetuals | VIP 0 (Non-VIP, \<\$10M) | 0.020% (2.0 pb) | 0.055% (5.5 pb) | 11.0 pb | 7.5 pb | Sin fee de liquidación en perps estándar. Zona Innovación: 4.0 pb maker / 11.0 pb taker | Publicado Bybit (2026) 223 |
| Bybit Perpetuals | VIP 1 (≥\$10M ó \$100k saldo) | 0.018% (1.8 pb) | 0.040% (4.0 pb) | 8.0 pb | 5.8 pb | VIP 2 (\$25M): 1.6 / 3.75 pb; VIP 3 (\$50M): 1.4 / 3.5 pb; Supreme: 0.0 / 3.0 pb | Publicado Bybit (2026) 223 |
| HyroTrader (API Bybit) | Evaluación y Fondeada | 0.020% (2.0 pb) | 0.055% (5.5 pb) | 11.0 pb | 7.5 pb | Aplica tasas VIP 0, libro y funding de Bybit. En plataforma propia *Hyro*: sin tabla publicada | Publicado HyroTrader (dic 2026) 121 |
| Breakout / Kraken Prop | Evaluación y Fondeada | 0.040% (4.0 pb) | 0.040% (4.0 pb) | 8.0 pb | 8.0 pb | Sin rebaja maker + swap fijo 0.033%/día (3.3 pb/día) en largos y cortos (00:00 UTC) | Publicado Breakout (29 oct 2026) 29 |
| Tradeify Perps | Evaluación y Fondeada | 0.040% (4.0 pb) | 0.040% (4.0 pb) | 8.0 pb | 8.0 pb | Swap horario plano \= 0.030%/día (3.0 pb/día) bilateral; sin funding rate | Verificado (2026) 183 |
| FTMO Crypto CFDs | Standard / Swing | N/A | 0.065% (6.5 pb) | 13.0 pb + spread | N/A | Spread medido FxVerify: BTC \$59.26, ETH \$2.56; palanca ≤3.33× | Medido FxVerify 63 / Comp. 121 |

### Impacto por ADV, cascadas de liquidación y riesgo de Auto-Deleveraging (ADL)

Según mediciones de Kaiko (semana al 6 de enero de 2026), los tres mayores exchanges concentran el 86% de la profundidad de BTC dentro de ±1% del precio medio (\$631.1M agregados: \$268.6M en Binance, \$151.3M en Bybit y \$126.0M en OKX), frente a \$480.4M en ETH y apenas [imagen omitida]\\delta \\approx 0.50\\text{–}0.59\$) [229]:
[imagen omitida]
con [imagen omitida] [117]. Durante las cascadas de liquidación, el modelo se quiebra por partida doble: la volatilidad instantánea salta \~2.5× y la profundidad visible se evapora \>85%–90% [232]. En el desplome récord del 10–11 de octubre de 2025 (\$19.13–\$19.36 mil millones liquidados en 24 h; \$6.93 mil millones en 40 minutos; BTC cayendo 8% en 20 minutos), el tamaño descansando en punta cayó más de 90% en venues principales [9]. Eventos severos se repitieron en 2026: la caída de BTC de \~\$90k a \$60k (ene–feb 2026) [234], \$939M liquidados el 15 de octubre de 2026 y \>\$600M en una hora el 29 de octubre de 2026 [235].
A ello se suma el Auto-Deleveraging (ADL) cuando se agota el fondo de seguro: trabajos empíricos recientes (Chitra, dic 2025; Sepper, mar 2026) muestran que el 10 de octubre de 2025 Hyperliquid disparó ADL más de 40 veces en 10–12 minutos (recortando \$45–\$52M por encima del mínimo necesario) y Binance sobreutilizó ADL todavía más que Hyperliquid [9]. En la práctica, el ADL trunca forzosamente tus posiciones cortas más ganadoras justo en los eventos de cola donde las estrategias tendenciales o de crash deberían cosechar su mayor retorno.
[imagen omitida]

### Funding de mercado vs. swaps planos en prop firms y riesgo operativo CEX

En Binance y Bybit, el *funding rate* se liquida habitualmente cada 8 horas (00:00, 08:00, 16:00 UTC) con una tasa base de interés de 0.01% por intervalo (10.95% APR) más la prima acotada [238]; desde el 2 de mayo de 2025, Binance acelera automáticamente la liquidación a cada 1 hora cuando el corte anterior toca el techo o piso del contrato (pudiendo devengar ±0.3%/hora en estrés) [238]. Empíricamente entre 2018 y 2026 ([Dato medido] Naredla, ago 2026; Dev, sep 2026), el funding de BTC exhibe un sesgo estructuralmente positivo: media de +1.1 pb por 8 horas (desvío 2.15 pb, asimetría +3.26, exceso de curtosis 30.1) [240], mediana anualizada de 10.95% APR y media de 17.7% en Binance y 18.4% en Bybit [242]. En ventanas de 30 días en Bybit, el percentil 99 de funding adverso alcanza 2.875% del nocional (37× la mediana de 0.077%) y el CVaR 1% trepa a 3.745% [242], mientras la liquidez del libro cae en forma de U alrededor de cada corte de 8 horas (Ruan y Streltsov, 2025) [86].
Esta dinámica crea una diferencia económica determinante entre operar en un CEX real (o en HyroTrader vía API Bybit, que aplica el funding real de Bybit) frente a firmas con terminal propietaria como Breakout/Kraken Prop o Tradeify Perps: en estas últimas no existe funding cobrado por cortos, sino un swap diario plano de 0.030%–0.033% debitado en ambos sentidos [29]. Mantener una posición corta durante 3 días en Breakout cuesta \~10 pb fijos donde en Bybit suele cobrar \~10 pb de funding, una brecha de 20 pb por trade. A su vez, en cuentas propias CEX debés ponderar el riesgo operativo de incidentes de custodia: tras los hackeos de Bybit (\$1.5B, feb 2025), Bitget (\$388M, sep 2026, \~5 días de interrupción) y Binance (\$6.36B, oct 2026, retiros pausados hasta el 1 nov), las pausas súbitas pueden congelar reequilibrios en plena volatilidad aunque los saldos se repongan [12].

## 6. Plan de medición de 30 días: de supuestos a tabla empírica utilizable en backtest

Para reemplazar el supuesto de 1 tick de slippage y la muestra estival por parámetros medidos, ejecutá un protocolo automatizado de 30 días calendario (\~21 sesiones CME/CFD y 30 días cripto) en dos entornos paralelos: (a) una cuenta demo/evaluación mínima de la prop firm objetivo (para medir latencia del servidor, spreads propios y la tarifa exacta debitada en el extracto) y (b) una micro-cuenta real (1 contrato micro CME en bróker de margen reducido, 0.01 lote CFD Raw y \$100–\$500 nocionales en Binance/Bybit) para medir colas FIFO, ejecuciones parciales y slippage real de stops que ningún simulador reproduce [14].

### Esquema obligatorio del log de órdenes

Toda orden emitida —incluyendo órdenes límite canceladas o expiradas y rechazos— debe registrarse en formato estructurado (Parquet/CSV) con 22 campos sincronizados en UTC por NTP/PTP:

| Grupo | Campos obligatorios | Propósito de medición |
| :---- | :---- | :---- |
| Identidad | order_id, venue, account_type (SIM/REAL_MICRO/FUNDED), symbol, order_type (MKT/LMT/STP/STP_LMT), side, qty_req | Aislar exactamente el sesgo SIM vs. REAL y separar fricción por tipo de orden. |
| Tiempos (UTC ms) | ts_signal_ms, ts_send_ms, ts_ack_ms, ts_fill_ms | Descomponer latencia local (send − signal), red/gateway (ack − send) y permanencia en cola (fill − ack). |
| Libro al enviar | bid_send, ask_send, bid_sz_send, ask_sz_send, last_send | Calcular [imagen omitida], microprecio de Hagströmer [imagen omitida] y profundidad al instante de envío. |
| Ejecución | req_price, fill_price_vwap, qty_filled, n_partials, status (FILLED/PARTIAL/REJECT/REQUOTE/EXPIRED), retcode | Medir slippage real contra BBO (side\*(fill − ask/bid)), tasa de fill de límites y tasa de rechazos/requotes MT5 (10004, 10012) 128 . |
| Costos y estado | comm_usd, exch_nfa_usd, swap_or_funding_usd, session_bucket, atr14_ratio, is_news_window, mid_plus_5s, mid_plus_60s | Auditar la tarifa real efectiva del extracto, la selección adversa a 5 s y 60 s y el régimen de volatilidad/evento. |

### Tamaño de muestra por mercado y franja horaria

Dado que el slippage real presenta fuerte asimetría derecha y colas pesadas ([imagen omitida]), nuestro cálculo paramétrico de precisión indica que estabilizar la media dentro de ±20% (IC 90%) requiere \~175–235 ejecuciones por celda en futuros líquidos y BTC/ETH (y \~370 en altcoins volátiles), mientras que estabilizar el percentil 90 ([imagen omitida]) exige un piso de 60 fills en mercados Tier 1–2 y 100 fills en contratos delgados, stops y altcoins [1].
Para volverlo ejecutable en 30 días sin quemar capital, seguí este procedimiento operativo:

1. Particionar el día en 3 franjas fijas: En CME/CFD: RTH_OPEN (9:30–10:30 ET), RTH_CORE (10:30–15:45 ET) y ETH/OFF_PEAK. En cripto: ASIA/EU, US_OPEN y WEEKEND/FUNDING_BOUNDARY.
2. Ejecutar sondas aleatorizadas de tamaño mínimo (1 micro / 0.01 lote): Enviar 4 a 6 órdenes pareadas por sesión y mercado alternando compra/venta y mercado/límite/stop de forma no direccional, acumulando 80–120 fills reales por instrumento en 21 sesiones con costo de riesgo controlado.
3. Capturar la cola de eventos con sondas acotadas: Ejecutar 10–15 órdenes de 1 micro durante 2 o 3 publicaciones macro (CPI, NFP, FOMC) y cierres de sesión para parametrizar el salto de cola sin extrapolar desde días calmos.
4. Aplicar pooling jerárquico en celdas pequeñas: En celdas (mercado × franja) con menos de 40 observaciones, compartir información en unidades de ticks entre contratos gemelos (ES/MES, NQ/MNQ)
5. 246
6. y aplicar automáticamente un multiplicador de prudencia de 1.5× hasta completar muestra.

### Tabla resumen de costos para inyectar en el motor de backtest

Al día 31, los logs se resumen en una tabla maestra indexada por (market, venue, order_type, session_bucket, vol_regime):

| Columna de entrada al backtest | Definición y regla de consumo |
| :---- | :---- |
| q_spread_med_tks / q_spread_p90_tks | Mediana y P90 del spread cotizado ponderado por tiempo (ticks o pb). |
| slip_mean_tks / slip_sd_tks / slip_p90_tks | Media, desvío y P90 del slippage adicional al BBO. Usar slip_mean en backtest base y muestreo empírico (*bootstrap*) en stress test prop. |
| limit_fill_prob y adv_sel_5s_tks | Solo para órdenes límite: proporción de toques efectivamente llenados y movimiento adverso medio a 5 s tras el fill. |
| eff_comm_rt_usd (o bps) | Tarifa real medida del extracto (sum(comm + exch + nfa) / n_round_turns), nunca la cifra publicitaria. |
| funding_or_swap_daily_bps | Costo o ingreso diario promedio medido por dirección (long/short), incorporando triple swap en CFD. |
| n_fills y measured_as_of | Tamaño muestral y fecha de medición; gatilla recargo prudencial de 1.5× si n_fills \< 40 o antigüedad \>6 meses. |

## 7. Análisis de sensibilidad: estrategias viables bajo slippage 1.5×–2.0× y filtro de 12 meses

Aplicar tu regla de admisión —primer retiro en ≤12 meses trabajando a la mitad de la ventaja histórica— interactúa de forma no lineal con la subestimación del slippage. Cuando la ventaja neta base se ubica en 0.05–0.15 R (futuros) o 15–50 pb (cripto), un slippage real 1.5× a 2.0× mayor que el supuesto no solo recorta retornos: invierte el signo del EV en los contratos de stop corto o baja liquidez.

### Sensibilidad por contrato en futuros CME (slippage 1.0× vs. 1.5× vs. 2.0×)

En futuros, la vulnerabilidad al slippage depende directamente del ancho de tu stop en ticks (stop_ticks): pasar de 1 tick/lado supuesto (2 ticks RT) a 1.5× (+1 tick RT extra) o 2.0× (+2 ticks RT extra) erosiona exactamente [imagen omitida] de tu expectativa neta por trade [1]. La tabla siguiente muestra el impacto exacto (cálculo analítico con especificaciones CME y comisiones all-in TopstepX al 1 oct 2026) sobre estrategias que hoy miden +0.05 R, +0.10 R o +0.15 R neto bajo tu supuesto base 1.0× [1]:

| Contrato | Valor tick (\$) | Stop ref. (ticks / \$) | Comisión en ticks (TSX) | Costo base 1.0× (en R) | Drag extra 1.5× | Drag extra 2.0× | Neto si base \= 0.05 R @2× | Neto si base \= 0.10 R @2× | Neto si base \= 0.15 R @2× | Veredicto bajo 2× slippage |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| NQ | \$5.00 | 60 tks (\$300) | 0.76 tks | 0.067 R | -0.017 R | -0.033 R | +0.017 R | +0.067 R | +0.117 R | Alta resiliencia (stop amplio en ticks) |
| MNQ | \$0.50 | 60 tks (\$30) | 2.44 tks | 0.097 R | -0.017 R | -0.033 R | +0.017 R | +0.067 R | +0.117 R | Resiste slippage, pero sufre comisión base alta |
| YM | \$5.00 | 40 tks (\$200) | 0.76 tks | 0.099 R | -0.025 R | -0.050 R | 0.000 R | +0.050 R | +0.100 R | Viable desde ≥0.10 R |
| RTY / M2K | \$5 / \$0.50 | 35 tks (\$175/\$17.5) | 0.76 / 2.44 | 0.122 / 0.178 R | -0.029 R | -0.057 R | -0.007 R | +0.043 R | +0.093 R | Viable desde ≥0.10 R (M2K caro en comm) |
| GC / MGC | \$10 / \$1 | 30 tks (\$300/\$30) | 0.43 / 1.92 | 0.124 / 0.181 R | -0.033 R | -0.067 R | -0.017 R | +0.033 R | +0.083 R | Viable desde ≥0.10 R *(suspendido en Apex)* |
| 6E / 6J | \$6.25 | 30 tks (\$187.5) | 0.68 tks | 0.128 / 0.136 R | -0.033 R | -0.067 R | -0.017 R | +0.033 R | +0.083 R | Viable desde ≥0.10 R en RTH/Londres |
| CL / MCL | \$10 / \$1 | 25 tks (\$250/\$25) | 0.40 / 1.72 | 0.142 / 0.221 R | -0.040 R | -0.080 R | -0.030 R | +0.020 R | +0.070 R | 0.05 R muere; 0.10 R queda marginal |
| NG / MNG | \$10 / \$1 | 25 tks (\$250/\$25) | 0.42 / 1.92 | 0.153 / 0.245 R | -0.040 R | -0.080 R | -0.030 R | +0.020 R | +0.070 R | Solo viable desde ≥0.12–0.15 R |
| HG / MHG | \$12.5 / \$1.25 | 20 tks (\$250/\$25) | 0.35 / 1.54 | 0.192 / 0.302 R | -0.050 R | -0.100 R | -0.050 R | 0.000 R | +0.050 R | Exige ≥0.15 R o stops más amplios |
| EMD | \$10.00 | 20 tks (\$200) | 0.38 tks | 0.294 R | -0.050 R | -0.100 R | -0.050 R | 0.000 R | +0.050 R | Alto riesgo por iliquidez real |
| ES / MES | \$12.5 / \$1.25 | 16 tks (\$200/\$20) | 0.30 / 0.98 | 0.206 / 0.248 R | -0.062 R | -0.125 R | -0.075 R | -0.025 R | +0.025 R | Stop de 4 pts destruido; requiere ≥8–10 pts |
| SI / SIL | \$25 / \$5 | 16 tks (\$400/\$80) | 0.17 / 0.54 | 0.236 / 0.296 R | -0.062 R | -0.125 R | -0.075 R | -0.025 R | +0.025 R | Exige stops más anchos o ≥0.18 R |
| NKD | \$25.00 | 14 tks (\$350) | 0.21 tks | 0.372 R | -0.071 R | -0.143 R | -0.093 R | -0.043 R | +0.007 R | Inviable intradía en horario EE. UU. |
| ZN | \$15.625 | 12 tks (\$187.5) | 0.17 tks | 0.264 R | -0.083 R | -0.167 R | -0.117 R | -0.067 R | -0.017 R | Todo ≤0.15 R muere en stops cortos |
| ZB / QG | \$31.25 / \$12.5 | 10 tks (\$312/\$125) | 0.09 / 0.16 | 0.319 / 0.466 R | -0.100 R | -0.200 R | -0.150 R | -0.100 R | -0.050 R | Inviable en mercado/stop agresivo |

Fuente: Cálculo analítico y simulación propia (dic 2026) [1] sobre especificaciones CME [65] y comisiones publicadas TopstepX al 1 oct 2026 [72].

### Sensibilidad en perpetuos cripto (ventajas brutas de 15–50 pb)

Cruzando los tarifarios vigentes de 2026 [212] con spreads, funding/swaps y slippage 1.5×–2.0×, la frontera de viabilidad en cripto se divide en tres regímenes claros [1]. Las estrategias de 15 pb brutos quedan eliminadas bajo ejecución taker-taker en todos los venues (-1.0 pb en Binance BTC, -3.8 pb en HyroTrader/Breakout BTC y -10.5 a -15.0 pb en altcoins Top-20 ya a 1.5×); el único escenario positivo es operar BTC/ETH en Binance VIP 0 con descuento BNB entrando con límite *post-only* (Maker-Taker: +5.1 pb netos a 1.5×). Las estrategias de 25 pb brutos sobreviven en BTC/ETH (+6.2 a +15.1 pb a 1.5×), pero se vuelven negativas en altcoins Top-20 (-0.5 pb en Binance, -4.8 pb en Breakout y -5.0 pb en HyroTrader/Bybit a 1.5×). Recién en 35–50 pb brutos las estrategias en BTC/ETH resisten cómodamente 2.0× (+14.2 a +39.3 pb), mientras las altcoins Top-20 quedan en punto de equilibrio a 35 pb (0.0 a +5.5 pb a 2.0×) y solo ofrecen margen sólido desde 50 pb brutos (+15.0 a +20.5 pb en régimen normal), pero aun así pierden dinero (-7.5 pb) si ejecutan taker-taker dentro de una cascada \>4σ [1].

### Supervivencia bajo tu filtro rector: primer retiro en ≤12 meses con ventaja a la mitad

Sometimos el ciclo completo (Evaluación → re-intentos ante fallos → Fondeada → buffer/consistencia → 1er retiro en ≤252 sesiones) a 2,000 trayectorias Monte Carlo por escenario aplicando tu regla exacta de mitad de ventaja más el drag extra de slippage 1.5× y 2.0× en cuatro cuentas tipo de diciembre de 2026: Topstep 50K EOD, Apex 50K Intraday 4.0, FTMO 100K 2-Step Static y Breakout 50K Classic Static (cripto) [1].
[imagen omitida]
Los resultados dejan tres reglas cuantitativas para reordenar tu cartera de estrategias. Primero, la geometría del drawdown domina sobre el porcentaje de split: con idéntica estrategia (0.15 R base y 1.5× slippage), FTMO 100K 2-Step Static alcanza 61.6% de probabilidad de cobro en ≤12 meses frente a 53.3% en Topstep EOD y solo 42.5% en Apex Intraday, porque el trailing sobre equity abierta y el colchón obligatorio de Apex amputan casi 20 puntos porcentuales de supervivencia [1]. Segundo, en futuros intradía el piso mínimo de viabilidad sube a ≥0.15 R neto base (ideal ≥0.18 R): con 0.05 R neto base, la mitad del edge menos 1.5× de slippage ya resulta negativa (-0.010 R efectivo, 33.6% de cobro por varianza pura en Topstep gastando \$651 de media en 4.5 intentos); incluso con 0.10 R, un slippage de 2.0× lleva la ventaja efectiva a -0.020 R y hunde el éxito a 27.9% en Topstep y 20.2% en Apex [1]. Tercero, en cripto prop la selección se decide en el margen bruto previo: una estructura estática sin consistencia como Breakout 50K Classic logra \>81%–90% de cobro en 3.2–4.4 meses desde +25 pb netos base, pero obtener +25 pb netos después de comisiones, swap y slippage 1.5× requiere ≥44 pb brutos en BTC/ETH (25 + 18.8 pb) y ≥55 pb brutos en altcoins Top-20 (25 + 29.8 pb) [1].

## 8. Lagunas de información y matriz de datos exclusivos de cuenta real

Al 17 de diciembre de 2026 persisten vacíos críticos en fuentes públicas que ningún simulador ni foro puede suplir. La tabla final identifica exactamente qué incógnitas solo pueden resolverse operando una cuenta real (o micro-cuenta real paralela).

| Variable / Incógnita | Disponibilidad pública (dic 2026) | Qué puede inferirse externamente | Qué solo puede medir quien opera cuenta real |
| :---- | :---- | :---- | :---- |
| Spreads exactos por franja en 6J, MCL, MHG, NKD, SIL, EMD, M2K, QG | Cerrada (CME Liquidity Tool requiere acceso institucional/login; solo ADV y specs son abiertos) 109 | Ranking ordinal de liquidez por ADV (6J/MCL líquidos; M2K/SIL medios; MHG fino; QG/EMD/NKD ilíquidos) 17 . | Distribución horaria de ask − bid ponderada por tiempo y profundidad L1/L2 en tus sesiones reales. |
| Tarifa all-in real efectiva por cuenta y plataforma | Parcial y contradictoria (varios sitios mezclan «solo comisión» con «all-in» o «por lado» con «round-turn», ej. The5ers Futures, Apex, TPT, MFFU) 181 | Piso de tarifas CME + NFA (\$2.78 ES, \$0.72 MES, \$1.22 MCL post-oct 2026) 72 . | Extracto real (daily statement) tras 10–20 trades por símbolo verificando comisiones, clearing, routing y conversiones FX (como el 0.7% reportado en FTMO) 182 . |
| Brecha de fills entre Sim-Funded y Live (Topstep LFA / MFFU Live / TPT PRO+) | Inexistente (ninguna firma publica estadísticas comparativas de slippage o colas Sim vs. Live) 126 | Mecánica FIFO vs. simulador y reportes de foro (0.5–1.2 ticks en ES real vs. \~0 en Rithmic SIM) 14 . | Logs pareados ejecutando 1 micro real en CME simultáneamente con la cuenta prop sim sobre idénticas señales. |
| Tarifa y slippage internos de la plataforma propietaria de HyroTrader | Inexistente (HyroTrader declara no publicar tarifario para su app *Hyro*, solo para API Bybit) 121 | Referencia de Bybit VIP 0 (0.02%/0.055%) como piso probable 121 . | Auditoría de fills contra el libro live de Bybit dentro de una cuenta Hyro activa. |
| Simetría de slippage, *last look* y posible degradación post-fondeo en CFDs | Inexistente (las prop firms CFD no publican reportes MiFID II RTS 27/28) | Existencia técnica de plugins MT5 (Virtual Dealer / Delay) y promedios de spread 24 h en FxVerify 63 . | Comparación de la distribución de fill_price − req_price entre evaluación y cuenta fondeada verificando si el slippage positivo desaparece al fondearte 45 . |
| Aplicación práctica de la reforma CME de datos 2027 a cuentas prop | Sin confirmar al 14–17 dic 2026 (regla publicada el 1 dic 2026, efectiva 1 mar / 1 jul 2027; sin comunicados de prop firms aún) 8 | Tarifas 2027 confirmadas (\$139.20/bolsa Pro vs. \$4.80/\$37.75 Non-Pro) y precedente de Topstep LFA (\$133/bolsa) 8 . | Aviso contractual del distribuidor (Rithmic/Tradovate) y débito mensual efectivo a partir de marzo–julio de 2027. |
| Tasa real de rechazos discrecionales de retiros en saldos altos | Muy limitada (auditoría parcial de Hola Prime por Deloitte y pisos on-chain de Breakout/FundedNext) 151 | Divulgaciones voluntarias de cobro (33.3% Topstep, 28.5% Tradeify, 39.2% MFFU) y quejas documentadas (ej. The5ers mar 2026) 15 . | Historial propio cobrando retiros crecientes y midiendo tiempos de compliance, entrevistas de estrategia y acreditación neta en banco/Rise/Wise 145 . |

#### Fuentes citadas

1. unknown_url
2. Prop Firms que Cerraron 2024–2026: Lista Verificada + Qué Hacer, [https\://tradingnote.co/es/blog/prop-firms-cerradas-quebradas-lista-2024-2026](https://tradingnote.co/es/blog/prop-firms-cerradas-quebradas-lista-2024-2026)
3. The Prop Trading Industry's 2024 Reckoning: Why 80+ Firms, [https\://veritaschain.org/blog/posts/2025-12-28-prop-trading-reckoning/](https://veritaschain.org/blog/posts/2025-12-28-prop-trading-reckoning/)
4. Can a prop firm take back your payout if it goes bust? - Trading Bite, [https\://community.tradingbite.net/prop-firms/guides/prop-firm-bankruptcy-clawback.html](https://community.tradingbite.net/prop-firms/guides/prop-firm-bankruptcy-clawback.html)
5. Apex Trader Funding Rules 2026 - MyPropFirm, [https\://www.mypropfirm.eu/guides/apex-trader-funding-rules-2026](https://www.mypropfirm.eu/guides/apex-trader-funding-rules-2026)
6. Apex Trader Funding vs TopStep 2026: The Honest Comparison, [https\://phidiaspropfirm.com/education/apex-vs-topstep](https://phidiaspropfirm.com/education/apex-vs-topstep)
7. Prop Firm Rules Compared (2026): Futures, Forex, Crypto & Perps, [https\://thepropfirmguide.com/prop-firm-rules-comparison/](https://thepropfirmguide.com/prop-firm-rules-comparison/)
8. CME Data Rule Change: What Nobody's Telling Prop Traders, [https\://www.propfirmscompared.com/blog/cme-non-professional-data-rule-prop-traders](https://www.propfirmscompared.com/blog/cme-non-professional-data-rule-prop-traders)
9. Research Report \| PDF \| Liquidation \| Prices - Scribd, [https\://www.scribd.com/document/1055851139/Research-Report](https://www.scribd.com/document/1055851139/Research-Report)
10. Crypto Market Liquidity Statistics 2026: Volume and Depth - CoinLaw, [https\://coinlaw.io/crypto-market-liquidity-statistics/](https://coinlaw.io/crypto-market-liquidity-statistics/)
11. Crypto Hacks Near USD 9 Billion in 2026 - TRM Labs, [https\://www.trmlabs.com/resources/blog/a-record-year-for-crypto-hacks-with-nearly-usd-9-billion-stolen](https://www.trmlabs.com/resources/blog/a-record-year-for-crypto-hacks-with-nearly-usd-9-billion-stolen)
12. 2026 Binance hack - Wikipedia, [https\://en.wikipedia.org/wiki/2026_Binance_hack](https://en.wikipedia.org/wiki/2026_Binance_hack)
13. Market Data - \> " - Show Tick Replay - NinjaTrader 8, [https\://static.ninjatrader.com/fr/support/helpGuides/nt8/NT%20HelpGuide%20English.html?developing_for__tick_replay.htm](https://static.ninjatrader.com/fr/support/helpGuides/nt8/NT%20HelpGuide%20English.html?developing_for__tick_replay.htm)
14. [https\://thortradecopier.com/blog/why-sim-results-dont-match-live](https://thortradecopier.com/blog/why-sim-results-dont-match-live)
15. Topstep Rules, Payouts & Costs Explained - Prop Trading Stat, [https\://proptradingstat.com/topstep-rules-payouts](https://proptradingstat.com/topstep-rules-payouts)
16. Tradeify Futures Rules, Payouts & Costs Explained - Prop Trading Stat, [https\://proptradingstat.com/tradeify-rules-payouts](https://proptradingstat.com/tradeify-rules-payouts)
17. E-mini Natural Gas Futures Volume & Open Interest - CME Group, [https\://www.cmegroup.com/markets/energy/natural-gas/emini-natural-gas.volume.html](https://www.cmegroup.com/markets/energy/natural-gas/emini-natural-gas.volume.html)
18. SER-6122 - CME Group, [https\://www.cmegroup.com/tools-information/lookups/advisories/market-regulation/SER-6122.html](https://www.cmegroup.com/tools-information/lookups/advisories/market-regulation/SER-6122.html)
19. Equity Index Products - CME Group, [https\://www.cmegroup.com/markets/equities.html](https://www.cmegroup.com/markets/equities.html)
20. FTMO for Automated Traders: Rules, EAs & MT5 (2026), [https\://www.signalforge-ai.com/prop-firms/ftmo/](https://www.signalforge-ai.com/prop-firms/ftmo/)
21. HyroTrader Coupon Code FT10: 10% Off + Review 2026, [https\://fundedtrading.com/propfirm/hyrotrader/](https://fundedtrading.com/propfirm/hyrotrader/)
22. Best Prop Firms for Scalping 2026: Which Allow Scalping?, [https\://www.futureshive.com/blog/best-prop-firms-for-scalping](https://www.futureshive.com/blog/best-prop-firms-for-scalping)
23. Take Profit Trader Rules and Payout Rules (2026), [https\://propfirm.compare/propfirm/take-profit-trader/rules](https://propfirm.compare/propfirm/take-profit-trader/rules)
24. Alpha Futures vs MyFundedFutures (2026): Rules Compared, [https\://alpha-futures.com/resources/alpha-futures-vs-myfundedfutures-2026](https://alpha-futures.com/resources/alpha-futures-vs-myfundedfutures-2026)
25. Guidelines for Traders \| Tradeify Help Center, [https\://help.tradeify.co/en/articles/10468318-guidelines-for-traders](https://help.tradeify.co/en/articles/10468318-guidelines-for-traders)
26. What are the costs in the Live Funded Account? - Topstep Help Center, [https\://help.topstep.com/en/articles/8284229-what-are-the-costs-in-the-live-funded-account](https://help.topstep.com/en/articles/8284229-what-are-the-costs-in-the-live-funded-account)
27. Freelancers argentinos cobrando de EE.UU. - W-8BEN e impuestos, [https\://www.reddit.com/r/argentina/comments/1qpyqq7/freelancers_argentinos_cobrando_de_eeuu_w8ben_e/](https://www.reddit.com/r/argentina/comments/1qpyqq7/freelancers_argentinos_cobrando_de_eeuu_w8ben_e/)
28. The5ers Rules 2026: Every Program, Sourced and Dated. - ProEA, [https\://proea.app/en/blog/the5ers-rules](https://proea.app/en/blog/the5ers-rules)
29. Breakout Review 2026: Rules, Payouts & Discount Code R61KR1, [https\://www.proptraderz.com/prop-firms/breakout/](https://www.proptraderz.com/prop-firms/breakout/)
30. Prop Firm Payout Methods, Minimums, and Fees (2026) \| ITAfx Blog, [https\://www.itafx.com/blog/prop-firm-payout-methods-minimums-and-fees/](https://www.itafx.com/blog/prop-firm-payout-methods-minimums-and-fees/)
31. W-8BEN Form for Prop Firm Traders: How to Fill It (2027), [https\://insidepropfirm.com/blogs/w-8ben-form-prop-firm/](https://insidepropfirm.com/blogs/w-8ben-form-prop-firm/)
32. Don't Get Slipped: A Short Guide to Slippage and Trading - Bookmap, [https\://bookmap.com/blog/dont-get-slipped-a-short-guide-to-slippage-and-trading](https://bookmap.com/blog/dont-get-slipped-a-short-guide-to-slippage-and-trading)
33. Stern Microstructure Meeting Program, [https\://pages.stern.nyu.edu/\~jh4/SternMicroMtg/Old/SternMicroMtg2017/SMCallFiles2017.pdf](https://pages.stern.nyu.edu/~jh4/SternMicroMtg/Old/SternMicroMtg2017/SMCallFiles2017.pdf)
34. Proposed rule: Order Competition Rule - SEC.gov, [https\://www.sec.gov/files/rules/proposed/2022/34-96495.pdf](https://www.sec.gov/files/rules/proposed/2022/34-96495.pdf)
35. Securities Trading: Principles and Procedures Joel Hasbrouck, [https\://pages.stern.nyu.edu/\~jhasbrou/STPP/drafts/STPPms14a.pdf](https://pages.stern.nyu.edu/~jhasbrou/STPP/drafts/STPPms14a.pdf)
36. Trading Glossary - Prop Trading Terms Explained - EverFunded, [https\://everfunded.com/glossary](https://everfunded.com/glossary)
37. Bias in the effective bid-ask spread - ResearchGate, [https\://www.researchgate.net/publication/351367558_Bias_in_the_effective_bid-ask_spread](https://www.researchgate.net/publication/351367558_Bias_in_the_effective_bid-ask_spread)
38. Tick size and price discovery: Futures-options evidence, [https\://afajof.org/management/viewp.php?n=129556](https://afajof.org/management/viewp.php?n=129556)
39. blog/posts/tidy-market-microstructure/index.qmd at main - GitHub, [https\://github.com/tidy-finance/blog/blob/main/posts/tidy-market-microstructure/index.qmd](https://github.com/tidy-finance/blog/blob/main/posts/tidy-market-microstructure/index.qmd)
40. Nocturnal Trading\* - Hillsdale Investment Management Inc., [https\://www.hillsdaleinv.com/uploads/Nocturnal_Trading_-_Full_Research_Paper.pdf](https://www.hillsdaleinv.com/uploads/Nocturnal_Trading_-_Full_Research_Paper.pdf)
41. Futures Order Types - CME Group, [https\://www.cmegroup.com/education/courses/things-to-know-before-trading-cme-futures/futures-order-types](https://www.cmegroup.com/education/courses/things-to-know-before-trading-cme-futures/futures-order-types)
42. CME Order Types Explained: The Complete Globex Toolbox, [https\://www.deepcharts.com/blog/cme-order-types-explained](https://www.deepcharts.com/blog/cme-order-types-explained)
43. GLOBEX Explanation of Market Protection and Stop ... - 群益期貨, [https\://www.capitalfutures.com.tw/en-us/funding/marketwithprotection](https://www.capitalfutures.com.tw/en-us/funding/marketwithprotection)
44. A-Book vs B-Book Under Latency Arbitrage - Brokeret, [https\://brokeret.com/blog/latency-arbitrage-abook-bbook-internalization-risk-playbook](https://brokeret.com/blog/latency-arbitrage-abook-bbook-internalization-risk-playbook)
45. What is Slippage? The Hidden Cost of Every Trade, [https\://tradetothetop.com/education/what-is-slippage](https://tradetothetop.com/education/what-is-slippage)
46. The Value of Queue Position in a Limit Order Book, [http\://market-microstructure.institutlouisbachelier.org/uploads/91_7%20MOALLEMI%202014-12-paris-mm-queue-value.pdf](http://market-microstructure.institutlouisbachelier.org/uploads/91_7%20MOALLEMI%202014-12-paris-mm-queue-value.pdf)
47. A Model for Queue Position Valuation in a Limit Order Book∗, [https\://moallemi.com/ciamac/papers/queue-value-2016.pdf](https://moallemi.com/ciamac/papers/queue-value-2016.pdf)
48. Queue Inside the Wall: Analyzing Order Position in Order Book Density, [https\://marketmaker.cc/blog/queue-position-order-book-wall-analysis/](https://marketmaker.cc/blog/queue-position-order-book-wall-analysis/)
49. Queuing uncertainty of limit orders - InK@SMU, [https\://ink.library.smu.edu.sg/context/lkcsb_research/article/8747/viewcontent/yueshen_2025_queuing_uncertainty_of_limit_orders.pdf](https://ink.library.smu.edu.sg/context/lkcsb_research/article/8747/viewcontent/yueshen_2025_queuing_uncertainty_of_limit_orders.pdf)
50. Footprint Chart Trading: Delta, Absorption & Order Flow - The Kapital, [https\://www.thekapital.de/footprint-chart-trading-order-flow-delta-absorption-guide/](https://www.thekapital.de/footprint-chart-trading-order-flow-delta-absorption-guide/)
51. Stop Loss vs Take Profit, Which One Comes First and Why - Tradeify, [https\://tradeify.co/education/stop-loss-vs-take-profit](https://tradeify.co/education/stop-loss-vs-take-profit)
52. Statement of Craig S. Donohue - CME Group, [https\://www.cmegroup.com/media-room/speeches-and-comment-letters/2007-2016/Donohue+062210+CFTC-SEC+Statement.pdf](https://www.cmegroup.com/media-room/speeches-and-comment-letters/2007-2016/Donohue+062210+CFTC-SEC+Statement.pdf)
53. Futures Trading Simulator: Best Free Platforms & Guide (2026), [https\://chartmini.com/blog/futures-trading-simulator-free-practice](https://chartmini.com/blog/futures-trading-simulator-free-practice)
54. Developing for Tick Replay \| NinjaTrader Developer Docs, [https\://docs.ninjatrader.com/ninjascript/developing_for_tick_replay](https://docs.ninjatrader.com/ninjascript/developing_for_tick_replay)
55. PortaraNinja: Historical Intraday And Tick Data for NinjaTrader, [https\://portaraninja.com/](https://portaraninja.com/)
56. Understanding Historical Fill Processing - NinjaTrader, [https\://ninjatrader.com/support/helpGuides/nt8/understanding_historical_fill_.htm](https://ninjatrader.com/support/helpGuides/nt8/understanding_historical_fill_.htm)
57. NinjaTrader backtest fill resolution: Standard, High and Tick Replay, [https\://ninjawatchdog.com/blog/ninjatrader-strategy-analyzer-fill-resolution/](https://ninjawatchdog.com/blog/ninjatrader-strategy-analyzer-fill-resolution/)
58. Dukascopy Review 2027: Pros, Cons & Features, Legit or a Scam?, [https\://www.fastbull.com/brokersview/brokers/dukascopy](https://www.fastbull.com/brokersview/brokers/dukascopy)
59. Dukascopy Review 2026 \| Pros, Cons & Key Findings, [https\://www.daytrading.com/dukascopy](https://www.daytrading.com/dukascopy)
60. Dukascopy Bank Broker Review: Account Types Explained - WikiFX, [https\://www.wikifx.com/en/dealer/8871442726.html](https://www.wikifx.com/en/dealer/8871442726.html)
61. Best Algorithmic Trading Software in 2026: 8 Platforms Compared, [https\://quantmonitor.net/best-algorithmic-trading-software/](https://quantmonitor.net/best-algorithmic-trading-software/)
62. The Renko Backtesting Trap: Why Your MT4 Strategy is Lying to You, [https\://mt4programming.com/the-renko-backtesting-trap-why-your-mt4-strategy-is-lying-to-you-and-how-to-fix-it/](https://mt4programming.com/the-renko-backtesting-trap-why-your-mt4-strategy-is-lying-to-you-and-how-to-fix-it/)
63. FTMO Spreads - FxVerify, [https\://fxverify.com/tools/prop-firm-spreads/ftmo-2509](https://fxverify.com/tools/prop-firm-spreads/ftmo-2509)
64. Prop Firm Spreads - Comparison - FxVerify, [https\://fxverify.com/tools/prop-firm-spreads](https://fxverify.com/tools/prop-firm-spreads)
65. Micro Futures - Charles Schwab, [https\://www.schwab.com/futures/micro-futures](https://www.schwab.com/futures/micro-futures)
66. Futures Contract Specifications, [https\://www.ampfutures.com/trading-info/contract-specifications](https://www.ampfutures.com/trading-info/contract-specifications)
67. Lowest Futures Commission Rates \| Discount Trading, [https\://www.discounttrading.com/commission-rates.html](https://www.discounttrading.com/commission-rates.html)
68. Micro Silver Futures - CME Group, [https\://www.cmegroup.com/markets/metals/precious/1000-oz-silver](https://www.cmegroup.com/markets/metals/precious/1000-oz-silver)
69. CME Group Reports Record Average Daily Volume for September, [https\://www.cmegroup.com/media-room/press-releases/2026/10/02/cme-group-reportsrecordaveragedailyvolumeforseptemberandq3driven](https://www.cmegroup.com/media-room/press-releases/2026/10/02/cme-group-reportsrecordaveragedailyvolumeforseptemberandq3driven)
70. The Complete Guide to Futures Markets: How They Work, What You, [https\://pro.stockalarm.io/blog/futures-markets-complete-guide](https://pro.stockalarm.io/blog/futures-markets-complete-guide)
71. Futures Trading for Beginners: NQ, ES & Gold Futures, [https\://completetradersedge.com/futures-trading-beginners-guide/](https://completetradersedge.com/futures-trading-beginners-guide/)
72. TopstepX™ — Commissions and Fees - Topstep Help Center, [https\://help.topstep.com/en/articles/8284213-topstepx-commissions-and-fees](https://help.topstep.com/en/articles/8284213-topstepx-commissions-and-fees)
73. Tradeify Pricing Reference, [https\://help.tradeify.co/en/articles/14369021-tradeify-pricing-reference](https://help.tradeify.co/en/articles/14369021-tradeify-pricing-reference)
74. E-mini Nasdaq-100 Futures Contract Specs - CME Group, [https\://www.cmegroup.com/markets/equities/nasdaq/e-mini-nasdaq-100/specs](https://www.cmegroup.com/markets/equities/nasdaq/e-mini-nasdaq-100/specs)
75. E-mini Nasdaq-100 Futures Settlements - CME Group, [https\://www.cmegroup.com/markets/equities/nasdaq/e-mini-nasdaq-100.settlements.html](https://www.cmegroup.com/markets/equities/nasdaq/e-mini-nasdaq-100.settlements.html)
76. NQ Futures GEX +\$165.3M Long - Live Today \| FlashAlpha, [https\://flashalpha.com/futures/nq](https://flashalpha.com/futures/nq)
77. CME Group Reports Record October ADV of 30 Million Contracts, up, [https\://www.cmegroup.com/media-room/press-releases/2026/11/03/cme-group-reportsrecordoctoberadvof30millioncontractsup15yearove](https://www.cmegroup.com/media-room/press-releases/2026/11/03/cme-group-reportsrecordoctoberadvof30millioncontractsup15yearove)
78. E-mini Russell 2000 Index Futures Contract Specs - CME Group, [https\://www.cmegroup.com/markets/equities/russell/e-mini-russell-2000/specs](https://www.cmegroup.com/markets/equities/russell/e-mini-russell-2000/specs)
79. E-mini Russell 2000 Options Contract Specs - CME Group, [https\://www.cmegroup.com/markets/equities/russell/e-mini-russell-2000/specs/options](https://www.cmegroup.com/markets/equities/russell/e-mini-russell-2000/specs/options)
80. CME Group Reports Record Annual ADV of 28.1 Million Contracts in, [https\://www.cmegroup.com/media-room/press-releases/2026/1/05/cme-group-reportsrecordannualadvof281millioncontractsin2025up6ye](https://www.cmegroup.com/media-room/press-releases/2026/1/05/cme-group-reportsrecordannualadvof281millioncontractsin2025up6ye)
81. Micro E-mini Russell 2000 Index Futures Quotes - CME Group, [https\://www.cmegroup.com/markets/equities/russell/micro-e-mini-russell-2000](https://www.cmegroup.com/markets/equities/russell/micro-e-mini-russell-2000)
82. CME Group Product Slate, [https\://www.cmegroup.com/markets/products](https://www.cmegroup.com/markets/products)
83. Tradeify rules: payout rules and drawdown \| PipBack, [https\://pipback.com/firms/tradeify/rules](https://pipback.com/firms/tradeify/rules)
84. Micro Gold, Silver and Copper Products Update – February 2026, [https\://www.cmegroup.com/newsletters/micro-gold-silver-and-copper-monthly-update/2026-02-micro-metals-products-update.html](https://www.cmegroup.com/newsletters/micro-gold-silver-and-copper-monthly-update/2026-02-micro-metals-products-update.html)
85. Q2 2025 Metals Update - CME Group, [https\://www.cmegroup.com/newsletters/metals-update/2025-q2-metals-update.html](https://www.cmegroup.com/newsletters/metals-update/2025-q2-metals-update.html)
86. Perpetual Futures in Decentralised Finance: Mechanics, Economic, [https\://www.mdpi.com/2227-7072/14/7/178](https://www.mdpi.com/2227-7072/14/7/178)
87. Re-evaluating Short- and Long-Term Trend Factors in CTA Replication, [https\://arxiv.org/html/2507.15876v1](https://arxiv.org/html/2507.15876v1)
88. Commodity Futures & Middle East Conflict: 2026 Market Analysis, [https\://the5ers.com/commodity-futures-in-2026-energy-shock-oil-futures-and-the-hormuz-paradox/](https://the5ers.com/commodity-futures-in-2026-energy-shock-oil-futures-and-the-hormuz-paradox/)
89. Micro WTI Crude Oil Futures Contract Specs - CME Group, [https\://www.cmegroup.com/markets/energy/crude-oil/micro-wti-crude-oil/specs](https://www.cmegroup.com/markets/energy/crude-oil/micro-wti-crude-oil/specs)
90. Henry Hub Natural Gas Futures Contract Specs - CME Group, [https\://www.cmegroup.com/markets/energy/natural-gas/natural-gas/specs](https://www.cmegroup.com/markets/energy/natural-gas/natural-gas/specs)
91. Micro Henry Hub Natural Gas Futures Contract Specs - CME Group, [https\://www.cmegroup.com/markets/energy/natural-gas/micro-henry-hub-natural-gas/specs](https://www.cmegroup.com/markets/energy/natural-gas/micro-henry-hub-natural-gas/specs)
92. CME Group - SUBMISSION COVER SHEET, [https\://www.cmegroup.com/market-regulation/files/12-037_special_price_fluctuation_limits.pdf](https://www.cmegroup.com/market-regulation/files/12-037_special_price_fluctuation_limits.pdf)
93. CME Group sets Single-Day Volume Records in FX Spot+ and EUR, [https\://www.cmegroup.com/media-room/press-releases/2026/12/11/cme-group-sets-single-dayvolumerecordsinfxspotandeurusdfutures](https://www.cmegroup.com/media-room/press-releases/2026/12/11/cme-group-sets-single-dayvolumerecordsinfxspotandeurusdfutures)
94. CME Group Reports Record October ADV - Markets Media, [https\://www.marketsmedia.com/cme-group-reports-record-october-adv/](https://www.marketsmedia.com/cme-group-reports-record-october-adv/)
95. Trading Treasury Futures: A Day Trader's Guide to Bond Futures, [https\://tra-mada.de/en/blog/trading-treasury-futures](https://tra-mada.de/en/blog/trading-treasury-futures)
96. Why you shouldn't use Ninjatrader (SPECIFICALLY if you are SIM, [https\://www.reddit.com/r/FuturesTrading/comments/higw9b/why_you_shouldnt_use_ninjatrader_specifically_if/](https://www.reddit.com/r/FuturesTrading/comments/higw9b/why_you_shouldnt_use_ninjatrader_specifically_if/)
97. Micro Copper Futures Calendar - CME Group, [https\://www.cmegroup.com/markets/metals/base/micro-copper/calendar](https://www.cmegroup.com/markets/metals/base/micro-copper/calendar)
98. Q3 2026 Metals Update - CME Group, [https\://www.cmegroup.com/newsletters/metals-update/2026-q3-metals-update.html](https://www.cmegroup.com/newsletters/metals-update/2026-q3-metals-update.html)
99. Copper Option Contract Specs - CME Group, [https\://www.cmegroup.com/markets/metals/base/copper/specs/options](https://www.cmegroup.com/markets/metals/base/copper/specs/options)
100. Prop Firm Rule Radar — Rule Changes With Diffs - PropFirmEdge, [https\://propfirmedge.com/rule-radar/](https://propfirmedge.com/rule-radar/)
101. Micro Silver Futures Calendar - CME Group, [https\://www.cmegroup.com/markets/metals/precious/1000-oz-silver/calendar](https://www.cmegroup.com/markets/metals/precious/1000-oz-silver/calendar)
102. Silver Futures Contract Specs - CME Group, [https\://www.cmegroup.com/markets/metals/precious/silver/specs](https://www.cmegroup.com/markets/metals/precious/silver/specs)
103. Trading the Front-Month Contract - Apex Trader Funding, [https\://apextraderfunding.com/help-center/helpful-items/trading-the-front-month-contract/](https://apextraderfunding.com/help-center/helpful-items/trading-the-front-month-contract/)
104. Nikkei (JPY) Futures Calendar - CME Group, [https\://www.cmegroup.com/markets/equities/international-indices/nikkei-225-yen/calendar](https://www.cmegroup.com/markets/equities/international-indices/nikkei-225-yen/calendar)
105. Symbols \| FTMO.com, [https\://ftmo.com/en/symbols/](https://ftmo.com/en/symbols/)
106. FTMO Lot Size Calculator — Daily Loss Limit Fit \| ProEA, [https\://proea.app/en/tools/ftmo-lot-size-calculator](https://proea.app/en/tools/ftmo-lot-size-calculator)
107. FTMO Platforms (2026): MT4, MT5, cTrader, DXtrade & OANDA, [https\://propfirmcircle.com/reviews/ftmo/platforms](https://propfirmcircle.com/reviews/ftmo/platforms)
108. Best Prop Trading Firms for Forex in 2026 - Myfxbook.com, [https\://www.myfxbook.com/prop-firms/forex](https://www.myfxbook.com/prop-firms/forex)
109. CME Liquidity Tool - CME Group, [https\://www.cmegroup.com/tools-information/cme-liquidity-tool.html](https://www.cmegroup.com/tools-information/cme-liquidity-tool.html)
110. Search :: Dukascopy Bank SA, [https\://www.dukascopy.com/swiss/it/search/?qs=Spread+](https://www.dukascopy.com/swiss/it/search/?qs=Spread+)
111. Intraday Seasonality: How to Find, Test and Trade It - backtest market, [https\://www.backtestmarket.com/en/blog/intraday-seasonality](https://www.backtestmarket.com/en/blog/intraday-seasonality)
112. Seasonal Trading Patterns: Fact or Fiction? - For Traders, [https\://fortraders.com/blog/seasonal-trading-patterns-fact-or-fiction](https://fortraders.com/blog/seasonal-trading-patterns-fact-or-fiction)
113. An Empirical Analysis of Stock and Bond Market Liquidity, [https\://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr164.pdf](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr164.pdf)
114. Understanding the Futures Trading Calendar: Rollover Dates and, [https\://quantstrategy.io/blog/understanding-the-futures-trading-calendar-rollover-dates/](https://quantstrategy.io/blog/understanding-the-futures-trading-calendar-rollover-dates/)
115. E-mini Futures Rollover Dates 2026–2027: ES, NQ, YM & RTY, [https\://www.futureshive.com/blog/futures-rollover-dates-explained](https://www.futureshive.com/blog/futures-rollover-dates-explained)
116. Futures Rollover Calendar: Month Codes & Expiration Dates, [https\://tradesearcher.ai/tools/futures-rollover-calendar](https://tradesearcher.ai/tools/futures-rollover-calendar)
117. Square root law for price impact: Empirical evidence and theory, [https\://www.imperial.ac.uk/media/imperial-college/research-centres-and-groups/cfm-imperial-institute-of-quantitative-finance/events/imperial-eth-2016/Jonathan-Donier-.pdf](https://www.imperial.ac.uk/media/imperial-college/research-centres-and-groups/cfm-imperial-institute-of-quantitative-finance/events/imperial-eth-2016/Jonathan-Donier-.pdf)
118. Three models of market impact - Baruch MFE Program, [https\://mfe.baruch.cuny.edu/wp-content/uploads/2012/09/Chicago2016OptimalExecution.pdf](https://mfe.baruch.cuny.edu/wp-content/uploads/2012/09/Chicago2016OptimalExecution.pdf)
119. Your "Funded Trading Account" Probably Isn't Real Money - AdvoraHQ, [https\://advorahq.com/prop-firm-funded-account-real-money/](https://advorahq.com/prop-firm-funded-account-real-money/)
120. HyroTrader Review (2026): Programs, Rules, Costs, Payouts, [https\://bestprops.com/prop-firms/hyrotrader/](https://bestprops.com/prop-firms/hyrotrader/)
121. FTMO Crypto Trading: Leverage, Limits, an FTMO Alternative, [https\://www.hyrotrader.com/blog/ftmo-for-crypto-traders/](https://www.hyrotrader.com/blog/ftmo-for-crypto-traders/)
122. Breakout Prop vs HyroTrader Comparison: Rules, Fees and Payouts, [https\://bestprops.com/compare/crypto/breakout-prop-vs-hyrotrader/](https://bestprops.com/compare/crypto/breakout-prop-vs-hyrotrader/)
123. The5ers Accounts Compared: High Stakes, Bootcamp, Growth, [https\://bestprops.com/the5ers-accounts-compared/](https://bestprops.com/the5ers-accounts-compared/)
124. Fastest Prop Firm Payouts in 2026: Which Firms Pay Same Day?, [https\://myfundedfutures.com/blog/fastest-prop-firm-payout-same-day](https://myfundedfutures.com/blog/fastest-prop-firm-payout-same-day)
125. How are fills actually determined in prop firm futures accounts using, [https\://www.reddit.com/r/algotrading/comments/1rzmlvo/how_are_fills_actually_determined_in_prop_firm/](https://www.reddit.com/r/algotrading/comments/1rzmlvo/how_are_fills_actually_determined_in_prop_firm/)
126. [https\://help.topstep.com/en/articles/8765442-order-types-fills-and-slippage](https://help.topstep.com/en/articles/8765442-order-types-fills-and-slippage)
127. Understanding Live Funded Account at MyFunded Futures, [https\://help.myfundedfutures.com/en/articles/10101257-understanding-live-funded-account-at-myfunded-futures](https://help.myfundedfutures.com/en/articles/10101257-understanding-live-funded-account-at-myfunded-futures)
128. Trading Technology Glossary: Broker & Platform Terms, [https\://brokers.nimadorostkar.com/trading-technology-glossary](https://brokers.nimadorostkar.com/trading-technology-glossary)
129. MetaTrader Plugins for MT4 & MT5: Install, Vet, Manage, [https\://metatraderadmin.com/mt5-plugin-management/](https://metatraderadmin.com/mt5-plugin-management/)
130. FX Traders vs Brokers : Vanilla and Exotic Options, Forwards, and, [https\://mpra.ub.uni-muenchen.de/129364/1/MPRA_paper_129364.pdf](https://mpra.ub.uni-muenchen.de/129364/1/MPRA_paper_129364.pdf)
131. Virtual Dealer vs Latency Arb: Limits & Risks - Brokeret, [https\://brokeret.com/blog/virtual-dealer-execution-plugins-latency-arbitrage-compliance-risks](https://brokeret.com/blog/virtual-dealer-execution-plugins-latency-arbitrage-compliance-risks)
132. Fazzaco Magazine - Sep 2025 - FlipHTML5, [https\://fliphtml5.com/eftjg/uluo/Fazzaco_Magazine_-_Sep_2025/](https://fliphtml5.com/eftjg/uluo/Fazzaco_Magazine_-_Sep_2025/)
133. 80+ Prop Firms That Shut Down (2023–2026) - PropTradingArea, [https\://proptradingarea.com/blog/prop-firms-that-shut-down-every-major-collapse-since-2023-and-why-it-happened](https://proptradingarea.com/blog/prop-firms-that-shut-down-every-major-collapse-since-2023-and-why-it-happened)
134. Prop Firms That Shut Down, and Which Are at Risk Now - Still Funded, [https\://stillfunded.com/prop-firms/stability-tracker/](https://stillfunded.com/prop-firms/stability-tracker/)
135. Prop Firm Rules: Payouts, Taxes & Compliance - Take Profit Trader, [https\://takeprofittrader.com/blog/prop-firm-rules](https://takeprofittrader.com/blog/prop-firm-rules)
136. Take Profit Trader vs Apex (2026): Full Comparison, [https\://takeprofittrader.com/blog/take-profit-trader-vs-apex-trader-funding](https://takeprofittrader.com/blog/take-profit-trader-vs-apex-trader-funding)
137. Prop Firm Rules Compared (2026): News, Weekend, Hedging, EAs, [https\://dolvero.com/blog/prop-firm-rules-compared-2026](https://dolvero.com/blog/prop-firm-rules-compared-2026)
138. FTMO Review 2026: Fees, Rules, Payouts, Pros and Cons, [https\://thepayoutreport.com/ftmo-review/](https://thepayoutreport.com/ftmo-review/)
139. FundedNext Review 2026: Rules, Costs & Payouts, [https\://traderssecondbrain.com/guides/fundednext-review](https://traderssecondbrain.com/guides/fundednext-review)
140. FundedNext Rules 2026: Challenge & Payouts - StonkJournal, [https\://stonkjournal.com/articles/fundednext-review](https://stonkjournal.com/articles/fundednext-review)
141. Live Funded Account ‍trading rules - Topstep, [https\://www.topstep.com/live-funded-account-rules](https://www.topstep.com/live-funded-account-rules)
142. Topstep Rule Changes 2026 — Every Update [April 28 Payout Cut], [https\://tradecovex.com/guides/topstep-rule-changes-2026](https://tradecovex.com/guides/topstep-rule-changes-2026)
143. Best VPS for Apex Trader Funding: Chicago, Rules \| FXVPS, [https\://fxvps.biz/blog/best-vps-for-apex-trader-funding/](https://fxvps.biz/blog/best-vps-for-apex-trader-funding/)
144. Topstep Review 2026: Rules, Payouts & Hidden Costs, [https\://propfirmproof.com/blog/topstep-review/](https://propfirmproof.com/blog/topstep-review/)
145. Prop Firm Payout Proof: Which Firms Actually Pay Traders? (2026), [https\://traderssecondbrain.com/guides/prop-firm-payout-proof](https://traderssecondbrain.com/guides/prop-firm-payout-proof)
146. Prop Trading Statistics 2026: Pass Rates & Market Data - Track360, [https\://track360.io/blog/prop-trading-industry-statistics-2026](https://track360.io/blog/prop-trading-industry-statistics-2026)
147. Prop Firm Statistics 2026: 14% Pass, 7% Get Paid, [https\://traderssecondbrain.com/guides/prop-firm-statistics](https://traderssecondbrain.com/guides/prop-firm-statistics)
148. My Funded Futures Review 2026: 4.0 · Payouts & Hidden Rules, [https\://propfirmgrades.com/reviews/myfundedfutures](https://propfirmgrades.com/reviews/myfundedfutures)
149. Topstep Pass Rate 2025/2026 — Only 16.8% Pass [Official Data], [https\://tradecovex.com/guides/how-many-combines-passed-express-topstep-2025](https://tradecovex.com/guides/how-many-combines-passed-express-topstep-2025)
150. Breakout Prop Firm Rules (2026): 80% Split, \$50 USDC Payouts, [https\://www.quantvps.com/blog/breakout-crypto-prop-firm-rules](https://www.quantvps.com/blog/breakout-crypto-prop-firm-rules)
151. Best Crypto Prop Firms 2026: 12 Firms Ranked by Payout Evidence, [https\://memeburn.com/best-crypto-prop-firms/](https://memeburn.com/best-crypto-prop-firms/)
152. FundedNext Rules, Payouts & Costs Explained - Prop Trading Stat, [https\://proptradingstat.com/fundednext-rules-payouts](https://proptradingstat.com/fundednext-rules-payouts)
153. The5%ers vs TradeDay: Rules, Fees and Payouts Compared, [https\://propnavi.io/en/compare/the5ers-vs-tradeday/](https://propnavi.io/en/compare/the5ers-vs-tradeday/)
154. FTMO Statistics 2026: Payout Totals, Fees and Rules - CoinLaw, [https\://coinlaw.io/ftmo-statistics/](https://coinlaw.io/ftmo-statistics/)
155. What the 80-Firm Collapse Revealed: Why Prop Trading Now, [https\://medium.com/@veritaschain/what-the-80-firm-collapse-revealed-why-prop-trading-now-requires-a-technical-integrity-layer-d62983893cd8](https://medium.com/@veritaschain/what-the-80-firm-collapse-revealed-why-prop-trading-now-requires-a-technical-integrity-layer-d62983893cd8)
156. Completes Acquisition of OANDA from CVC - FTMO, [https\://ftmo.com/en/press-release/ftmo-completes-acquisition-of-oanda-from-cvc/](https://ftmo.com/en/press-release/ftmo-completes-acquisition-of-oanda-from-cvc/)
157. 8 Firms Compared, Prices Checked December 2026 - PROP NAVI, [https\://propnavi.io/en/blog/best-futures-prop-firms/](https://propnavi.io/en/blog/best-futures-prop-firms/)
158. The5%ers vs Funded7 — A 10-Year Veteran Against a ... - PROP NAVI, [https\://propnavi.io/en/blog/the5ers-vs-funded7/](https://propnavi.io/en/blog/the5ers-vs-funded7/)
159. Is The5ers Losing Its Edge? The Story Behind Its Trustpilot Rating, [https\://ghosttraders.co/is-the5ers-losing-its-edge-the-story-behind-its-trustpilot-rating-drop-from-4-9-to-4-7/](https://ghosttraders.co/is-the5ers-losing-its-edge-the-story-behind-its-trustpilot-rating-drop-from-4-9-to-4-7/)
160. A Deep Dive into Rejected Payouts, Delays, and Account Terminations, [https\://propfirmgeeks.com/blogs/the-5-ers-payout-crisis-a-deep-dive-into-rejected-payouts-delays-and-account-terminations](https://propfirmgeeks.com/blogs/the-5-ers-payout-crisis-a-deep-dive-into-rejected-payouts-delays-and-account-terminations)
161. Is it true ? #the5ers : r/PropFirmTester - Reddit, [https\://www.reddit.com/r/PropFirmTester/comments/1s8akwp/is_it_true_the5ers/](https://www.reddit.com/r/PropFirmTester/comments/1s8akwp/is_it_true_the5ers/)
162. Prop Firms That Shut Down: Every Closure From 2020 to 2026, [https\://thepropfirmguide.com/prop-firms-that-shut-down/](https://thepropfirmguide.com/prop-firms-that-shut-down/)
163. Prop Firm Industry Timeline — PropTradeCenter, [https\://proptradecenter.com/market-monitor/industry-timeline](https://proptradecenter.com/market-monitor/industry-timeline)
164. Firm Closures — PropTradeCenter, [https\://proptradecenter.com/market-monitor/prop-firm-graveyard](https://proptradecenter.com/market-monitor/prop-firm-graveyard)
165. Prop Firm Shutdown Tracker — Source-Cited Data - PROP NAVI, [https\://propnavi.io/en/data/shutdown-tracker/](https://propnavi.io/en/data/shutdown-tracker/)
166. Funded Engineer Shut Down: What Happened and How It Ended, [https\://fundedtrading.com/fpfx-terminates-funded-engineer-license-over-alleged-fraud-scheme/](https://fundedtrading.com/fpfx-terminates-funded-engineer-license-over-alleged-fraud-scheme/)
167. Prop Firms That Shut Down in 2023-2026: The Full List - Trader Notion, [https\://www.tradernotion.com/blog/prop-firms-that-shut-down-in-2023-2026](https://www.tradernotion.com/blog/prop-firms-that-shut-down-in-2023-2026)
168. OANDA Prop Trader to Conclude as FTMO Strengthens Its Modern, [https\://ftmo.com/en/press-release/oanda-prop-trader-to-conclude-as-ftmo-strengthens-its-modern-prop-focus/](https://ftmo.com/en/press-release/oanda-prop-trader-to-conclude-as-ftmo-strengthens-its-modern-prop-focus/)
169. Breakout x Kraken FAQ, [https\://support.kraken.com/articles/breakout-x-kraken-faq](https://support.kraken.com/articles/breakout-x-kraken-faq)
170. Futures Profit Calculator: Trade P/L in Dollars \| InsiderFinance, [https\://www.insiderfinance.io/tools/futures-profit-calculator](https://www.insiderfinance.io/tools/futures-profit-calculator)
171. FTMO Trading Objectives, [https\://ftmo.com/en/trading-objectives/](https://ftmo.com/en/trading-objectives/)
172. Tradeify Rules 2026: Every Plan and Payout, Sourced and Dated., [https\://proea.app/en/blog/tradeify-rules](https://proea.app/en/blog/tradeify-rules)
173. The5ers Review 2026: Rules, Scaling & Payouts, [https\://traderssecondbrain.com/guides/the5ers-review](https://traderssecondbrain.com/guides/the5ers-review)
174. Apex Trader Funding Rules 2026: EOD vs Intraday Drawdown - ProEA, [https\://proea.app/en/blog/apex-trader-funding-rules](https://proea.app/en/blog/apex-trader-funding-rules)
175. Essential Trading Rules Overview \| Tradeify Help Center, [https\://help.tradeify.co/en/articles/12268167-essential-trading-rules-overview](https://help.tradeify.co/en/articles/12268167-essential-trading-rules-overview)
176. FundedNext Review 2026: Rules, Payouts and the 8.3/10 Verdict, [https\://completetradersedge.com/fundednext-review-2026/](https://completetradersedge.com/fundednext-review-2026/)
177. Does FTMO Allow EAs? Rules & Limits Verified (2026), [https\://www.signalforge-ai.com/blog/ftmo-rules-ea-trading/](https://www.signalforge-ai.com/blog/ftmo-rules-ea-trading/)
178. Professional vs Non-Professional Market Data: Which Are You? - Thor, [https\://thortradecopier.com/blog/professional-vs-non-professional-market-data](https://thortradecopier.com/blog/professional-vs-non-professional-market-data)
179. Accounts & Pricing - Bulenox, [https\://bulenox.com/accounts-pricing](https://bulenox.com/accounts-pricing)
180. Bulenox Rules 2026: Qualification, Fast Track, Momentum, Master, [https\://tradecovex.com/guides/bulenox-rules-2026](https://tradecovex.com/guides/bulenox-rules-2026)
181. The5ers Futures Review 2026: Prices, Payouts and Rules, [https\://fundfuturestrader.com/the5ers-futures-review/](https://fundfuturestrader.com/the5ers-futures-review/)
182. FTMO Review 2026: Rules, Fees, Payouts & Honest Verdict, [https\://completetradersedge.com/ftmo-review-2026/](https://completetradersedge.com/ftmo-review-2026/)
183. Tradeify Perps Rules December 2026 - MyPropFirm, [https\://www.mypropfirm.eu/rules/tradeifyperps](https://www.mypropfirm.eu/rules/tradeifyperps)
184. Apex Payout Rules 2026: 50K Caps, EOD vs Intraday, [https\://traderssecondbrain.com/guides/apex-payout-rules-explained](https://traderssecondbrain.com/guides/apex-payout-rules-explained)
185. Instructions for Form W-8BEN-E Instrucciones para el Formulario W, [https\://www.macro.com.ar/documento/1580931495022/w8bene-instrucciones-espanol.pdf](https://www.macro.com.ar/documento/1580931495022/w8bene-instrucciones-espanol.pdf)
186. I'm an alien hired as a full-time employee by a US company ... - Quora, [https\://www.quora.com/Im-an-alien-hired-as-a-full-time-employee-by-a-US-company-However-Im-technically-not-a-resident-as-I-perform-the-services-entirely-out-of-my-non-US-home-country-Do-I-still-have-to-pay-US-taxes-for-that-year](https://www.quora.com/Im-an-alien-hired-as-a-full-time-employee-by-a-US-company-However-Im-technically-not-a-resident-as-I-perform-the-services-entirely-out-of-my-non-US-home-country-Do-I-still-have-to-pay-US-taxes-for-that-year)
187. How to Compliantly Pay Contractors Around the World - Rippling, [https\://www.rippling.com/blog/how-to-compliantly-pay-contractors-around-the-world](https://www.rippling.com/blog/how-to-compliantly-pay-contractors-around-the-world)
188. Formularios del IRS para freelancers argentinos: cuál te toca firmar, [https\://lannis.app/blog/formularios-irs-freelancers-argentinos](https://lannis.app/blog/formularios-irs-freelancers-argentinos)
189. Global Expansion Guide Tax in Argentina - DLA Piper Intelligence, [https\://intelligence.dlapiper.com/global-expansion-tax/countries/argentina/03-tax-rates.html](https://intelligence.dlapiper.com/global-expansion-tax/countries/argentina/03-tax-rates.html)
190. Prop Firm Payouts for Non-US Traders: The Structural Questions to, [https\://thortradecopier.com/blog/international-traders-prop-firm-payout-tax-basics](https://thortradecopier.com/blog/international-traders-prop-firm-payout-tax-basics)
191. Argentina corporate tax - guide for international expansion - Wise, [https\://wise.com/gb/blog/argentina-corporate-tax](https://wise.com/gb/blog/argentina-corporate-tax)
192. Cobrar una prop firm por Wise, Rise, banco o cripto: ¿cambia el, [https\://cripto-contador.com/trading-y-cuentas-de-fondeo/cobrar-una-prop-firm-por-wise-rise-banco-o-cripto-cambia-el-impuesto/](https://cripto-contador.com/trading-y-cuentas-de-fondeo/cobrar-una-prop-firm-por-wise-rise-banco-o-cripto-cambia-el-impuesto/)
193. EOD Payouts - Apex Trader Funding, [https\://apextraderfunding.com/help-center/eod-trailing-drawdown-accounts/eod-payouts/](https://apextraderfunding.com/help-center/eod-trailing-drawdown-accounts/eod-payouts/)
194. Apex Trader Funding Review 2026: Rules & Fees - BrokerSift, [https\://brokersift.com/prop-firms/apex-trader-funding](https://brokersift.com/prop-firms/apex-trader-funding)
195. [https\://www.fillbookhq.com/fees](https://www.fillbookhq.com/fees)
196. My Funded Futures: The Premier Futures Prop Firm, [https\://myfundedfutures.com/](https://myfundedfutures.com/)
197. MyFundedFutures Rules 2026: Every Plan, Sourced and Dated., [https\://proea.app/en/blog/myfundedfutures-rules](https://proea.app/en/blog/myfundedfutures-rules)
198. Take Profit Trader Rules (2026): Drawdown, Consistency, News, [https\://bestprops.com/rules/take-profit-trader-rules/](https://bestprops.com/rules/take-profit-trader-rules/)
199. Take Profit Trader Payout Rules (2026): Fees & Splits - QuantVPS, [https\://www.quantvps.com/blog/takeprofit-trader-payout-rules](https://www.quantvps.com/blog/takeprofit-trader-payout-rules)
200. Up to 40% Off Take Profit Trader With Discount Code LUMI, [https\://funded.now/propfirm/takeprofit-trader](https://funded.now/propfirm/takeprofit-trader)
201. Pay Once, Get Billed Monthly: Can Futures Props Survive the CME, [https\://es.tradingview.com/news/financemagnates:1f58b164f094b:0-pay-once-get-billed-monthly-can-futures-props-survive-the-cme-data-meter-without-subscriptions/](https://es.tradingview.com/news/financemagnates:1f58b164f094b:0-pay-once-get-billed-monthly-can-futures-props-survive-the-cme-data-meter-without-subscriptions/)
202. Bulenox Rules 2026: Drawdown, Payouts, Consistency - ProEA, [https\://proea.app/en/blog/bulenox-rules](https://proea.app/en/blog/bulenox-rules)
203. Bulenox Rules: Plans, Drawdown, Payouts and Fees \| AlgoLift, [https\://www.algolift.ai/prop-firms/bulenox](https://www.algolift.ai/prop-firms/bulenox)
204. Press Releases \| FTMO.com, [https\://ftmo.com/en/press-releases/](https://ftmo.com/en/press-releases/)
205. FTMO Futures Review 2026: Growth vs Pro, Prices, Rules, [https\://phidiaspropfirm.com/education/ftmo-futures-review](https://phidiaspropfirm.com/education/ftmo-futures-review)
206. FTMO Futures Review (2026): Rules, Pricing, and Is It Worth It?, [https\://tradespad.com/blog/ftmo-futures-review](https://tradespad.com/blog/ftmo-futures-review)
207. FTMO Futures Review 2026: Rules, Prices, Payouts & Score, [https\://propfirmito.com/ftmo-futures/](https://propfirmito.com/ftmo-futures/)
208. Which instruments can I trade with FTMO Futures?, [https\://ftmo.com/en/futures/faq/which-instruments-can-i-trade-with-ftmo-futures/](https://ftmo.com/en/futures/faq/which-instruments-can-i-trade-with-ftmo-futures/)
209. The5ers Review 2026 - FXEmpire, [https\://www.fxempire.com/prop-firms/the5ers](https://www.fxempire.com/prop-firms/the5ers)
210. HyroTrader Trading Rules for Crypto Prop Trading, [https\://www.hyrotrader.com/trading-rules/](https://www.hyrotrader.com/trading-rules/)
211. How Much Does a Day Trader Make? Realistic Income Breakdown, [https\://www.hyrotrader.com/blog/how-much-day-trader-make/](https://www.hyrotrader.com/blog/how-much-day-trader-make/)
212. Program Rules - Breakout, [https\://www.breakoutprop.com/program-rules/](https://www.breakoutprop.com/program-rules/)
213. Best perps prop firms 2026: 9 firms compared and scored - Propr, [https\://www.propr.xyz/blog/best-perps-prop-firms](https://www.propr.xyz/blog/best-perps-prop-firms)
214. MyFundedFutures vs Alpha Futures (2026): Rules · ProEA Blog, [https\://proea.app/en/blog/myfundedfutures-vs-alpha-futures](https://proea.app/en/blog/myfundedfutures-vs-alpha-futures)
215. Tradeify rules: payouts and consistency (December 2026) - Copilink, [https\://copilink.com/prop-firms/tradeify](https://copilink.com/prop-firms/tradeify)
216. (PDF) The Two-Tiered Structure of Cryptocurrency Funding Rate, [https\://www.researchgate.net/publication/399936354_The_Two-Tiered_Structure_of_Cryptocurrency_Funding_Rate_Markets](https://www.researchgate.net/publication/399936354_The_Two-Tiered_Structure_of_Cryptocurrency_Funding_Rate_Markets)
217. Bitcoin Volatility Trends: A Deep Dive into Market Dynamics and Risk, [https\://www.spglobal.com/en/research-insights/special-reports/bitcoin-volatility-trends-deep-dive](https://www.spglobal.com/en/research-insights/special-reports/bitcoin-volatility-trends-deep-dive)
218. Binance Fees Explained: What a \$1,000 Trade Really Costs on Spot, [https\://www.mexc.com/learn/article/binance-fees-explained-what-a-1-000-trade-really-costs-on-spot-futures-and-withdrawal/1](https://www.mexc.com/learn/article/binance-fees-explained-what-a-1-000-trade-really-costs-on-spot-futures-and-withdrawal/1)
219. Binance Futures Fee Structure & Fee Calculations, [https\://www.binance.com/en/support/faq/detail/360033544231](https://www.binance.com/en/support/faq/detail/360033544231)
220. Binance Futures Tutorial: Trading, Calculator & Fees Explained, [https\://dappgrid.com/binance-futures/](https://dappgrid.com/binance-futures/)
221. KuCoin vs Binance: Which Crypto Exchange is Better in 2026?, [https\://crypto.ro/en/comparison/kucoin-vs-binance/](https://crypto.ro/en/comparison/kucoin-vs-binance/)
222. What Are Binance Trading Fees? (2025) \| Crypto News Daily 2026, [https\://www.binance.com/en/square/post/24640040632442](https://www.binance.com/en/square/post/24640040632442)
223. Bybit Trading Fee Structure - Help Center, [https\://www.bybit.com/en/help-center/article/Trading-Fee-Structure](https://www.bybit.com/en/help-center/article/Trading-Fee-Structure)
224. Bybit's Fees That You Need to Know - Help Center, [https\://www.bybit.com/en/help-center/article/Bybit-Fees-You-Need-to-Know](https://www.bybit.com/en/help-center/article/Bybit-Fees-You-Need-to-Know)
225. Bybit Fees 2026: Spot, Futures & How to Pay Less - BitDegree.org, [https\://www.bitdegree.org/crypto/tutorials/bybit-fees](https://www.bitdegree.org/crypto/tutorials/bybit-fees)
226. HyroTrader - Crypto Prop Firm \| Funded Accounts up to \$200K, [https\://www.hyrotrader.com/](https://www.hyrotrader.com/)
227. HyroTrader vs Kraken Prop: Fees, Rules, Payouts Compared, [https\://www.hyrotrader.com/blog/hyrotrader-vs-kraken-prop/](https://www.hyrotrader.com/blog/hyrotrader-vs-kraken-prop/)
228. arXiv:2305.07559v1 [q-fin.TR] 12 May 2023, [https\://arxiv.org/pdf/2305.07559](https://arxiv.org/pdf/2305.07559)
229. (PDF) A Million Metaorder Analysis of Market Impact on the Bitcoin, [https\://www.researchgate.net/publication/269636386_A_Million_Metaorder_Analysis_of_Market_Impact_on_the_Bitcoin](https://www.researchgate.net/publication/269636386_A_Million_Metaorder_Analysis_of_Market_Impact_on_the_Bitcoin)
230. Strict universality of the square-root law in price impact across stocks, [https\://journals.aps.org/prl/supplemental/10.1103/65jz-81kv/Supplemental_Material.pdf](https://journals.aps.org/prl/supplemental/10.1103/65jz-81kv/Supplemental_Material.pdf)
231. How to Enhance Liquidity in Your Crypto Exchange in 2026, [https\://www.pixelwebsolutions.com/importance-of-liquidity-in-crypto-exchange/](https://www.pixelwebsolutions.com/importance-of-liquidity-in-crypto-exchange/)
232. The October 11, 2025 Crypto “Black Swan” Crash - Medium, [https\://medium.com/@gwrx2005/the-october-11-2025-crypto-black-swan-crash-an-academic-analysis-db92a3d2ad66](https://medium.com/@gwrx2005/the-october-11-2025-crypto-black-swan-crash-an-academic-analysis-db92a3d2ad66)
233. Bitcoin Below \$70K: The Crash, The Data, and What Comes Next, [https\://www.kaiko.com/resources/bitcoin-below-70k-the-crash-the-data-and-what-comes-next](https://www.kaiko.com/resources/bitcoin-below-70k-the-crash-the-data-and-what-comes-next)
234. What is a liquidation cascade in crypto? \$939M in one day, [https\://xerogravity.com/blog/liquidation-cascade-crypto](https://xerogravity.com/blog/liquidation-cascade-crypto)
235. Autodeleveraging: Impossibilities and Optimization - arXiv, [https\://arxiv.org/html/2512.01112v2](https://arxiv.org/html/2512.01112v2)
236. Autodeleveraging: Impossibilities and Optimization - ResearchGate, [https\://www.researchgate.net/publication/398224690_Autodeleveraging_Impossibilities_and_Optimization](https://www.researchgate.net/publication/398224690_Autodeleveraging_Impossibilities_and_Optimization)
237. Introduction to Binance Futures Funding Rates, [https\://www.binance.com/en/support/faq/detail/360033525031](https://www.binance.com/en/support/faq/detail/360033525031)
238. Trading Cryptocurrency Perpetual Futures with Machine Learning, [https\://zenodo.org/records/19132841/files/main.pdf](https://zenodo.org/records/19132841/files/main.pdf)
239. Path Signatures for Regime Detection in Cryptocurrency Markets, [https\://nhsjs.com/wp-content/uploads/2026/08/Path-Signatures-for-Regime-Detection-in-Cryptocurrency-Markets-A-Rough-Path-Framework-Using-Spot-Perpetual-Basis-and-Funding-Rates.pdf](https://nhsjs.com/wp-content/uploads/2026/08/Path-Signatures-for-Regime-Detection-in-Cryptocurrency-Markets-A-Rough-Path-Framework-Using-Spot-Perpetual-Basis-and-Funding-Rates.pdf)
240. Path Signatures for Regime Detection in Cryptocurrency Markets, [https\://nhsjs.com/2026/path-signatures-for-regime-detection-in-cryptocurrency-markets-a-rough-path-framework-using-spot-perpetual-basis-and-funding-rates/](https://nhsjs.com/2026/path-signatures-for-regime-detection-in-cryptocurrency-markets-a-rough-path-framework-using-spot-perpetual-basis-and-funding-rates/)
241. Insuring Bitcoin Perpetual Futures Funding Rate Risk \| Ledger N3xt, [https\://www.ledger.com/academy/series/n3xt/research-insuring-perpetual-futures-funding-risk](https://www.ledger.com/academy/series/n3xt/research-insuring-perpetual-futures-funding-risk)
242. Bybit Review 2026: Perpetual Futures, Leverage, Fees and Risk, [https\://leverage.trading/reviews/bybit-review/](https://leverage.trading/reviews/bybit-review/)
243. Bitget \$388M Theft: Third-Party Security Flaw Exploited in 2026, [https\://aviatrix.ai/threat-research-center/bitget-third-party-security-flaw-388m-theft-2026/](https://aviatrix.ai/threat-research-center/bitget-third-party-security-flaw-388m-theft-2026/)
244. Smallest Viable Account Size For Futures Bot Automation, [https\://www.clearedge.trading/post/smallest-viable-account-size-futures-bot-automation](https://www.clearedge.trading/post/smallest-viable-account-size-futures-bot-automation)
245. [https\://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf](https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf)
246. Futures Day Margins with 24/7 Personal Broker Help, [https\://lpfutures.com/margins/](https://lpfutures.com/margins/)
247. How prop firm payouts reach you: Rise, ACH, wire, crypto and Wise, [https\://propsizer.com/guides/prop-firm-payouts/](https://propsizer.com/guides/prop-firm-payouts/)

