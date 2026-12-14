# Pre-registro: cripto_mn_baja_rotacion_20261214 (`CRIPTO_MN_BAJA_ROTACION_20261214`, `3` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF2/EF3 (`DESC < 2026-04-01` primero; lectura única congelada en `REP` SÓLO para pruebas que superen `BH q=0,10` + placebo `p<0,05` en `DESC`; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos `0/10/40 bps` sobre turnover real; §4/#11 lectura en dos preguntas).
Antecedentes: `NO_REPETIR`: `F-CRIPTO-MN-4H1D-DESC-NO`, `F-CRIPTO-OI-POSICIONAMIENTO-SIN-VENTAJA`, `F-CRIPTO-FUNDING-CARRY-PIT`, `F-CRIPTO-DEADBAND-V2`.
Cambio respecto a falla previa: En `F-CRIPTO-MN-4H1D-DESC-NO` las señales brutas (`XS_TAKER_IMBALANCE_24H` `Sh 0 bps +0,674` y `XS_MOM_7D_SKIP24H` `Sh 0 bps +0,921`, ambas `p_plac < 0,02`) murieron bajo `10 bps` por rotación diaria de `0,69–1,23/día`; y `F-CRIPTO-DEADBAND-V2` evaluó deadband sobre retornos absolutos V2 (`SIN_FACTOR`). Aquí atacamos la fricción con **compresión estructural de turnover** cross-sectional (`top-6 / bottom-6` con banda causal de retención `hold <= 12` del top-30 líquido, evitando reemplazar patas mientras sigan en el percentil 40 favorable) sobre señales de mayor persistencia (`7d`, `14d`, `20d`): (1) `XS_TAKER_FLOW_7D_DB`, (2) `XS_MOM_14D_SKIP24H_DB`, (3) `XS_LOW_DOWNSIDE_VOL_20D_DB`.
Potencia previa: En `DESC` (`2020-10 → 2026-03`, `40` meses `A5 DESC`, `1.151` días sobre `221` pares PIT), potencia >`0,85` para detectar `Sharpe >= 0,90` neto tras `10 bps` fallback.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** (1) Flujo taker acumulado de `7d` suaviza ruido intradiario conservando presión de compra neta institucional/ballenas con rotación ~3–5× menor que `24h`; (2) Momentum `14d` skip-24h con banda de retención `12/30` captura tendencia cross-sectional de medio plazo recortando drásticamente la rotación; (3) Anomalía de baja volatilidad bajista (`20d` downside semideviation) aprovecha exceso de demanda por loterías/apuestas apalancadas en altcoins de cola izquierda pesada.
- **Cómo podría refutarse:** Si tras banda de retención `6/12` y horizonte `7d–20d` ninguna estrategia supera `BH (q = 0,10)` bajo `10 bps`, cae bajo estrés `40 bps`, o no supera el placebo cross-sectional permutado con idéntica regla de banda muerta (`B = 400`).

K68: no aplica (perpetuos USDT continuos PIT `< 2026-10-01` sin saltos CME).
Diagnóstico de mecanismo: no aplica — 3 pruebas prespecificadas sin búsqueda de grilla.
Pregunta 1: Serie neta mensual en `DESC` (`10 bps` fallback + `0 bps` Lighter Post-Only y `40 bps` estrés) con corrección BH (`q = 0,10`) sobre 3 pruebas; lectura única congelada en `REP` únicamente para ganadoras.
Pregunta 2: Exceso frente a placebo cross-sectional permutado con la misma banda muerta (`B = 400`) y correlación mensual contra `CRIPTO_COMBO`.
Frecuencia: Rebalanceo diario condicional por banda muerta (`top-6` entrada / `top-12` salida sobre universo líquido top-30); el reporte declarará turnover real diario, retorno anualizado, Sharpe `[IC90]`, `MDD`, episodios y correlación con `CRIPTO_COMBO`.
