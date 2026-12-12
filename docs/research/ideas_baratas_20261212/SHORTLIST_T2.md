# Ideas baratas, tanda T2 — tenencias de 3, 5 y 10 sesiones (2026-12-12)

Estado: LISTA PRE-REGISTRADA (ver PREREGISTRO_T2.md). Nada medido todavía.

Pedido: Nico, 2026-12-12 — «Integralo y seguí iterando». La tanda 1 mostró que con tenencias de 5 sesiones pagan el costo oro,
plata, crudo, yen y DAX; esta tanda lleva las condiciones de cierre previo y de apertura del catálogo v1 (PR 216) a tenencias de 3, 5 y
10 sesiones en esos mercados, más el CAC 40 del PR 214. Definición congelada: `edgelab/generador_prior/ideas_baratas_t2.py`.

## Cuentas
- Declaradas 145 celdas (7 reglas × 9 mercados × 3 tenencias, menos las 32 que ya están en la tanda 1 con 5 sesiones y las de apertura
  en índices, que el libro ya descartó). Pasan la puerta de 2 × costo 72: 47 con 10 sesiones, 18 con 3, 7 con 5 (CAC y reglas nuevas).
- Las 72 son 47 pares regla × mercado: las tenencias de un mismo par están muy correlacionadas y la cartera débil (|ρ| ≤ 0,5) se va a
  quedar con una por par. Prior sumado de un representante por par: 1,9 ideas reales esperadas (π 0,04, prior de «regla»).
- Ninguna es confirmable (β 0,02–0,03 con 3 tenencias que compiten).
- Con las dos tandas: 112 celdas pre-registradas (40 + 72), 67 pares distintos de idea × mercado.

## Supuesto que manda (declarado, no medido)
El efecto por evento en desvíos del horizonte se tomó igual para 3, 5 y 10 sesiones (la media crece como √k). Si en realidad la
reversión o la tendencia se agota en 2–3 días, las tenencias de 10 sesiones van a dar ≈ 0 neto y el freno de la cartera las va a cortar.
Medirlo es justamente lo que hace esta tanda.

## Corrección a la tanda 1
Los cruces del yen (EURJPY, GBPJPY, AUDJPY) sólo tienen 39 meses enteros en la copia del PR 214 (≈ 30 DESC y 9 REP), no los 146 que la
tanda 1 supuso para calcular β. No cambia ninguna decisión (la puerta es de costo y prior, no de potencia) pero su β real es menor.

## Descartadas por costo antes de medir (73)
Por tenencia: 3 sesiones 41, 5 sesiones 20, 10 sesiones 12. Por mercado: SI, CL y GBPJPY 14 c/u, EURJPY y AUDJPY 9, GC 7, CAC 6.

## Lista (72 celdas, ordenadas por neto esperado por mes en desvíos del horizonte)

| # | Celda | Mercado | Bruto | Costo | Eventos/mes | Neto/mes | π | Familia de correlación |
|---|---|---|---|---|---|---|---|---|
| 1 | `EXTREMO10_TEND_K3__DAX` | DAX | 0.017 | 0.003 | 3.2 | 0.044 | 0.04 | Equity_EU/tend/k3 |
| 2 | `CIERRE_EXTREMO_CONT_K5__DAX` | DAX | 0.013 | 0.002 | 4 | 0.041 | 0.04 | Equity_EU/cont/k5 |
| 3 | `RACHA_REV_K3__DAX` | DAX | 0.013 | 0.003 | 4 | 0.038 | 0.04 | Equity_EU/rev/k3 |
| 4 | `CIERRE_EXTREMO_CONT_K3__DAX` | DAX | 0.013 | 0.003 | 4 | 0.038 | 0.04 | Equity_EU/cont/k3 |
| 5 | `EXTREMO10_TEND_K3__USDJPY` | USDJPY | 0.017 | 0.006 | 3.2 | 0.035 | 0.04 | FX_spot/tend/k3 |
| 6 | `ESTIRADO_REV_K3__DAX` | DAX | 0.017 | 0.003 | 2.5 | 0.034 | 0.04 | Equity_EU/rev/k3 |
| 7 | `CIERRE_EXTREMO_CONT_K5__USDJPY` | USDJPY | 0.013 | 0.004 | 4 | 0.033 | 0.04 | FX_spot/cont/k5 |
| 8 | `GAP_CONT_K5__USDJPY` | USDJPY | 0.013 | 0.004 | 4 | 0.033 | 0.04 | FX_spot/cont/k5 |
| 9 | `FUERA_RANGO_CONT_K5__USDJPY` | USDJPY | 0.013 | 0.004 | 4 | 0.033 | 0.04 | FX_spot/cont/k5 |
| 10 | `ESTIRADO_REV_K10__DAX` | DAX | 0.017 | 0.002 | 2.1 | 0.032 | 0.04 | Equity_EU/rev/k10 |
| 11 | `EXTREMO10_TEND_K10__DAX` | DAX | 0.017 | 0.002 | 2.1 | 0.032 | 0.04 | Equity_EU/tend/k10 |
| 12 | `ESTIRADO_REV_K10__USDJPY` | USDJPY | 0.017 | 0.003 | 2.1 | 0.029 | 0.04 | FX_spot/rev/k10 |
| 13 | `EXTREMO10_TEND_K10__USDJPY` | USDJPY | 0.017 | 0.003 | 2.1 | 0.029 | 0.04 | FX_spot/tend/k10 |
| 14 | `EXTREMO10_TEND_K5__CAC` | CAC | 0.017 | 0.008 | 3.2 | 0.029 | 0.04 | Equity_EU/tend/k5 |
| 15 | `ESTIRADO_REV_K3__USDJPY` | USDJPY | 0.017 | 0.006 | 2.5 | 0.028 | 0.04 | FX_spot/rev/k3 |
| 16 | `RACHA_REV_K3__USDJPY` | USDJPY | 0.013 | 0.006 | 4 | 0.027 | 0.04 | FX_spot/rev/k3 |
| 17 | `EXTREMO10_TEND_K3__GC` | GC | 0.017 | 0.008 | 3.2 | 0.027 | 0.04 | Metals/tend/k3 |
| 18 | `CIERRE_EXTREMO_CONT_K3__USDJPY` | USDJPY | 0.013 | 0.006 | 4 | 0.027 | 0.04 | FX_spot/cont/k3 |
| 19 | `GAP_CONT_K3__USDJPY` | USDJPY | 0.013 | 0.006 | 4 | 0.027 | 0.04 | FX_spot/cont/k3 |
| 20 | `FUERA_RANGO_CONT_K3__USDJPY` | USDJPY | 0.013 | 0.006 | 4 | 0.027 | 0.04 | FX_spot/cont/k3 |
| 21 | `ESTIRADO_REV_K10__GC` | GC | 0.017 | 0.005 | 2.1 | 0.026 | 0.04 | Metals/rev/k10 |
| 22 | `EXTREMO10_TEND_K10__GC` | GC | 0.017 | 0.005 | 2.1 | 0.026 | 0.04 | Metals/tend/k10 |
| 23 | `ESTIRADO_REV_K10__EURJPY` | EURJPY | 0.017 | 0.005 | 2.1 | 0.024 | 0.04 | FX_spot/rev/k10 |
| 24 | `ESTIRADO_REV_K10__CAC` | CAC | 0.017 | 0.005 | 2.1 | 0.024 | 0.04 | Equity_EU/rev/k10 |
| 25 | `EXTREMO10_TEND_K10__EURJPY` | EURJPY | 0.017 | 0.005 | 2.1 | 0.024 | 0.04 | FX_spot/tend/k10 |
| 26 | `EXTREMO10_TEND_K10__CAC` | CAC | 0.017 | 0.005 | 2.1 | 0.024 | 0.04 | Equity_EU/tend/k10 |
| 27 | `ESTIRADO_REV_K10__AUDJPY` | AUDJPY | 0.017 | 0.006 | 2.1 | 0.023 | 0.04 | FX_spot/rev/k10 |
| 28 | `ESTIRADO_REV_K5__CAC` | CAC | 0.017 | 0.008 | 2.5 | 0.023 | 0.04 | Equity_EU/rev/k5 |
| 29 | `RACHA_REV_K10__DAX` | DAX | 0.013 | 0.002 | 2.1 | 0.023 | 0.04 | Equity_EU/rev/k10 |
| 30 | `EXTREMO10_TEND_K10__AUDJPY` | AUDJPY | 0.017 | 0.006 | 2.1 | 0.023 | 0.04 | FX_spot/tend/k10 |
| 31 | `CIERRE_EXTREMO_CONT_K10__DAX` | DAX | 0.013 | 0.002 | 2.1 | 0.023 | 0.04 | Equity_EU/cont/k10 |
| 32 | `ESTIRADO_REV_K3__GC` | GC | 0.017 | 0.008 | 2.5 | 0.021 | 0.04 | Metals/rev/k3 |
| 33 | `ESTIRADO_REV_K10__GBPJPY` | GBPJPY | 0.017 | 0.007 | 2.1 | 0.020 | 0.04 | FX_spot/rev/k10 |
| 34 | `RACHA_REV_K10__USDJPY` | USDJPY | 0.013 | 0.003 | 2.1 | 0.020 | 0.04 | FX_spot/rev/k10 |
| 35 | `EXTREMO10_TEND_K10__GBPJPY` | GBPJPY | 0.017 | 0.007 | 2.1 | 0.020 | 0.04 | FX_spot/tend/k10 |
| 36 | `CIERRE_EXTREMO_CONT_K10__USDJPY` | USDJPY | 0.013 | 0.003 | 2.1 | 0.020 | 0.04 | FX_spot/cont/k10 |
| 37 | `GAP_CONT_K10__USDJPY` | USDJPY | 0.013 | 0.003 | 2.1 | 0.020 | 0.04 | FX_spot/cont/k10 |
| 38 | `FUERA_RANGO_CONT_K10__USDJPY` | USDJPY | 0.013 | 0.003 | 2.1 | 0.020 | 0.04 | FX_spot/cont/k10 |
| 39 | `ESTIRADO_REV_K10__SI` | SI | 0.017 | 0.008 | 2.1 | 0.019 | 0.04 | Metals/rev/k10 |
| 40 | `ESTIRADO_REV_K10__CL` | CL | 0.017 | 0.007 | 2.1 | 0.019 | 0.04 | Energy/rev/k10 |
| 41 | `EXTREMO10_TEND_K10__SI` | SI | 0.017 | 0.008 | 2.1 | 0.019 | 0.04 | Metals/tend/k10 |
| 42 | `EXTREMO10_TEND_K10__CL` | CL | 0.017 | 0.007 | 2.1 | 0.019 | 0.04 | Energy/tend/k10 |
| 43 | `RACHA_REV_K10__GC` | GC | 0.013 | 0.005 | 2.1 | 0.017 | 0.04 | Metals/rev/k10 |
| 44 | `CIERRE_EXTREMO_CONT_K10__GC` | GC | 0.013 | 0.005 | 2.1 | 0.017 | 0.04 | Metals/cont/k10 |
| 45 | `GAP_CONT_K10__GC` | GC | 0.013 | 0.005 | 2.1 | 0.017 | 0.04 | Metals/cont/k10 |
| 46 | `FUERA_RANGO_CONT_K10__GC` | GC | 0.013 | 0.005 | 2.1 | 0.017 | 0.04 | Metals/cont/k10 |
| 47 | `RACHA_REV_K10__EURJPY` | EURJPY | 0.013 | 0.005 | 2.1 | 0.015 | 0.04 | FX_spot/rev/k10 |
| 48 | `RACHA_REV_K10__AUDJPY` | AUDJPY | 0.013 | 0.006 | 2.1 | 0.015 | 0.04 | FX_spot/rev/k10 |
| 49 | `RACHA_REV_K10__CAC` | CAC | 0.013 | 0.005 | 2.1 | 0.015 | 0.04 | Equity_EU/rev/k10 |
| 50 | `CIERRE_EXTREMO_CONT_K10__EURJPY` | EURJPY | 0.013 | 0.005 | 2.1 | 0.015 | 0.04 | FX_spot/cont/k10 |
| 51 | `CIERRE_EXTREMO_CONT_K10__AUDJPY` | AUDJPY | 0.013 | 0.006 | 2.1 | 0.015 | 0.04 | FX_spot/cont/k10 |
| 52 | `CIERRE_EXTREMO_CONT_K10__CAC` | CAC | 0.013 | 0.005 | 2.1 | 0.015 | 0.04 | Equity_EU/cont/k10 |
| 53 | `GAP_CONT_K10__EURJPY` | EURJPY | 0.013 | 0.005 | 2.1 | 0.015 | 0.04 | FX_spot/cont/k10 |
| 54 | `GAP_CONT_K10__AUDJPY` | AUDJPY | 0.013 | 0.006 | 2.1 | 0.015 | 0.04 | FX_spot/cont/k10 |
| 55 | `FUERA_RANGO_CONT_K10__EURJPY` | EURJPY | 0.013 | 0.005 | 2.1 | 0.015 | 0.04 | FX_spot/cont/k10 |
| 56 | `FUERA_RANGO_CONT_K10__AUDJPY` | AUDJPY | 0.013 | 0.006 | 2.1 | 0.015 | 0.04 | FX_spot/cont/k10 |
| 57 | `SHOCK_REV_K10__USDJPY` | USDJPY | 0.025 | 0.003 | 0.35 | 0.008 | 0.04 | FX_spot/rev/k10 |
| 58 | `SHOCK_REV_K3__DAX` | DAX | 0.025 | 0.003 | 0.35 | 0.008 | 0.04 | Equity_EU/rev/k3 |
| 59 | `SHOCK_REV_K10__DAX` | DAX | 0.025 | 0.002 | 0.35 | 0.008 | 0.04 | Equity_EU/rev/k10 |
| 60 | `SHOCK_REV_K10__GC` | GC | 0.025 | 0.005 | 0.35 | 0.007 | 0.04 | Metals/rev/k10 |
| 61 | `SHOCK_REV_K3__USDJPY` | USDJPY | 0.025 | 0.006 | 0.35 | 0.007 | 0.04 | FX_spot/rev/k3 |
| 62 | `SHOCK_REV_K10__EURJPY` | EURJPY | 0.025 | 0.005 | 0.35 | 0.007 | 0.04 | FX_spot/rev/k10 |
| 63 | `SHOCK_REV_K10__AUDJPY` | AUDJPY | 0.025 | 0.006 | 0.35 | 0.007 | 0.04 | FX_spot/rev/k10 |
| 64 | `SHOCK_REV_K10__CAC` | CAC | 0.025 | 0.005 | 0.35 | 0.007 | 0.04 | Equity_EU/rev/k10 |
| 65 | `SHOCK_REV_K3__GC` | GC | 0.025 | 0.008 | 0.35 | 0.006 | 0.04 | Metals/rev/k3 |
| 66 | `SHOCK_REV_K10__SI` | SI | 0.025 | 0.008 | 0.35 | 0.006 | 0.04 | Metals/rev/k10 |
| 67 | `SHOCK_REV_K10__CL` | CL | 0.025 | 0.007 | 0.35 | 0.006 | 0.04 | Energy/rev/k10 |
| 68 | `SHOCK_REV_K10__GBPJPY` | GBPJPY | 0.025 | 0.007 | 0.35 | 0.006 | 0.04 | FX_spot/rev/k10 |
| 69 | `SHOCK_REV_K5__CAC` | CAC | 0.025 | 0.008 | 0.35 | 0.006 | 0.04 | Equity_EU/rev/k5 |
| 70 | `SHOCK_REV_K3__EURJPY` | EURJPY | 0.025 | 0.010 | 0.35 | 0.005 | 0.04 | FX_spot/rev/k3 |
| 71 | `SHOCK_REV_K3__AUDJPY` | AUDJPY | 0.025 | 0.010 | 0.35 | 0.005 | 0.04 | FX_spot/rev/k3 |
| 72 | `SHOCK_REV_K3__CAC` | CAC | 0.025 | 0.010 | 0.35 | 0.005 | 0.04 | Equity_EU/rev/k3 |
