# Spread de los metales chicos a la hora de la regla

Estado: EXPLORACION. Medido con ticks propios donde había; el resto, fuentes públicas leídas el 2026-12-25.

| Contrato | A la reapertura (18:05-20:00 NY) | Salida (cerca de 02:00) | Fuente |
|---|---|---|---|
| MGC | 6,8 ticks a las 18:05; 4,6 a las 18:15; 4,0 desde 18:30 | 3,2 | Ticks NT8 propios, 178 días, 2025-26 |
| MGC | 2,0 de promedio en horario asiático | 2,0 | [CME, 2T 2025](https://www.cmegroup.com/openmarkets/metals/2025/Asias-Growing-Gold-Demand-Fuels-Surging-Derivatives-Market.html) |
| SI | 4,2 a las 18 h; 3,7 a las 19 h | 2,55 | Ticks NT8 propios, 9 ruedas de 2026 |
| SI | 3 a 5 en Asia | — | [NexusFi, 2026](https://nexusfi.com/a/instruments/silver-futures-si) |
| HG | 2,7 a las 18 h; 1,9 a las 19 h | 1,8 | Ticks NT8 propios, 9 ruedas de 2026 |
| GC y HG | 1,55 a 1,84 | 1,4 a 1,6 | [CME, 1T 2023](https://www.cmegroup.com/articles/whitepapers/leveraging-cme-group-asia-trading-hours-liquidity-for-cross-commodity-trading.html) |
| SIL | 3,55 a las 18 h; 2,35 a las 19 h | 1,95 | Ticks NT8 propios, 11 ruedas de 2026 (`RESULTADO_LOTE2.json`) |
| MHG | 3,8 a las 18 h; 2,0 a las 19 h | 2,3 | Ticks NT8 propios, 11 ruedas de 2026 |
| PL | 5 a 10 ticks, dicho por un operador en Reddit | — | Fuente débil |

El spread en ticks creció con el precio: usar el de 2025-26 en toda la historia carga de más a los años viejos.

`NETO_POR_HORA.txt` se hizo antes de encontrar los de SIL y MHG y muestra qué pasa si SIL y MHG son 1,5, 2 o 3 veces más anchos que sus contratos grandes. El resultado con los medidos está en `regimenes_oro_20261225/CORREGIDO.txt`.
