# Señales bajistas/nocturnas y prima CBOE propia: Ideas 33, 14, 12 y 15 (DESC)

Estado: EXPLORACION (sólo DESC, 25 variantes, sin abrir REP ni HOLDOUT).

## Resumen por idea

| Idea | Mejor ficha | Días/mes | Bruto | Costo | Neto | R/mes | Sharpe | p | p placebo | Veredicto |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 33 (`PRIMA_IV` propia 4 índices) | `ID33_4IDX_PROPIA_S15` | 5,85 | +0,037 | 0,025 | +0,012 | +0,039 | 0,14 | 0,322 | 0,322 | **NO_REPETIR** |
| 33 (`VXN` en `NQ` y `ES`) | `ID33_VXN_NQ_ES_S15` | 5,07 | +0,042 | 0,026 | +0,016 | +0,063 | 0,18 | 0,274 | 0,344 | **NO_REPETIR**; baja confianza en `F-PRIMA-NASDAQ-SESION` |
| 33 (`GC` con `GVZ`) | `ID33_GC_GVZ_S15` | 3,38 | +0,033 | 0,028 | +0,005 | +0,018 | 0,04 | 0,441 | 0,095 | **NO_REPETIR** |
| 14 (`JAPON_COMPUESTO`, `z2−z1`) | `ID14_COMPUESTO_SIN` | 5,94 | +0,032 | 0,034 | −0,001 | −0,007 | −0,02 | 0,511 | 0,087 | **NO_REPETIR** (compuesto y cortos negativos) |
| 14 (`z2` solo `NKD−ES`) | `ID14_Z2_SOLO_S075` | 6,18 | +0,050 | 0,046 | +0,003 | +0,019 | 0,03 | 0,443 | 0,052 | Plana en toda DESC; rebote en `2022+` (ver abajo) |
| 12 (`RUPTURA_24H_NY`) | `ID12_LARGO_10_S06` | 4,26 | +0,081 | 0,073 | +0,008 | +0,017 | 0,07 | 0,396 | 0,015 | **NO_REPETIR**: fricción se come el bruto |
| 15 (`GAP_DOMINGO` 16 futuros) | `ID15_16FUT_1815_S075` | 3,73 | −0,011 | 0,084 | −0,095 | −0,264 | −1,48 | 1,000 | 0,581 | **NO_REPETIR** (13 nuevos: `t = −5,37`) |

## Cortes exigidos por el crítico

- **ID33 (`VXN` en `NQ` y `ES`):** en `2008–2010` (`181` ops, `140` días), `+0,004 R/op` (`Sh 0,08`, `p = 0,462`; sin los 3 mejores meses `−0,130 R/mes`, `Sh −0,68`). Sin stop: `−0,014 R/op` (`Sh −0,19`). En `2011–2026`: `+0,018 R/op` (`Sh 0,18`, `p = 0,285`). Tal como fijó el crítico, esto **rebaja la confianza en `F-PRIMA-NASDAQ-SESION`**.
- **ID14 (`JAPON_COMPUESTO`):** el compuesto (`stop 0,75`) pierde en toda la muestra (`−0,017 R/op`, `Sh −0,19`, sin top 3 `−0,210 R/mes`) y en `2022+` (`+0,003 R/op`, sin top 3 `−0,311 R/mes`). `z1` (`6J`) da `−0,071 R/op` (`0/4` mercados). Cortos: `−0,037 R/op`. Única nota descriptiva: `z2` solo (`NKD − ES`) en `2022+` (`207` días) da `+0,110 R/op` (`Sh 1,04`, sin top 3 `+0,175 R/mes`), pero en toda DESC `2006–2026` es plano (`+0,003 R/op`, `Sh 0,03`).
- **ID12 (`RUPTURA_24H_NY`):** combinando primer breakout `10:00`/`11:00` (`1.825` ops), el neto es **`−0,041 R/op`** (`Sh −0,45`); el control positivo (`10:00`, retorno 24h > 0 sin ruptura) da `−0,068 R/op` (exceso `+0,027 R/op`, insuficiente para cubrir `0,073 R`). La hora `11:00` (`−0,124 R/op`) y los cortos (`−0,061` / `−0,085 R/op`) pierden fuerte.
- **ID15 (`GAP_DOMINGO`):** en los 13 mercados nuevos agrupados por fin de semana (`484` fines de semana), la media es **`−0,105 R` (`t = −5,37`)**. Sólo 3 de 16 futuros quedan positivos (`NQ` `+0,111`, `RTY` `+0,079`, `NG` `+0,001`). Además, la medición de ticks (`costo_1805_indices_20261221`) confirma spreads de domingo de `9,65` ticks en `NQ` y `7,08` en `MYM`.

Detalle completo en [TABLA.md](TABLA.md), [MEDIDAS.json](MEDIDAS.json) y [DIAGNOSTICO.json](DIAGNOSTICO.json).

Aporte al referente: cierra en DESC cuatro ideas (33, 14, 12 y 15) incluyendo las candidatas bajistas, y aporta la lectura independiente 2008–2010 que rebaja la prima de volatilidad del Nasdaq.
