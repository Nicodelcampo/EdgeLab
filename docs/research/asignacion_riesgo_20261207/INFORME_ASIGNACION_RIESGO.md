# Estudio Empírico de Asignación de Riesgo (`R` vs Puntos, Sizing por Trade y Cartera Multi-Estrategia)

Fecha: `2026-12-07` | Script: `tools/estudio_asignacion_riesgo.py`
Gobernanza: **0 sesiones `HOLDOUT A5`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas ni optimizadas** (`SERIES_DIARIAS` filtrada a `DESC+REP` con `holdout.exigir_sin_holdout_no_abierto`; datasets U1 estrictamente `< 2026-10-01`).

---

## 1. Diagnóstico `R` vs Puntos y Descomposición por Stop (Bloque 1)

| Dataset (`Split Train -> OOS`) | `n` (Train/OOS) | `mean_R` (Tr/OOS) | `PF_R` (Tr/OOS) | `PF_pts` (Tr/OOS) | Disp Stop `p90/p10` | `Spearman(stop, R)` | ¿Positivo en `R`? | Alerta sesgo pts |
|---|---:|---:|---:|---:|---:|---:|---|---|
| U1-CRUZADO NQ (`E1A/T3/S3, mult:3`) | 52 / 92 | +0.054 / +0.083 | 1.26 / 1.46 | 2.53 / 3.16 | 5.9x / 14.8x | +0.337 / +0.589 | True / True | True / True |
| U1-TOPES USATECH (`E1A/T3/S3, mult:3`, eq. MNQ `$2/pt`) | 31 / 126 | +0.008 / +0.003 | 1.04 / 1.01 | 1.38 / 0.84 | 11.2x / 8.0x | +0.475 / +0.050 | True / True | True / False |
| U1-ORO (`E1A/T3/S3`, MGC `$10/pt`: `proxy_xau -> cruzado_gc`) | 282 / 147 | -0.073 / -0.010 | 0.70 / 0.95 | 0.86 / 0.78 | 7.7x / 6.3x | +0.292 / +0.008 | False / False | True / False |
| Tier 1A `6A_TORI_NQ` (`HIST_TORI_k5`, MNQ `$2/pt`) | 330 / 94 | -0.187 / -0.019 | 0.64 / 0.96 | 0.87 / 1.98 | 10.4x / 10.6x | +0.465 / +0.680 | False / False | True / True |
| Tier 1A `1B_CVGAP2` (`M1_hist_hr0_CONF_2R`, MES `$5/pt`) | 91 / 25 | +0.115 / +0.083 | 2.61 / 1.89 | 1.76 / 1.06 | 11.6x / 13.7x | -0.122 / -0.244 | True / True | True / True |
| Tier 1A `2A_ZGAP_NQ` (`HIST_M1_GAPCL`, MNQ `$2/pt`) | 154 / 52 | +0.122 / +0.169 | 1.20 / 1.28 | 1.41 / 1.86 | 6.4x / 12.6x | +0.451 / +0.541 | True / True | True / True |

### U1-CRUZADO NQ (`E1A/T3/S3, mult:3`) — Buckets de Stop (congelados en `[59.625, 134.5, 185.3125]`) y Competencia de Sizing (`1R = $200`)

| Bucket stop (pts) | Train `n` | Train `mean_R` | Train `sum_R` | Train `sum_pts` | OOS `n` | OOS `mean_R` | OOS `sum_R` | OOS `sum_pts` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `[0.00, 59.62]` | 13 | -0.299 | -3.89 | -36.3 | 28 | -0.178 | -4.99 | -76.5 |
| `[59.62, 134.50]` | 13 | +0.121 | +1.58 | +151.2 | 24 | +0.139 | +3.34 | +332.7 |
| `[134.50, 185.31]` | 13 | +0.214 | +2.78 | +400.7 | 14 | +0.095 | +1.33 | +217.6 |
| `(185.31, inf)` | 13 | +0.181 | +2.35 | +589.9 | 26 | +0.306 | +7.96 | +2041.3 |

| Política sizing (`1R=$200`) | `% Omit` | Total USD | `MDD USD` | `Ret/MDD` | OOS USD | OOS `Ret/MDD` | Peor Op | Peor Día | `Sharpe` | `Lucid50K P(pass)` / `P(bust)` | `EV Eval` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `01_fijo_1m` | 0.0% | **$+7,241** | $571 | **12.68** | $+5,030 | 8.81 | $-437 | $-377 | 8.10 | 4.6% / 0.0% | $-10 |
| `02_exacto_1R_cont` | 0.0% | **$+2,093** | $771 | **2.72** | $+1,528 | 1.98 | $-282 | $-698 | 2.54 | 0.0% / 0.3% | $-120 |
| `03_inv_stop_floor_min1` | 0.0% | **$+5,914** | $756 | **7.83** | $+4,384 | 5.80 | $-437 | $-714 | 5.49 | 3.6% / 0.1% | $-34 |
| `04_inv_stop_round_min1` | 0.0% | **$+5,693** | $725 | **7.86** | $+4,289 | 5.92 | $-437 | $-674 | 5.06 | 4.0% / 0.1% | $-25 |
| `05_inv_stop_cap_1.5x` | 36.8% | **$+254** | $756 | **0.34** | $+28 | 0.04 | $-275 | $-714 | 0.39 | 0.0% / 0.3% | $-120 |
| `06_inv_stop_cap_2.5x` | 8.3% | **$+3,182** | $756 | **4.21** | $+2,230 | 2.95 | $-437 | $-714 | 3.30 | 0.4% / 0.3% | $-110 |
| `07_sublineal_a050` | 0.0% | **$+7,027** | $571 | **12.30** | $+4,981 | 8.72 | $-437 | $-377 | 7.75 | 4.3% / 0.0% | $-17 |
| `08_inv_floor_fric008` | 12.5% | **$+7,265** | $571 | **12.72** | $+5,107 | 8.94 | $-437 | $-377 | 7.95 | 4.9% / 0.0% | $-2 |
| `09_inv_floor_piso_q33` | 36.8% | **$+7,368** | $571 | **12.90** | $+5,084 | 8.90 | $-437 | $-422 | 8.49 | 4.2% / 0.0% | $-18 |
| `10_hibrida_q33_cap2.5_dll600` | 45.1% | **$+4,635** | $571 | **8.12** | $+2,930 | 5.13 | $-437 | $-422 | 6.03 | 0.4% / 0.0% | $-110 |

### U1-TOPES USATECH (`E1A/T3/S3, mult:3`, eq. MNQ `$2/pt`) — Buckets de Stop (congelados en `[23.92, 45.68, 72.32]`) y Competencia de Sizing (`1R = $200`)

| Bucket stop (pts) | Train `n` | Train `mean_R` | Train `sum_R` | Train `sum_pts` | OOS `n` | OOS `mean_R` | OOS `sum_R` | OOS `sum_pts` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `[0.00, 23.92]` | 8 | -0.537 | -4.30 | -40.6 | 2 | +0.230 | +0.46 | +7.8 |
| `[23.92, 45.68]` | 7 | +0.127 | +0.89 | +36.1 | 18 | -0.061 | -1.09 | -33.8 |
| `[45.68, 72.32]` | 8 | +0.351 | +2.81 | +159.9 | 23 | +0.208 | +4.77 | +288.7 |
| `(72.32, inf)` | 8 | +0.105 | +0.84 | -49.1 | 83 | -0.046 | -3.78 | -1006.8 |

| Política sizing (`1R=$200`) | `% Omit` | Total USD | `MDD USD` | `Ret/MDD` | OOS USD | OOS `Ret/MDD` | Peor Op | Peor Día | `Sharpe` | `Lucid50K P(pass)` / `P(bust)` | `EV Eval` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `01_fijo_1m` | 0.0% | **$-1,275** | $2,607 | **-0.49** | $-1,488 | -0.57 | $-744 | $-1,046 | -1.00 | 0.0% / 9.9% | $-120 |
| `02_exacto_1R_cont` | 0.0% | **$+120** | $1,632 | **0.07** | $+72 | 0.04 | $-300 | $-547 | 0.14 | 0.0% / 0.1% | $-120 |
| `03_inv_stop_floor_min1` | 0.0% | **$-1,795** | $2,654 | **-0.68** | $-1,498 | -0.57 | $-744 | $-1,163 | -1.30 | 0.0% / 10.4% | $-120 |
| `04_inv_stop_round_min1` | 0.0% | **$-1,603** | $2,607 | **-0.61** | $-1,287 | -0.49 | $-744 | $-1,222 | -1.13 | 0.0% / 10.4% | $-120 |
| `05_inv_stop_cap_1.5x` | 33.8% | **$+846** | $705 | **1.20** | $+729 | 1.20 | $-294 | $-528 | 1.39 | 0.0% / 0.0% | $-120 |
| `06_inv_stop_cap_2.5x` | 13.4% | **$+124** | $1,979 | **0.06** | $+421 | 0.21 | $-427 | $-823 | 0.12 | 0.0% / 1.1% | $-120 |
| `07_sublineal_a050` | 0.0% | **$-651** | $3,038 | **-0.21** | $-1,270 | -0.42 | $-744 | $-1,163 | -0.45 | 0.0% / 10.8% | $-120 |
| `08_inv_floor_fric008` | 4.5% | **$-1,162** | $2,607 | **-0.45** | $-1,535 | -0.59 | $-744 | $-1,163 | -0.87 | 0.0% / 10.1% | $-120 |
| `09_inv_floor_piso_q33` | 10.8% | **$-1,013** | $2,607 | **-0.39** | $-1,598 | -0.61 | $-744 | $-987 | -0.79 | 0.0% / 2.9% | $-120 |
| `10_hibrida_q33_cap2.5_dll600` | 24.2% | **$+906** | $1,979 | **0.46** | $+322 | 0.16 | $-427 | $-823 | 0.91 | 0.0% / 0.7% | $-120 |

### U1-ORO (`E1A/T3/S3`, MGC `$10/pt`: `proxy_xau -> cruzado_gc`) — Buckets de Stop (congelados en `[5.0835, 8.5935, 13.9322]`) y Competencia de Sizing (`1R = $200`)

| Bucket stop (pts) | Train `n` | Train `mean_R` | Train `sum_R` | Train `sum_pts` | OOS `n` | OOS `mean_R` | OOS `sum_R` | OOS `sum_pts` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `[0.00, 5.08]` | 71 | -0.271 | -19.25 | -57.1 | 4 | -0.495 | -1.98 | -8.9 |
| `[5.08, 8.59]` | 70 | -0.024 | -1.65 | -13.2 | 11 | -0.049 | -0.54 | +0.0 |
| `[8.59, 13.93]` | 70 | -0.015 | -1.07 | -9.1 | 16 | -0.137 | -2.19 | -23.0 |
| `(13.93, inf)` | 71 | +0.018 | +1.29 | -14.0 | 116 | +0.028 | +3.20 | -206.2 |

| Política sizing (`1R=$200`) | `% Omit` | Total USD | `MDD USD` | `Ret/MDD` | OOS USD | OOS `Ret/MDD` | Peor Op | Peor Día | `Sharpe` | `Lucid50K P(pass)` / `P(bust)` | `EV Eval` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `01_fijo_1m` | 0.0% | **$-3,315** | $4,476 | **-0.74** | $-2,381 | -0.55 | $-954 | $-3,859 | -0.75 | 0.1% / 6.7% | $-118 |
| `02_exacto_1R_cont` | 0.0% | **$-4,438** | $5,568 | **-0.80** | $-302 | -0.18 | $-286 | $-858 | -1.83 | 0.0% / 2.1% | $-120 |
| `03_inv_stop_floor_min1` | 0.0% | **$-6,794** | $8,118 | **-0.84** | $-2,927 | -0.62 | $-954 | $-3,859 | -1.46 | 0.1% / 7.1% | $-118 |
| `04_inv_stop_round_min1` | 0.0% | **$-7,690** | $9,118 | **-0.84** | $-2,825 | -0.59 | $-954 | $-3,859 | -1.61 | 0.1% / 8.0% | $-118 |
| `05_inv_stop_cap_1.5x` | 12.6% | **$-2,622** | $4,387 | **-0.60** | $+610 | 0.58 | $-305 | $-483 | -1.31 | 0.0% / 0.1% | $-120 |
| `06_inv_stop_cap_2.5x` | 4.7% | **$-3,384** | $5,366 | **-0.63** | $+483 | 0.35 | $-487 | $-483 | -1.50 | 0.0% / 0.3% | $-120 |
| `07_sublineal_a050` | 0.0% | **$-4,696** | $6,163 | **-0.76** | $-2,381 | -0.52 | $-954 | $-3,859 | -0.98 | 0.1% / 7.5% | $-117 |
| `08_inv_floor_fric008` | 28.9% | **$-2,501** | $4,239 | **-0.59** | $-2,400 | -0.57 | $-954 | $-3,859 | -0.56 | 0.1% / 6.7% | $-118 |
| `09_inv_floor_piso_q33` | 23.1% | **$-2,637** | $4,417 | **-0.60** | $-2,251 | -0.54 | $-954 | $-3,859 | -0.59 | 0.1% / 6.7% | $-118 |
| `10_hibrida_q33_cap2.5_dll600` | 27.7% | **$+773** | $2,206 | **0.35** | $+1,159 | 0.94 | $-487 | $-402 | 0.40 | 0.0% / 0.0% | $-120 |

### Tier 1A `6A_TORI_NQ` (`HIST_TORI_k5`, MNQ `$2/pt`) — Buckets de Stop (congelados en `[5.5625, 10.5, 18.25]`) y Competencia de Sizing (`1R = $200`)

| Bucket stop (pts) | Train `n` | Train `mean_R` | Train `sum_R` | Train `sum_pts` | OOS `n` | OOS `mean_R` | OOS `sum_R` | OOS `sum_pts` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `[0.00, 5.56]` | 83 | -0.421 | -34.97 | -121.5 | 16 | -0.474 | -7.59 | -23.5 |
| `[5.56, 10.50]` | 85 | -0.196 | -16.65 | -134.6 | 25 | -0.204 | -5.09 | -32.9 |
| `[10.50, 18.25]` | 80 | -0.150 | -12.01 | -162.6 | 24 | +0.017 | +0.42 | +8.4 |
| `(18.25, inf)` | 82 | +0.023 | +1.86 | +131.0 | 29 | +0.360 | +10.43 | +541.4 |

| Política sizing (`1R=$200`) | `% Omit` | Total USD | `MDD USD` | `Ret/MDD` | OOS USD | OOS `Ret/MDD` | Peor Op | Peor Día | `Sharpe` | `Lucid50K P(pass)` / `P(bust)` | `EV Eval` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `01_fijo_1m` | 0.0% | **$+411** | $1,141 | **0.36** | $+987 | 3.92 | $-187 | $-187 | 0.38 | 0.0% / 0.0% | $-120 |
| `02_exacto_1R_cont` | 0.0% | **$-12,721** | $16,708 | **-0.76** | $-366 | -0.11 | $-377 | $-377 | -2.63 | 0.0% / 1.3% | $-120 |
| `03_inv_stop_floor_min1` | 0.0% | **$-12,368** | $15,821 | **-0.78** | $-644 | -0.20 | $-376 | $-376 | -2.73 | 0.0% / 1.0% | $-120 |
| `04_inv_stop_round_min1` | 0.0% | **$-12,473** | $16,971 | **-0.73** | $-214 | -0.07 | $-376 | $-376 | -2.55 | 0.0% / 1.5% | $-120 |
| `05_inv_stop_cap_1.5x` | 0.2% | **$-12,403** | $15,856 | **-0.78** | $-644 | -0.20 | $-376 | $-376 | -2.74 | 0.0% / 1.0% | $-120 |
| `06_inv_stop_cap_2.5x` | 0.2% | **$-12,403** | $15,856 | **-0.78** | $-644 | -0.20 | $-376 | $-376 | -2.74 | 0.0% / 1.0% | $-120 |
| `07_sublineal_a050` | 0.0% | **$-5,745** | $13,020 | **-0.44** | $+3,020 | 1.21 | $-561 | $-561 | -0.98 | 0.0% / 2.3% | $-120 |
| `08_inv_floor_fric008` | 75.5% | **$+2,158** | $754 | **2.86** | $+1,399 | 4.44 | $-215 | $-215 | 1.16 | 0.0% / 0.0% | $-120 |
| `09_inv_floor_piso_q33` | 30.2% | **$-3,165** | $7,877 | **-0.40** | $+1,281 | 0.79 | $-307 | $-307 | -0.88 | 0.0% / 0.1% | $-120 |
| `10_hibrida_q33_cap2.5_dll600` | 30.4% | **$-3,200** | $7,912 | **-0.40** | $+1,281 | 0.79 | $-307 | $-307 | -0.89 | 0.0% / 0.1% | $-120 |

### Tier 1A `1B_CVGAP2` (`M1_hist_hr0_CONF_2R`, MES `$5/pt`) — Buckets de Stop (congelados en `[20.375, 41.25, 80.875]`) y Competencia de Sizing (`1R = $200`)

| Bucket stop (pts) | Train `n` | Train `mean_R` | Train `sum_R` | Train `sum_pts` | OOS `n` | OOS `mean_R` | OOS `sum_R` | OOS `sum_pts` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `[0.00, 20.38]` | 23 | +0.235 | +5.40 | +67.3 | 8 | +0.342 | +2.73 | +45.6 |
| `[20.38, 41.25]` | 23 | +0.080 | +1.84 | +61.6 | 2 | -0.086 | -0.17 | -4.5 |
| `[41.25, 80.88]` | 22 | +0.157 | +3.45 | +188.5 | 3 | +0.092 | +0.28 | +13.6 |
| `(80.88, inf)` | 23 | -0.011 | -0.25 | -38.7 | 12 | -0.064 | -0.77 | -47.2 |

| Política sizing (`1R=$200`) | `% Omit` | Total USD | `MDD USD` | `Ret/MDD` | OOS USD | OOS `Ret/MDD` | Peor Op | Peor Día | `Sharpe` | `Lucid50K P(pass)` / `P(bust)` | `EV Eval` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `01_fijo_1m` | 0.0% | **$+1,431** | $659 | **2.17** | $+38 | 0.07 | $-418 | $-418 | 2.30 | 0.0% / 0.0% | $-120 |
| `02_exacto_1R_cont` | 0.0% | **$+2,501** | $480 | **5.21** | $+414 | 1.45 | $-202 | $-202 | 4.26 | 0.0% / 0.0% | $-120 |
| `03_inv_stop_floor_min1` | 0.0% | **$+2,210** | $661 | **3.35** | $+244 | 0.47 | $-418 | $-418 | 3.18 | 0.0% / 0.0% | $-120 |
| `04_inv_stop_round_min1` | 0.0% | **$+2,413** | $717 | **3.36** | $+297 | 0.52 | $-418 | $-418 | 3.35 | 0.0% / 0.0% | $-120 |
| `05_inv_stop_cap_1.5x` | 36.2% | **$+2,198** | $260 | **8.47** | $+467 | 3.45 | $-108 | $-108 | 4.31 | 0.0% / 0.0% | $-120 |
| `06_inv_stop_cap_2.5x` | 22.4% | **$+2,243** | $647 | **3.46** | $+89 | 0.17 | $-418 | $-418 | 3.79 | 0.0% / 0.0% | $-120 |
| `07_sublineal_a050` | 0.0% | **$+1,951** | $659 | **2.96** | $+228 | 0.44 | $-418 | $-418 | 2.95 | 0.0% / 0.0% | $-120 |
| `08_inv_floor_fric008` | 9.5% | **$+2,089** | $661 | **3.16** | $+299 | 0.57 | $-418 | $-418 | 3.07 | 0.0% / 0.0% | $-120 |
| `09_inv_floor_piso_q33` | 34.5% | **$+865** | $602 | **1.44** | $-168 | -0.35 | $-418 | $-418 | 1.42 | 0.0% / 0.0% | $-120 |
| `10_hibrida_q33_cap2.5_dll600` | 56.9% | **$+898** | $588 | **1.53** | $-323 | -0.69 | $-418 | $-418 | 1.83 | 0.0% / 0.0% | $-120 |

### Tier 1A `2A_ZGAP_NQ` (`HIST_M1_GAPCL`, MNQ `$2/pt`) — Buckets de Stop (congelados en `[37.3125, 59.75, 88.0312]`) y Competencia de Sizing (`1R = $200`)

| Bucket stop (pts) | Train `n` | Train `mean_R` | Train `sum_R` | Train `sum_pts` | OOS `n` | OOS `mean_R` | OOS `sum_R` | OOS `sum_pts` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `[0.00, 37.31]` | 39 | -0.056 | -2.19 | -51.1 | 20 | -0.379 | -7.58 | -383.0 |
| `[37.31, 59.75]` | 40 | +0.421 | +16.85 | +911.4 | 10 | +0.136 | +1.36 | +6.8 |
| `[59.75, 88.03]` | 36 | -0.163 | -5.87 | -420.4 | 10 | +0.116 | +1.16 | +118.0 |
| `(88.03, inf)` | 39 | +0.257 | +10.01 | +2046.9 | 12 | +1.156 | +13.87 | +1432.3 |

| Política sizing (`1R=$200`) | `% Omit` | Total USD | `MDD USD` | `Ret/MDD` | OOS USD | OOS `Ret/MDD` | Peor Op | Peor Día | `Sharpe` | `Lucid50K P(pass)` / `P(bust)` | `EV Eval` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `01_fijo_1m` | 0.0% | **$+7,322** | $1,911 | **3.83** | $+2,348 | 4.23 | $-549 | $-549 | 2.67 | 1.6% / 0.0% | $-82 |
| `02_exacto_1R_cont` | 0.0% | **$+5,521** | $3,558 | **1.55** | $+1,762 | 1.25 | $-406 | $-618 | 1.46 | 2.9% / 1.1% | $-50 |
| `03_inv_stop_floor_min1` | 0.0% | **$+7,007** | $3,283 | **2.13** | $+2,453 | 1.94 | $-549 | $-549 | 2.00 | 3.8% / 0.2% | $-30 |
| `04_inv_stop_round_min1` | 0.0% | **$+7,302** | $3,520 | **2.07** | $+1,448 | 0.90 | $-549 | $-620 | 1.75 | 5.1% / 1.9% | $+3 |
| `05_inv_stop_cap_1.5x` | 8.3% | **$+3,067** | $3,016 | **1.02** | $+2,020 | 1.84 | $-402 | $-623 | 0.95 | 1.0% / 0.3% | $-97 |
| `06_inv_stop_cap_2.5x` | 1.9% | **$+5,763** | $3,283 | **1.76** | $+2,453 | 1.94 | $-402 | $-623 | 1.72 | 1.4% / 0.3% | $-86 |
| `07_sublineal_a050` | 0.0% | **$+7,831** | $3,115 | **2.51** | $+1,830 | 2.29 | $-549 | $-549 | 2.06 | 4.2% / 0.7% | $-20 |
| `08_inv_floor_fric008` | 9.7% | **$+6,452** | $2,568 | **2.51** | $+1,486 | 1.42 | $-549 | $-549 | 2.08 | 2.4% / 0.1% | $-62 |
| `09_inv_floor_piso_q33` | 35.9% | **$+8,642** | $1,640 | **5.27** | $+2,620 | 8.48 | $-549 | $-549 | 3.10 | 3.2% / 0.0% | $-44 |
| `10_hibrida_q33_cap2.5_dll600` | 37.9% | **$+7,399** | $1,963 | **3.77** | $+2,620 | 8.48 | $-346 | $-623 | 2.85 | 0.9% / 0.0% | $-98 |

### Sensibilidad de Presupuesto `1R` sobre `U1-CRUZADO NQ` (`$100 / $150 / $200 / $300`)

| `1R` objetivo | Política | Total USD | `MDD USD` | `Ret/MDD` | Peor Día | `Lucid50K P(pass)` | `P(bust)` | `EV Eval` |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| $100 | `inv_stop_floor_min1` | $+6,620 | $571 | **11.59** | $-377 | 3.5% | 0.0% | $-35 |
| $100 | `inv_floor_piso_q33` | $+7,368 | $571 | **12.90** | $-422 | 4.1% | 0.0% | $-21 |
| $100 | `hibrida_q33_cap2.5_dll3x` | $+733 | $198 | **3.71** | $-198 | 0.0% | 0.0% | $-120 |
| $150 | `inv_stop_floor_min1` | $+6,239 | $571 | **10.92** | $-508 | 3.3% | 0.0% | $-40 |
| $150 | `inv_floor_piso_q33` | $+7,368 | $571 | **12.90** | $-422 | 4.1% | 0.0% | $-21 |
| $150 | `hibrida_q33_cap2.5_dll3x` | $+2,106 | $876 | **2.40** | $-571 | 0.0% | 0.0% | $-120 |
| $200 | `inv_stop_floor_min1` | $+5,914 | $756 | **7.83** | $-714 | 3.3% | 0.1% | $-40 |
| $200 | `inv_floor_piso_q33` | $+7,368 | $571 | **12.90** | $-422 | 4.1% | 0.0% | $-21 |
| $200 | `hibrida_q33_cap2.5_dll3x` | $+4,635 | $571 | **8.12** | $-422 | 0.6% | 0.0% | $-106 |
| $300 | `inv_stop_floor_min1` | $+5,037 | $1,128 | **4.47** | $-1,061 | 4.0% | 19.2% | $-24 |
| $300 | `inv_floor_piso_q33` | $+7,368 | $571 | **12.90** | $-422 | 4.1% | 0.0% | $-21 |
| $300 | `hibrida_q33_cap2.5_dll3x` | $+6,878 | $571 | **12.04** | $-422 | 2.9% | 0.0% | $-50 |

---

## 2. Asignación de Riesgo en Cartera Multi-Estrategia (`DESC n=1040` -> `REP n=341`, Bloque 2)

| Cuenta (`sd_dia`) | Método | `DESC` (`Ret`, `MDD`, `Ret/MDD`, `Sh`, `P(pass)`) | `REP` OOS (`Ret`, `MDD`, `Ret/MDD`, `Sh`, `Peor Día`) | `REP Prop P(pass)` / `P(bust)` | `REP EV Eval` |
|---|---|---|---|---:|---:|
| Lucid_50K (`$300`) | `Equal-Contract` | $+24,954 / $4,974 / **5.02** / Sh=1.27 / 31.6% | $+5,124 / $3,294 / **1.56** / Sh=0.82 / $-650 | 22.7% / 31.1% | $+426 |
| Lucid_50K (`$300`) | `Inv-Vol` | $+22,855 / $5,159 / **4.43** / Sh=1.16 / 29.7% | $+4,628 / $3,531 / **1.31** / Sh=0.71 / $-653 | 21.2% / 32.6% | $+390 |
| Lucid_50K (`$300`) | `ERC` | $+24,672 / $5,055 / **4.88** / Sh=1.26 / 31.3% | $+5,235 / $3,500 / **1.50** / Sh=0.81 / $-700 | 22.1% / 30.9% | $+410 |
| Lucid_50K (`$300`) | `ERC_Topes` | $+21,611 / $5,416 / **3.99** / Sh=1.10 / 29.4% | $+4,756 / $3,623 / **1.31** / Sh=0.73 / $-782 | 21.7% / 33.0% | $+400 |
| Lucid_50K (`$300`) | `ERC_Topes_DDThrottle` | $+11,408 / $3,257 / **3.50** / Sh=0.80 / 12.5% | $+3,433 / $2,676 / **1.28** / Sh=0.72 / $-782 | 13.5% / 19.3% | $+203 |
| FTMO_100K (`$500`) | `Equal-Contract` | $+41,591 / $8,290 / **5.02** / Sh=1.27 / 4.4% | $+8,541 / $5,490 / **1.56** / Sh=0.82 / $-1,083 | 3.9% / 0.0% | $-231 |
| FTMO_100K (`$500`) | `Inv-Vol` | $+38,092 / $8,599 / **4.43** / Sh=1.16 / 3.7% | $+7,714 / $5,885 / **1.31** / Sh=0.71 / $-1,088 | 5.3% / 0.0% | $-119 |
| FTMO_100K (`$500`) | `ERC` | $+41,119 / $8,425 / **4.88** / Sh=1.26 / 4.6% | $+8,725 / $5,833 / **1.50** / Sh=0.81 / $-1,166 | 5.6% / 0.0% | $-92 |
| FTMO_100K (`$500`) | `ERC_Topes` | $+36,018 / $9,026 / **3.99** / Sh=1.10 / 3.8% | $+7,927 / $6,038 / **1.31** / Sh=0.73 / $-1,303 | 5.4% / 0.0% | $-105 |
| FTMO_100K (`$500`) | `ERC_Topes_DDThrottle` | $+31,931 / $7,249 / **4.40** / Sh=1.02 / 2.6% | $+3,837 / $5,678 / **0.68** / Sh=0.43 / $-1,303 | 0.7% / 0.0% | $-484 |

### Walk-Forward Causal Mensual (`DESC+REP`, `n=1261` días, `sd_dia=$300` Lucid 50K)

| Método WF | Total USD | `MDD USD` | `Ret/MDD` | `Sharpe` | `Calmar` | Peor Día | `Lucid50K P(pass)` / `P(bust)` | `EV Eval` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Equal_Contract_WF` | $+39,229 | $7,887 | **4.97** | 1.21 | 0.99 | $-1,612 | 38.9% / 50.1% | $+814 |
| `ERC_Topes_WF` | $+37,408 | $8,557 | **4.37** | 1.10 | 0.87 | $-2,332 | 39.2% / 50.8% | $+822 |
| `ERC_Topes_DDThrottle_WF` | $+18,948 | $4,904 | **3.86** | 0.83 | 0.77 | $-2,301 | 23.2% / 39.2% | $+436 |

### Overlay `U1-CRUZADO NQ` + Cartera Núcleo (`DESC+REP` común `n=142` días, `2025-08 .. 2026-09`)

- Correlaciones diarias limpias: `U1_fijo` vs `CORE_ERC` = `-0.065` | `U1_inv_stop` vs `CORE_ERC` = `-0.048` | `U1_híbrida` vs `CORE_ERC` = `-0.015` (vs `SOMSF_NQ`: `+0.052`, `T_NQ`: `+0.045`, `R_NQ`: `-0.029`).

| Peso Riesgo `U1` | Total USD (`sd=$300`) | `MDD USD` | `Ret/MDD` | `Sharpe` | Peor Día | `Lucid50K P(pass)` | `P(bust)` | `EV Eval` |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | $+1,999 | $2,420 | **0.83** | 0.74 | $-907 | 26.7% | 43.6% | $+520 |
| 10% | $+3,133 | $2,264 | **1.38** | 1.17 | $-868 | 31.6% | 35.7% | $+639 |
| 15% | $+3,775 | $2,276 | **1.66** | 1.41 | $-840 | 34.5% | 31.9% | $+709 |
| 20% | $+4,462 | $2,286 | **1.95** | 1.66 | $-806 | 38.2% | 27.6% | $+796 |
| 25% | $+5,189 | $2,284 | **2.27** | 1.93 | $-764 | 42.4% | 23.9% | $+898 |

---

## 3. Regla Canónica de Asignación de Riesgo de EdgeLab (Operativa, Derivada de Resultados `Train -> OOS`)

- **Evidencia empírica en `U1-CRUZADO NQ` (discreto MNQ):** mejor política `Ret/MDD` OOS = **`08_inv_floor_fric008`** (`OOS USD=$+5,107`, `OOS Ret/MDD=8.94`, `Total Ret/MDD=12.72`, `Lucid50K P(pass)=4.9%`, `Peor Op=$-437`).
- **Evidencia empírica en Cartera Núcleo (`REP`, `sd=$300`):** mejor método OOS = **`Equal-Contract`** (`REP USD=$+5,124`, `MDD=$3,294`, `Ret/MDD=1.56`, `Sh=0.82`).
- **Evidencia empírica Overlay `U1 + Núcleo`:** peso óptimo en `Ret/MDD` = **`25%` en `U1`** (`Ret/MDD=2.27`, `Sh=1.93`, `Lucid50K P(pass)=42.4%`).

1. **Compuerta estadística `R` vs Puntos (todas las corridas Tier 1B, Tier 2, Tier 3 y nuevos motores):**
   - Todo candidato debe aprobar en **unidad `R` (`neto/riesgo`)**: `mean_R > 0`, `PF_R > 1,0` y consistencia `R` vs puntos (`sesgo_puntos_ok == True`).
   - Si la dispersión de stop `p90/p10 >= 4x`, es obligatorio inspeccionar en `DESC`/`Train`: (a) **buckets de stop congelados**, y (b) signo de **`Spearman(stop, R)`**.
2. **Regla condicional de sizing por operación (calibrada solo en `DESC`/`Train`):**
   - **Régimen A (`Spearman(stop, R) > +0,12`: el edge crece con el stop, ej. `U1-CRUZADO`, `ZGAP`, `TORI`):**
     - **Obligatorio:** aplicar primero piso de fricción **`fric/R <= 0,08`** (o piso `Q33` congelado en `Train/DESC`); nunca multiplicar contratos en stops chicos sin ese piso (`TORI` pasa de `-$12,368` a `+$2,158` al filtrar `fric/R <= 0,08`).
     - **Prohibido amputar stops grandes con tope estrecho** (`cap 1,5x` destruyó `96%` del beneficio pre-holdout en `U1`). Usar `inv_stop_floor_min1` con piso `fric/R <= 0,08` (o `1 micro fijo` con el mismo piso); si se limita cola extrema, usar tope amplio (`>= 2,5x–3x`) o CFD fraccional.
   - **Régimen B (`Spearman(stop, R) <= 0`: stops chicos igualan o superan a stops gigantes, ej. `1B_CVGAP2`):**
     - **Preferir `exacto_1R_cont` (CFD) o `inv_stop` con tope `cap 1,5x–2,0x`** (en `1B_CVGAP2` elevó `Ret/MDD` total de `2,17` a `5,21–8,47` reduciendo `Peor Op` de `-$418` a `-$108/$202`).
3. **Presupuesto de riesgo por cuenta y mezcla de cartera:**
   - **Núcleo multi-estrategia (`T, R, Z, SOM, Franklin`):** en `REP` OOS empatan arriba `ERC` (`+$5,235`, `Ret/MDD 1,50`, `Sh=0,81`) y `Equal-Contract` (`+$5,124`, `Ret/MDD 1,56`, `Sh=0,82`), y en Walk-Forward `ERC_Topes_WF` logra el mayor `EV Eval` (`+$822`). Usar **ERC con shrinkage `0,25` + topes (`<= 30%` familia, `<= 45%` activo)**, reservando `DD-Throttle 0,5x` solo cuando la prioridad sea comprimir `MDD` (`$8,557 -> $4,904` en WF) por encima de velocidad de pase.
   - **Overlay contracíclico (`U1-CRUZADO`):** con correlación diaria casi nula/negativa (`-0,015` a `-0,065`) frente al núcleo, asignar **`20%–25%` del presupuesto de volatilidad diaria** eleva `Lucid50K P(pass)` de `26,7%` a `38,2%–42,4%` y `EV Eval` de `$520` a `$796–$898` manteniendo `sd=$300/día`.
   - **Tabla operativa por cuenta:** `Lucid 50K` (`sd=$300/día` total, `1R` intradía `$150–$200`, `DLL=$600`), `FTMO 100K` (`sd=$500/día`, `1R=$250–$350`, `DLL=$1,250–$1,500`), `Cuenta Propia $25K/$50K` (`0,5%–0,75%` por `1R`, `DD-Throttle 0,5x` al `-5%`).
