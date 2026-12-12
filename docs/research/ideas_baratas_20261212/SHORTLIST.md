# Ideas baratas, tanda T1 — lista rankeada (2026-12-12)

Estado: LISTA PRE-REGISTRADA (ver PREREGISTRO.md). Nada medido todavía.

Pedido: Nico, 2026-12-12 — «Integralo y seguí iterando. Seguro hay materia prima o fuentes que si relees te sugiere que hacer».
Objetivo de la cartera (PRs 219/221): volumen de ideas baratas y poco correlacionadas; con 1 de 40 reales hacen falta ~84 por tanda.

## Qué salió de releer
- **Gotobi (F15__USDJPY__e0300)**: la fábrica SQX (tanda 4) la aprobó en DESC con fricción corregida (t = +2,73, 468 operaciones,
  10/10 placebos) y quedó primera en SELECCION_V3, pero **nunca se leyó en REP**. Es la idea con más prior de todo el libro y sólo
  necesita su lectura REP. Se agregan los cruces del yen (PR 214) como transferencia, con DESC propio.
- **La puerta de costo** (`presupuesto.evaluar`, bruto ≥ 2 × costo) mata casi todas las reglas genéricas de una sola sesión: el costo de
  ida y vuelta en desvíos diarios es 0,015 (ES) a 0,127 (ZN) y el bruto esperado después de achicar es 0,008–0,013. Con 5 sesiones el
  cociente bruto/costo sube ≈ 5 veces y pasan oro, plata, crudo, yen y DAX; bonos, euro, libra y gas siguen sin pasar.
- **Antecedentes que cierran puertas** (NO_REPETIR): Breedon-Ranaldo en FX, ciclo de opex y rebalanceo 60/40, NR7/calendario como
  predictores de día de tendencia, reglas genéricas de sesión multiclase (v3), gaps de índices, EIA y almacenamiento de gas, subastas
  del Tesoro. No entran a la tanda.
- **Sin antecedente en el libro**: prima de temporada de resultados, rolo de los índices de materias primas (GSCI/BCOM), IBS en DAX.
- Pre-feriado en índices: PISTA (DESC +0,071 bruto, p 0,082) → entra sólo a leer en REP.

## Lista (40 celdas que pasan la puerta de costo, ordenadas por neto esperado por mes)
Unidades: desvíos del horizonte de la celda (1 sesión, 5 sesiones o 1 semana), después del achique McLean-Pontiff. «neto/mes» es una
cuenta de planificación (bruto achicado − costo) × eventos por mes, no un resultado. π = prior del asignador (`presupuesto.prior`).
«Lectura»: REP = la DESC ya se miró, sólo queda REP; DESC+REP = mide las dos.

| # | Celda | Mercado | Bruto | Costo | Eventos/mes | Neto/mes | π | Triage | Familia de correlación | Lectura |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `GOTOBI__USDJPY` | USDJPY | 0.053 | 0.010 | 3.9 | 0.167 | 0.10 | bajo | FX/Tokio/flujo-fixing | REP |
| 2 | `GOTOBI__EURJPY` | EURJPY | 0.053 | 0.017 | 3.9 | 0.140 | 0.11 | bajo | FX/Tokio/flujo-fixing | DESC+REP |
| 3 | `GOTOBI__AUDJPY` | AUDJPY | 0.053 | 0.018 | 3.9 | 0.137 | 0.11 | bajo | FX/Tokio/flujo-fixing | DESC+REP |
| 4 | `GOTOBI__GBPJPY` | GBPJPY | 0.053 | 0.022 | 3.9 | 0.119 | 0.11 | bajo | FX/Tokio/flujo-fixing | DESC+REP |
| 5 | `IBS__DAX` | DAX | 0.042 | 0.004 | 3 | 0.114 | 0.11 | bajo | Equity_EU/cierre/reversion | DESC+REP |
| 6 | `TEMPORADA_RESULTADOS__RTY` | RTY | 0.046 | 0.006 | 2.7 | 0.109 | 0.10 | medio | Equity_US/semana/prima-anuncio | DESC+REP |
| 7 | `TEMPORADA_RESULTADOS__ES` | ES | 0.046 | 0.007 | 2.7 | 0.107 | 0.10 | medio | Equity_US/semana/prima-anuncio | DESC+REP |
| 8 | `IBS__EMD` | EMD | 0.042 | 0.008 | 3 | 0.101 | 0.11 | bajo | Equity_US/cierre/reversion | DESC+REP |
| 9 | `IBS__YM` | YM | 0.042 | 0.009 | 3 | 0.099 | 0.11 | bajo | Equity_US/cierre/reversion | DESC+REP |
| 10 | `IBS__RTY` | RTY | 0.042 | 0.010 | 3 | 0.097 | 0.11 | bajo | Equity_US/cierre/reversion | DESC+REP |
| 11 | `IBS__ES` | ES | 0.042 | 0.011 | 3 | 0.094 | 0.11 | bajo | Equity_US/cierre/reversion | DESC+REP |
| 12 | `RUPTURA_SEMANAL__CANASTA9` | GC | 0.025 | 0.006 | 4 | 0.075 | 0.10 | alto | multiactivo/semanal/tendencia | DESC+REP |
| 13 | `PRE_FERIADO__ES_RTY` | ES | 0.105 | 0.015 | 0.75 | 0.068 | 0.10 | alto | Equity_US/sesion/calendario | REP |
| 14 | `EXTREMO10_TEND__DAX` | DAX | 0.017 | 0.002 | 3.2 | 0.046 | 0.04 | alto | Equity_EU/5 sesiones/tend | DESC+REP |
| 15 | `RACHA_REV__DAX` | DAX | 0.013 | 0.002 | 4 | 0.041 | 0.04 | medio | Equity_EU/5 sesiones/rev | DESC+REP |
| 16 | `EXTREMO10_TEND__USDJPY` | USDJPY | 0.017 | 0.004 | 3.2 | 0.039 | 0.04 | alto | FX_spot/5 sesiones/tend | DESC+REP |
| 17 | `ESTIRADO_REV__DAX` | DAX | 0.017 | 0.002 | 2.5 | 0.036 | 0.04 | medio | Equity_EU/5 sesiones/rev | DESC+REP |
| 18 | `RACHA_REV__USDJPY` | USDJPY | 0.013 | 0.004 | 4 | 0.033 | 0.04 | medio | FX_spot/5 sesiones/rev | DESC+REP |
| 19 | `EXTREMO10_TEND__GC` | GC | 0.017 | 0.006 | 3.2 | 0.033 | 0.04 | alto | Metals/5 sesiones/tend | DESC+REP |
| 20 | `ESTIRADO_REV__USDJPY` | USDJPY | 0.017 | 0.004 | 2.5 | 0.031 | 0.04 | medio | FX_spot/5 sesiones/rev | DESC+REP |
| 21 | `EXTREMO10_TEND__EURJPY` | EURJPY | 0.017 | 0.008 | 3.2 | 0.029 | 0.04 | alto | FX_spot/5 sesiones/tend | DESC+REP |
| 22 | `EXTREMO10_TEND__AUDJPY` | AUDJPY | 0.017 | 0.008 | 3.2 | 0.028 | 0.04 | alto | FX_spot/5 sesiones/tend | DESC+REP |
| 23 | `ESTIRADO_REV__GC` | GC | 0.017 | 0.006 | 2.5 | 0.026 | 0.04 | medio | Metals/5 sesiones/rev | DESC+REP |
| 24 | `ROLO_INDICES__CL` | CL | 0.034 | 0.011 | 1 | 0.023 | 0.10 | alto | Energy/5 sesiones/flujo-rolo | DESC+REP |
| 25 | `ESTIRADO_REV__EURJPY` | EURJPY | 0.017 | 0.008 | 2.5 | 0.023 | 0.04 | medio | FX_spot/5 sesiones/rev | DESC+REP |
| 26 | `ESTIRADO_REV__AUDJPY` | AUDJPY | 0.017 | 0.008 | 2.5 | 0.022 | 0.04 | medio | FX_spot/5 sesiones/rev | DESC+REP |
| 27 | `VIX_ALTO__ES` | ES | 0.025 | 0.007 | 1 | 0.019 | 0.10 | bajo | Equity_US/5 sesiones/prima-liquidez | DESC+REP |
| 28 | `VIX_ALTO__RTY` | RTY | 0.025 | 0.006 | 1 | 0.019 | 0.10 | bajo | Equity_US/5 sesiones/prima-liquidez | DESC+REP |
| 29 | `ROLO_INDICES__NG` | NG | 0.034 | 0.016 | 1 | 0.018 | 0.10 | alto | Energy/5 sesiones/flujo-rolo | DESC+REP |
| 30 | `ROLO_INDICES__GC` | GC | 0.034 | 0.006 | 0.42 | 0.011 | 0.10 | alto | Metals/5 sesiones/flujo-rolo | DESC+REP |
| 31 | `ROLO_INDICES__HG` | HG | 0.034 | 0.013 | 0.42 | 0.009 | 0.10 | alto | Metals/5 sesiones/flujo-rolo | DESC+REP |
| 32 | `ROLO_INDICES__SI` | SI | 0.034 | 0.011 | 0.42 | 0.009 | 0.10 | alto | Metals/5 sesiones/flujo-rolo | DESC+REP |
| 33 | `SHOCK_REV__DAX` | DAX | 0.025 | 0.002 | 0.35 | 0.008 | 0.04 | medio | Equity_EU/5 sesiones/rev | DESC+REP |
| 34 | `SHOCK_REV__GC` | GC | 0.025 | 0.006 | 0.35 | 0.007 | 0.04 | medio | Metals/5 sesiones/rev | DESC+REP |
| 35 | `SHOCK_REV__USDJPY` | USDJPY | 0.025 | 0.004 | 0.35 | 0.007 | 0.04 | medio | FX_spot/5 sesiones/rev | DESC+REP |
| 36 | `SHOCK_REV__EURJPY` | EURJPY | 0.025 | 0.008 | 0.35 | 0.006 | 0.04 | medio | FX_spot/5 sesiones/rev | DESC+REP |
| 37 | `SHOCK_REV__AUDJPY` | AUDJPY | 0.025 | 0.008 | 0.35 | 0.006 | 0.04 | medio | FX_spot/5 sesiones/rev | DESC+REP |
| 38 | `SHOCK_REV__SI` | SI | 0.025 | 0.011 | 0.35 | 0.005 | 0.04 | medio | Metals/5 sesiones/rev | DESC+REP |
| 39 | `SHOCK_REV__CL` | CL | 0.025 | 0.011 | 0.35 | 0.005 | 0.04 | medio | Energy/5 sesiones/rev | DESC+REP |
| 40 | `SHOCK_REV__GBPJPY` | GBPJPY | 0.025 | 0.010 | 0.35 | 0.005 | 0.04 | medio | FX_spot/5 sesiones/rev | DESC+REP |

Prior sumado de las 40: 2,86 ideas reales esperadas. β (potencia de lápiz, sin tope de MDE) entre 0,07 y 0,27: **ninguna se puede
confirmar** con la REP que hay (MDE80 > 0,1 desvíos), así que van por valor esperado a la cartera débil (`cartera_debil_uso`), no a la
cadena de confirmación.

## Descartadas por costo antes de medir (37)
RACHA_REV ×12, ESTIRADO_REV ×9, EXTREMO10_TEND ×9, SHOCK_REV ×6 y GOTOBI__CHFJPY. Por mercado: HG, NG, 6E, 6B, ZN, ZB (4 c/u),
SI, CL, GBPJPY (3), GC, EURJPY, AUDJPY, CHFJPY (1). Quedan declaradas en `IDEAS_T1.json` con su cuenta; no cuentan como pruebas.

## Por qué no llega a 80–100
Con la fricción canónica (`costos.py`) y efectos achicados, la materia prima genérica no paga el costo. Para llegar a ~84 por tanda hace
falta una de tres cosas: (1) mecanismos con prima publicada y tenencias largas (más filas de lote A), (2) instrumentos más baratos por
desvío (micros no ayudan: mismo tick por desvío; sí ayudan índices europeos y cruces del yen con spread de Dukascopy), o (3) bajar la
puerta de 2 × costo, que es decisión de doctrina y no se toca acá.

## Lote siguiente sugerido (no pre-registrado)
- Las otras celdas aprobadas de la fábrica SQX V4 nunca leídas en REP (F02 NQ/RTY, F19 NQ/YM, H04 NQ/RTY, F03 RTY): prior bajo (grilla
  de 547 pruebas), pero sólo cuesta leerlas en REP.
- IBS y temporada de resultados en CAC/FTSE si hay M1 limpio; reglas del lote B en cruces del yen restantes.
