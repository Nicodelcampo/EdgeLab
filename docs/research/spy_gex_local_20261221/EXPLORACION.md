# Front D: `SPY_options.parquet` (2008–2025) — Gamma local `±1%/±2%`, Skew 25Δ y PCR30 (DESC)

Estado: EXPLORACION (sólo DESC, 15 variantes, `REP` y `HOLDOUT` 100% vírgenes).

Dataset nunca usado en `FACTORES.jsonl`: `E:\options_data\SPY_options.parquet` (24,68M filas, `2008-01-03` a `2025-12-12`, 4.300 días limpios excluyendo strikes OCC ajustados, foto causal D−1 16:00 ET).

## Hallazgos principales (4 índices CME: `ES, NQ, YM, RTY`, `18:30–16:35` y `09:30–15:55`)

| Ficha | Días/mes | Bruto | Costo | Neto | Sin señal | R/mes | Sharpe | p | p placebo | Últimos años |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`SPY_SKEW25_SES_S15`** (`put25−call25` ≥ p80) | 2,91 | +0,086 | 0,020 | **+0,066** | −0,006 | **+0,165** | **0,79** | 0,010 | **0,007** | +0,049 |
| **`SPY_PCR30_SES_S15`** (`put/call vol` ≤ 30d ≥ p80) | 3,44 | +0,086 | 0,030 | **+0,056** | −0,003 | **+0,162** | **0,66** | 0,019 | 0,037 | +0,028 |
| `SPY_PRIMA_SES_S15` (`IV30²−RV20` ≥ p80) | 5,66 | +0,068 | 0,028 | +0,040 | −0,004 | +0,126 | 0,47 | 0,071 | 0,055 | +0,048 |
| `IBS10_GEX_NEG_SES` (`GEX ±2% < 0`) | 1,49 | +0,209 | 0,037 | **+0,172** | +0,002 | +0,160 | **0,83** | 0,003 | 0,007 | −0,037 |
| `IBS10_GEX_POS_SES` (`GEX ±2% > 0`) | 0,76 | +0,067 | 0,034 | +0,033 | +0,012 | +0,012 | 0,14 | 0,318 | 0,471 | +0,107 |
| `IBS10_GEX_NEG_RTH` (`09:30–15:55`) | 1,63 | +0,145 | 0,038 | **+0,106** | −0,038 | +0,108 | **0,61** | 0,025 | **0,005** | +0,052 |
| `IBS10_GEX_POS_RTH` (`09:30–15:55`) | 0,80 | +0,014 | 0,035 | −0,020 | −0,029 | −0,008 | −0,12 | 0,651 | 0,504 | −0,093 |
| `GEX_NEG_CORTO_*` (6 variantes cortas) | 3,1–4,1 | −0,02 a +0,02 | 0,03–0,07 | **−0,027 a −0,061** | — | — | −0,26 a −0,53 | >0,79 | >0,09 | negativas |

## Lectura

1. **`SPY_SKEW25` y `SPY_PCR30`** son dos pistas nuevas limpias con señal fuerte en `DESC` (`p_placebo 0,007` y `0,037`). Su auditoría forense (mesetas `p75/p80/p85`, spread real `18:30 ET`, días sin `IBS10`, sin top-3 meses) vive en `docs/research/auditoria_hallazgos_desc_20261221/EXPLORACION.md`.
2. **Mecanismo real de `IBS10`:** casi toda la ganancia intradía de `IBS10` ocurre cuando los dealers tienen **gamma local negativa** (`IBS10_GEX_NEG_RTH` `+0,106 R`, `Sh 0,61` vs `IBS10_GEX_POS_RTH` `−0,020 R`, `Sh −0,12`): la venta forzada al cierre con gamma negativa sobrerreacciona y revierte al día siguiente.
3. **Corto bajo GEX negativo (`NO_REPETIR`):** ponerse corto al día siguiente bajo gamma negativa pierde en las 6 variantes (`−0,027` a `−0,061 R`).

Aporte al referente: explota por primera vez las 24,68M de filas de `SPY_options.parquet`, destapando dos candidatas intradía nuevas (`SPY_SKEW25` y `SPY_PCR30`) y explicando el régimen de gamma local detrás de `IBS10`.
