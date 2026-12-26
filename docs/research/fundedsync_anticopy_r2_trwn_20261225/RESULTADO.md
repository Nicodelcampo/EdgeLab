# Ingeniería Anti-Copy-Trading Ronda 2 — FundedSync `T`, `R`, `W`, `N` (2026-12-25)

Estado: RESULTADO EXPLORATORIO (estrictamente DESC en partición HOLDOUT-A5, < 2026-10-01).
Script reproducible: [fundedsync_anticopy_r2_trwn.py](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/tools/fundedsync_anticopy_r2_trwn.py)
Datos crudos JSON: [RESULTADO.json](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/fundedsync_anticopy_r2_trwn_20261225/RESULTADO.json) | [DAILY_R.json](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/fundedsync_anticopy_r2_trwn_20261225/DAILY_R.json) (`2.54 MB`)

## 1. Gobernanza, ventanas y costos canónicos
- **Partición estricta `DESC` (< `2026-10-01`):** jamás se leyeron `REP`, `HOLDOUT`, `EMBARGO`, `TERMINAL` ni `HOLDOUT_VENTANAS.jsonl`.
- **Ventana primaria (`46m DESC`):** `20200102..20260731` (`968` sesiones, `46` meses — exacta a Ronda 1 Grupo A).
- **Ventana extendida (`60m DESC`):** `20180102..20260731` (`1260` sesiones, `60` meses — alineada 1:1 con Grupo B).
- **Sanity check largo (`116m DESC`):** `20100104..20260731` (`2435` sesiones, `116` meses).
- **Reloj (`RELOJ_M1_NT8_INICIO_2026-12-25.md`):** etiqueta = apertura del minuto; cierre conocido en `t + 60s` (`_assert_et_ns_exact()` verificado contra `ZoneInfo`).
- **Regla de huecos (`RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md`):** `sesion20`, `atr20`, retornos rezagados y Donchian `3d/7d/10d` se calculan estrictamente sobre tramos contiguos `DESC` (`M.contigua`), reiniciando ante cualquier hueco > 5 días. Excluida sesión de empalme (`M.empalme`) y la siguiente (`K68`) + calendarios `FTM_ROLL`/`DEGRADED`.
- **Contexto canónico (`CONTEXTO_RUPTURA`):** ventana **RTH `slice(62, 88)` (`09:30–16:00 NY`)** de ayer para toques EMA20 (nunca overnight), `VIX` víspera (`cboe_volatility_daily.parquet < 2026-10-01`), y retorno overnight `18:00->09:30 ET` / `sesion20`.
- **Costos canónicos (`edgelab.costos`, puntos ida y vuelta base / adverso):** `NQ` `1.5455 / 2.0455`, `MNQ` `1.9775 / 2.4775`, `ES` `0.8877 / 1.3877`, `MES` `1.1550 / 1.6550`.

## 2. Resumen Ejecutivo — Original vs Mejor Pick Ronda 2 (`46m` y `60m DESC`)

Objetivos Ronda 2: `Ret >= 100%`, `e±60s < 10%`, `x±60s < 10%`, `exactPx < 2%`, `|Corr| < 0.60`, `DayJaccard < 0.65`, robusto bajo `MNQ 1x`, `MNQ adv`, `NQ 1x` y `+1m` latencia.

### Ventana primaria `46m DESC` (`2020-01-02..2026-07-31`)
| Variante | N legs | Avg Wt | Ops/m | Sum R `NQ 1x` | R/mes | `t` m | Sh | MaxDD | Ret % | `MNQ 1x` | `MNQ adv` | `e±60s` | `x±60s` | `exactPx` | DayJac | Corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `T_ORIG` | 862 | 1.00 | 18.7 | +125.75 | +2.734 | 4.07 | 1.87 | -11.34 | 100.0% | +120.82 | +115.12 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `T_V2_DUO_p0900_o20_7m_07` | 737 | 0.77 | 12.4 | +167.46 | +3.640 | 3.43 | 1.68 | -14.06 | 133.2% | +161.79 | +155.23 | 1.9% | 2.2% | 1.1% | 0.379 | +0.273 |
| `T_V2_DUO_p0900_o20_7m_07_lat1m` | 737 | 0.77 | 12.4 | +159.73 | +3.472 | 3.22 | 1.62 | -15.96 | 127.0% | +154.06 | +147.50 | 1.5% | 2.3% | 0.6% | 0.379 | +0.280 |
| `R_ORIG` | 130 | 1.00 | 2.8 | +55.66 | +1.210 | 4.38 | 2.23 | -6.04 | 100.0% | +55.25 | +54.78 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `R_V2_K11_km25_st05_1547` | 141 | 1.00 | 3.1 | +40.52 | +0.881 | 3.75 | 1.73 | -4.00 | 72.8% | +40.08 | +39.58 | 5.0% | 0.0% | 0.7% | 0.434 | +0.577 |
| `R_V2_K11_km25_st05_1547_lat1m` | 141 | 1.00 | 3.1 | +40.07 | +0.871 | 3.75 | 1.71 | -3.95 | 72.0% | +39.64 | +39.13 | 6.4% | 0.0% | 4.3% | 0.434 | +0.574 |
| `W_ORIG` | 4692 | 1.00 | 102.0 | +34.88 | +0.758 | 0.81 | 0.38 | -31.62 | 100.0% | +5.54 | -28.41 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `W_V2_b11p2_a2_s25_1547` | 547 | 1.00 | 11.9 | +64.87 | +1.410 | 2.26 | 1.06 | -22.19 | 186.0% | +61.49 | +57.58 | 4.0% | 4.4% | 4.2% | 0.566 | +0.288 |
| `W_V2_b11p2_a2_s25_1547_lat1m` | 547 | 1.00 | 11.9 | +47.78 | +1.039 | 1.62 | 0.79 | -25.43 | 137.0% | +44.40 | +40.49 | 3.3% | 4.8% | 1.1% | 0.566 | +0.292 |
| `N_ORIG` | 371 | 1.00 | 8.1 | +17.75 | +0.386 | 2.88 | 0.88 | -3.70 | 100.0% | +16.47 | +14.98 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `N_V2_d3_b11_ctxsz_ch50` | 187 | 1.22 | 4.9 | +22.55 | +0.490 | 1.77 | 1.03 | -5.08 | 127.0% | +21.80 | +20.93 | 7.9% | 5.0% | 1.3% | 0.569 | +0.589 |
| `N_V2_d3_b11_ctxsz_ch50_lat1m` | 187 | 1.22 | 4.9 | +23.93 | +0.520 | 1.88 | 1.09 | -5.36 | 134.8% | +23.18 | +22.31 | 5.3% | 5.0% | 4.0% | 0.569 | +0.587 |

### Ventana extendida `60m DESC` (`2018-01-02..2026-07-31`)
| Variante | N legs | Avg Wt | Ops/m | Sum R `NQ 1x` | R/mes | `t` m | Sh | MaxDD | Ret % | `MNQ 1x` | `MNQ adv` | `e±60s` | `x±60s` | `exactPx` | DayJac | Corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `T_ORIG` | 1117 | 1.00 | 18.6 | +120.55 | +2.009 | 3.30 | 1.40 | -21.34 | 100.0% | +112.17 | +102.47 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `T_V2_DUO_p0900_o20_7m_07` | 963 | 0.78 | 12.5 | +169.49 | +2.825 | 3.23 | 1.41 | -17.68 | 140.6% | +160.86 | +150.88 | 1.8% | 2.1% | 1.5% | 0.385 | +0.278 |
| `R_ORIG` | 176 | 1.00 | 2.9 | +70.88 | +1.181 | 4.47 | 2.07 | -6.04 | 100.0% | +70.07 | +69.13 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `R_V2_K11_km25_st05_1547` | 184 | 1.00 | 3.1 | +54.43 | +0.907 | 4.29 | 1.69 | -4.00 | 76.8% | +53.60 | +52.64 | 4.3% | 0.5% | 1.1% | 0.429 | +0.551 |
| `W_ORIG` | 6107 | 1.00 | 101.8 | +16.11 | +0.269 | 0.30 | 0.13 | -46.30 | 100.0% | -37.14 | -98.78 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `W_V2_b11p2_a2_s25_1547` | 739 | 1.00 | 12.3 | +73.92 | +1.232 | 2.13 | 0.91 | -22.19 | 458.9% | +67.07 | +59.14 | 4.5% | 4.5% | 6.1% | 0.588 | +0.314 |
| `N_ORIG` | 486 | 1.00 | 8.1 | +16.03 | +0.267 | 2.11 | 0.59 | -8.32 | 100.0% | +13.65 | +10.89 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `N_V2_d3_b11_ctxsz_ch50` | 260 | 1.22 | 5.3 | +23.69 | +0.395 | 1.66 | 0.80 | -8.57 | 147.8% | +22.04 | +20.14 | 7.8% | 5.2% | 4.5% | 0.598 | +0.625 |

### Sanity check largo `116m DESC` (`2010-01-04..2026-07-31`)
| Variante | N legs | Avg Wt | Ops/m | Sum R `NQ 1x` | R/mes | `t` m | Sh | MaxDD | Ret % | `MNQ 1x` | `MNQ adv` | `e±60s` | `x±60s` | `exactPx` | DayJac | Corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `T_ORIG` | 1897 | 1.00 | 16.4 | +71.28 | +0.614 | 1.41 | 0.47 | -62.35 | 100.0% | +40.53 | +4.94 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `T_V2_DUO_p0900_o20_7m_07` | 1941 | 0.77 | 12.9 | +191.48 | +1.651 | 3.31 | 1.08 | -17.68 | 268.6% | +170.28 | +145.74 | 1.8% | 1.6% | 2.0% | 0.376 | +0.271 |
| `R_ORIG` | 352 | 1.00 | 3.0 | +68.13 | +0.587 | 3.12 | 1.06 | -20.77 | 100.0% | +63.68 | +58.54 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `R_V2_K11_km25_st05_1547` | 379 | 1.00 | 3.3 | +68.44 | +0.590 | 3.57 | 1.13 | -8.25 | 100.5% | +63.66 | +58.13 | 3.4% | 1.8% | 3.4% | 0.450 | +0.577 |
| `W_ORIG` | 11774 | 1.00 | 101.5 | -743.52 | -6.410 | -6.64 | -3.05 | -786.71 | 100.0% | -1028.46 | -1358.25 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `W_V2_b11p2_a2_s25_1547` | 1493 | 1.00 | 12.9 | +103.73 | +0.894 | 2.17 | 0.64 | -22.19 | -14.0% | +66.57 | +23.56 | 3.9% | 4.0% | 8.2% | 0.615 | +0.360 |
| `N_ORIG` | 811 | 1.00 | 7.0 | +5.63 | +0.049 | 0.46 | 0.12 | -14.96 | 100.0% | -3.27 | -13.58 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `N_V2_d3_b11_ctxsz_ch50` | 559 | 1.23 | 5.9 | +17.62 | +0.152 | 0.96 | 0.29 | -16.99 | 313.0% | +8.38 | -2.32 | 5.5% | 3.4% | 3.4% | 0.609 | +0.569 |

### Evaluación de cumplimiento de metas (`46m DESC`)
| Módulo | Pick R2 | Criterio | Ret≥100% | e<10% | x<10% | px<2% | Corr<0.60 | DayJac<0.65 | `MNQ adv > 0` | `+1m lat` R/m |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `T` | `T_V2_DUO_p0900_o20_7m_07` | `ALL_GATES_HIT` | SI (133.2%) | SI (1.9%) | SI (2.2%) | SI (1.1%) | SI (+0.273) | SI (0.379) | SI (+155.23) | +3.472 |
| `R` | `R_V2_K11_km25_st05_1547` | `SYNC_CORR_HIT` | NO (72.8%) | SI (5.0%) | SI (0.0%) | SI (0.7%) | SI (+0.577) | SI (0.434) | SI (+39.58) | +0.871 |
| `W` | `W_V2_b11p2_a2_s25_1547` | `RET_SYNC_HIT` | SI (186.0%) | SI (4.0%) | SI (4.4%) | NO (4.2%) | SI (+0.288) | SI (0.566) | SI (+57.58) | +1.039 |
| `N` | `N_V2_d3_b11_ctxsz_ch50` | `ALL_GATES_HIT` | SI (127.0%) | SI (7.9%) | SI (5.0%) | SI (1.3%) | SI (+0.589) | SI (0.569) | SI (+20.93) | +0.520 |

## 3.1 Módulo `T_V2` (`FtmOrb` rediseñado — `46m DESC`)
| Variante | N legs | Avg Wt | Ops/m | Sum R `NQ 1x` | R/mes | `t` m | Sh | MaxDD | Ret % | `MNQ 1x` | `MNQ adv` | `e±60s` | `x±60s` | `exactPx` | DayJac | Corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `T_ORIG` | 862 | 1.00 | 18.7 | +125.75 | +2.734 | 4.07 | 1.87 | -11.34 | 100.0% | +120.82 | +115.12 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `T_V2_DUO_pre_orb_10_10` | 765 | 1.10 | 18.4 | +233.49 | +5.076 | 3.32 | 1.68 | -30.64 | 185.7% | +226.14 | +217.64 | 3.1% | 2.5% | 2.4% | 0.378 | +0.255 |
| `T_V2_DUO_1x_each_eq` | 765 | 1.00 | 16.6 | +194.73 | +4.233 | 3.25 | 1.65 | -30.04 | 154.9% | +188.06 | +180.35 | 3.1% | 2.6% | 2.4% | 0.378 | +0.264 |
| `T_V2_DUO_p0900_o20s_08` | 743 | 0.92 | 14.9 | +173.34 | +3.768 | 2.94 | 1.40 | -20.40 | 137.8% | +166.52 | +158.62 | 11.2% | 2.6% | 10.0% | 0.386 | +0.256 |
| `T_V2_DUO_p0900_o20_7m_07` | 737 | 0.77 | 12.4 | +167.46 | +3.640 | 3.43 | 1.68 | -14.06 | 133.2% | +161.79 | +155.23 | 1.9% | 2.2% | 1.1% | 0.379 | +0.273 |
| `T_V2_DUO_pre_orb_07_07` | 765 | 0.77 | 12.8 | +163.44 | +3.553 | 3.32 | 1.68 | -21.45 | 130.0% | +158.30 | +152.34 | 3.1% | 2.5% | 2.4% | 0.378 | +0.255 |
| `T_V2_PRE_0900_s15_x20_1547` | 397 | 1.20 | 10.3 | +149.34 | +3.247 | 3.25 | 1.50 | -25.32 | 118.8% | +144.58 | +139.07 | 0.6% | 2.7% | 0.2% | 0.374 | +0.214 |
| `T_V2_DUO_p0900_o20_7m_06` | 737 | 0.66 | 10.6 | +143.54 | +3.120 | 3.43 | 1.68 | -12.05 | 114.1% | +138.68 | +133.05 | 1.9% | 2.2% | 1.1% | 0.379 | +0.273 |
| `T_V2_PRE_0830_s15_x20_1547` | 383 | 1.21 | 10.1 | +132.52 | +2.881 | 2.85 | 1.34 | -29.84 | 105.4% | +127.91 | +122.56 | 1.5% | 3.0% | 0.9% | 0.364 | +0.218 |
| `T_V2_ORB10_5m_vwap_s15_x15` | 368 | 1.11 | 8.9 | +128.26 | +2.788 | 2.93 | 1.58 | -17.21 | 102.0% | +124.23 | +119.57 | 5.8% | 2.8% | 4.8% | 0.352 | +0.249 |
| `T_V2_PRE_0900_s15_x15_1547` | 397 | 1.10 | 9.5 | +127.85 | +2.779 | 3.20 | 1.51 | -23.89 | 101.7% | +123.49 | +118.43 | 0.7% | 2.8% | 0.2% | 0.374 | +0.224 |
| `T_V2_PRE_0900_s20_x20_1543` | 397 | 1.20 | 10.3 | +122.53 | +2.664 | 3.31 | 1.54 | -22.24 | 97.4% | +118.92 | +114.73 | 0.6% | 2.3% | 0.2% | 0.374 | +0.214 |
| `T_V2_DUO_pre_ridge_10` | 599 | 1.12 | 14.5 | +120.42 | +2.618 | 3.19 | 1.42 | -24.47 | 95.8% | +115.41 | +109.61 | 4.3% | 1.8% | 3.4% | 0.391 | +0.260 |
| `T_V2_DUO_p0900_o20_7m_05` | 737 | 0.55 | 8.8 | +119.61 | +2.600 | 3.43 | 1.68 | -10.05 | 95.1% | +115.57 | +110.88 | 1.9% | 2.2% | 1.1% | 0.379 | +0.273 |
| `T_V2_PRE_0830_s15_eod_x15` | 383 | 1.11 | 9.2 | +118.48 | +2.576 | 2.78 | 1.20 | -23.21 | 94.2% | +114.25 | +109.36 | 1.5% | 3.3% | 0.8% | 0.364 | +0.247 |
| `T_V2_DUO_pre_orb_05_05` | 765 | 0.55 | 9.2 | +116.75 | +2.538 | 3.32 | 1.68 | -15.32 | 92.8% | +113.07 | +108.82 | 3.1% | 2.5% | 2.4% | 0.378 | +0.255 |
| `T_V2_PRE_0830_s15_x15_1547` | 383 | 1.11 | 9.2 | +114.56 | +2.490 | 2.87 | 1.37 | -26.02 | 91.1% | +110.33 | +105.44 | 1.5% | 3.1% | 0.8% | 0.364 | +0.230 |
| `T_V2_ORB20_7m_vwap_s15_x15` | 340 | 1.11 | 8.2 | +111.37 | +2.421 | 2.89 | 1.47 | -12.26 | 88.6% | +107.65 | +103.33 | 3.3% | 1.6% | 2.1% | 0.330 | +0.264 |
| `T_V2_DUO_p0900_o20s_05` | 743 | 0.58 | 9.3 | +108.33 | +2.355 | 2.94 | 1.40 | -12.75 | 86.2% | +104.07 | +99.14 | 11.2% | 2.6% | 10.0% | 0.386 | +0.256 |

## 3.2 Módulo `R_V2` (`AtrPhase` rediseñado — `46m DESC`)
| Variante | N legs | Avg Wt | Ops/m | Sum R `NQ 1x` | R/mes | `t` m | Sh | MaxDD | Ret % | `MNQ 1x` | `MNQ adv` | `e±60s` | `x±60s` | `exactPx` | DayJac | Corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `R_ORIG` | 130 | 1.00 | 2.8 | +55.66 | +1.210 | 4.38 | 2.23 | -6.04 | 100.0% | +55.25 | +54.78 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `R_V2_Z13_t16_ctx_1547` | 475 | 1.12 | 11.6 | +44.67 | +0.971 | 2.05 | 1.07 | -13.07 | 80.3% | +43.02 | +41.11 | 0.4% | 0.3% | 0.0% | 0.113 | +0.308 |
| `R_V2_Z11_t20_ctx_1547` | 334 | 1.14 | 8.3 | +41.38 | +0.900 | 2.16 | 1.11 | -14.62 | 74.4% | +40.21 | +38.86 | 0.2% | 0.0% | 0.0% | 0.164 | +0.377 |
| `R_V2_K11_km30_ctx_1547` | 80 | 1.29 | 2.2 | +41.01 | +0.892 | 2.48 | 1.46 | -6.96 | 73.7% | +40.67 | +40.27 | 2.9% | 0.0% | 0.0% | 0.400 | +0.690 |
| `R_V2_K11_km25_st05_1547` | 141 | 1.00 | 3.1 | +40.52 | +0.881 | 3.75 | 1.73 | -4.00 | 72.8% | +40.08 | +39.58 | 5.0% | 0.0% | 0.7% | 0.434 | +0.577 |
| `R_V2_K7_km30_ctx_1547` | 77 | 1.28 | 2.1 | +39.30 | +0.854 | 2.59 | 1.39 | -5.74 | 70.6% | +38.99 | +38.63 | 7.6% | 0.0% | 0.0% | 0.399 | +0.684 |
| `R_V2_ENS_Z11_K13_ctx` | 411 | 0.58 | 5.2 | +38.83 | +0.844 | 2.76 | 1.44 | -8.52 | 69.8% | +38.09 | +37.22 | 3.1% | 0.0% | 0.0% | 0.196 | +0.622 |
| `R_V2_ENS_K11_K13_ctx` | 157 | 0.64 | 2.2 | +38.65 | +0.840 | 2.48 | 1.46 | -6.07 | 69.4% | +38.31 | +37.93 | 8.6% | 0.0% | 0.0% | 0.446 | +0.732 |
| `R_V2_Z13_t10_ctx_1547` | 585 | 1.09 | 13.9 | +38.16 | +0.830 | 1.88 | 0.90 | -8.90 | 68.6% | +36.20 | +33.93 | 0.4% | 0.0% | 0.0% | 0.072 | +0.175 |
| `R_V2_ENS_K7_K13_ctx` | 154 | 0.64 | 2.1 | +37.79 | +0.822 | 2.57 | 1.44 | -5.47 | 67.9% | +37.48 | +37.11 | 11.1% | 0.0% | 0.0% | 0.447 | +0.740 |
| `R_V2_K13_km30_ctx_1547` | 77 | 1.28 | 2.1 | +36.28 | +0.789 | 2.36 | 1.36 | -5.50 | 65.2% | +35.96 | +35.59 | 14.5% | 0.0% | 0.0% | 0.428 | +0.725 |
| `R_V2_K13_km30_ctx_1543` | 91 | 1.17 | 2.3 | +35.80 | +0.778 | 2.37 | 1.40 | -4.35 | 64.3% | +35.46 | +35.07 | 12.4% | 0.0% | 0.0% | 0.435 | +0.719 |
| `R_V2_K7_km25_w1130_1547` | 140 | 1.00 | 3.0 | +35.46 | +0.771 | 2.69 | 1.27 | -5.75 | 63.7% | +35.04 | +34.56 | 5.0% | 0.7% | 0.7% | 0.364 | +0.656 |
| `R_V2_K11_km25_w1130_1547` | 141 | 1.00 | 3.1 | +35.39 | +0.769 | 2.67 | 1.33 | -6.72 | 63.6% | +34.95 | +34.44 | 5.0% | 0.0% | 0.7% | 0.434 | +0.564 |
| `R_V2_Z13_t18_w1200_1547` | 415 | 1.00 | 9.0 | +35.25 | +0.766 | 1.60 | 0.95 | -14.80 | 63.3% | +33.95 | +32.44 | 1.4% | 0.2% | 0.0% | 0.140 | +0.342 |
| `R_V2_K11_km30_w1130_1547` | 80 | 1.00 | 1.7 | +34.38 | +0.747 | 2.81 | 1.57 | -4.34 | 61.8% | +34.11 | +33.80 | 2.5% | 0.0% | 0.0% | 0.400 | +0.709 |
| `R_V2_Z7_t22_w1200_1547` | 244 | 1.00 | 5.3 | +34.37 | +0.747 | 1.75 | 1.03 | -13.86 | 61.8% | +33.62 | +32.75 | 0.0% | 0.0% | 0.0% | 0.187 | +0.381 |
| `R_V2_K11_km30_w1200_1543` | 80 | 1.00 | 1.7 | +33.70 | +0.733 | 2.81 | 1.55 | -4.24 | 60.5% | +33.43 | +33.12 | 2.5% | 0.0% | 0.0% | 0.400 | +0.706 |
| `R_V2_ENS_K11_K13_km30` | 157 | 0.50 | 1.7 | +32.60 | +0.709 | 2.81 | 1.58 | -3.90 | 58.6% | +32.34 | +32.03 | 8.9% | 0.0% | 0.0% | 0.446 | +0.749 |

## 3.3 Módulo `W_V2` (reconstruido sobre `W_eod_maeATR25` — `46m DESC`)
| Variante | N legs | Avg Wt | Ops/m | Sum R `NQ 1x` | R/mes | `t` m | Sh | MaxDD | Ret % | `MNQ 1x` | `MNQ adv` | `e±60s` | `x±60s` | `exactPx` | DayJac | Corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `W_ORIG` | 4692 | 1.00 | 102.0 | +34.88 | +0.758 | 0.81 | 0.38 | -31.62 | 100.0% | +5.54 | -28.41 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `W_V2_b11_a2_s25_1547` | 546 | 1.00 | 11.9 | +66.69 | +1.450 | 2.24 | 1.10 | -19.19 | 191.2% | +63.33 | +59.43 | 3.8% | 4.2% | 3.5% | 0.565 | +0.297 |
| `W_V2_b11p2_a2_s25_1547` | 547 | 1.00 | 11.9 | +64.87 | +1.410 | 2.26 | 1.06 | -22.19 | 186.0% | +61.49 | +57.58 | 4.0% | 4.4% | 4.2% | 0.566 | +0.288 |
| `W_V2_b7_a2_s25_1547` | 570 | 1.00 | 12.4 | +62.88 | +1.367 | 2.18 | 0.96 | -26.13 | 180.3% | +59.34 | +55.25 | 6.7% | 5.1% | 6.1% | 0.589 | +0.291 |
| `W_V2_b7p2_a2_s25_1547` | 565 | 1.00 | 12.3 | +60.33 | +1.311 | 2.07 | 0.95 | -15.87 | 173.0% | +56.84 | +52.80 | 7.6% | 4.6% | 5.8% | 0.584 | +0.315 |
| `W_V2_b11_slope_s25_1547` | 575 | 1.00 | 12.5 | +58.44 | +1.270 | 1.86 | 0.93 | -23.21 | 167.5% | +54.89 | +50.79 | 3.0% | 3.7% | 2.8% | 0.595 | +0.299 |
| `W_V2_b11_a1_s25_1547` | 628 | 1.00 | 13.7 | +58.11 | +1.263 | 1.80 | 0.84 | -30.20 | 166.6% | +54.25 | +49.77 | 15.8% | 3.7% | 10.2% | 0.649 | +0.318 |
| `W_V2_b13_a2_s25_1547` | 541 | 1.00 | 11.8 | +51.87 | +1.128 | 1.85 | 0.87 | -26.11 | 148.7% | +48.51 | +44.62 | 5.2% | 5.0% | 4.3% | 0.559 | +0.302 |
| `W_V2_b7_slope_s25_1547` | 599 | 1.00 | 13.0 | +47.42 | +1.031 | 1.75 | 0.71 | -29.18 | 136.0% | +43.72 | +39.43 | 2.3% | 4.5% | 2.3% | 0.619 | +0.320 |
| `W_V2_b11_ctxsz_s30_1543` | 628 | 1.12 | 15.3 | +47.32 | +1.029 | 1.46 | 0.67 | -25.55 | 135.7% | +43.73 | +39.58 | 15.2% | 3.5% | 9.6% | 0.649 | +0.272 |
| `W_V2_b11_ctx_s25_1547` | 309 | 1.00 | 6.7 | +39.31 | +0.855 | 1.75 | 0.82 | -10.89 | 112.7% | +37.44 | +35.27 | 13.9% | 5.2% | 8.4% | 0.320 | +0.186 |
| `W_V2_b11p3_a2_s25_1543` | 558 | 1.00 | 12.1 | +39.20 | +0.852 | 1.30 | 0.65 | -31.92 | 112.4% | +35.76 | +31.77 | 5.7% | 5.2% | 4.3% | 0.577 | +0.290 |
| `W_V2_b11_a1_s30_1543` | 628 | 1.00 | 13.7 | +38.45 | +0.836 | 1.41 | 0.64 | -28.51 | 110.2% | +35.22 | +31.50 | 15.8% | 2.9% | 10.2% | 0.649 | +0.301 |
| `W_V2_b7_ctxsz_s25_1547` | 641 | 1.12 | 15.6 | +37.04 | +0.805 | 1.02 | 0.43 | -27.69 | 106.2% | +32.64 | +27.55 | 18.2% | 4.8% | 12.5% | 0.663 | +0.344 |
| `W_V2_b7_a1_s30_1543` | 641 | 1.00 | 13.9 | +34.86 | +0.758 | 1.20 | 0.54 | -26.72 | 100.0% | +31.58 | +27.77 | 17.9% | 3.3% | 12.5% | 0.663 | +0.399 |
| `W_V2_b7_ctx_s25_1547` | 317 | 1.00 | 6.9 | +25.44 | +0.553 | 1.17 | 0.51 | -18.00 | 72.9% | +23.52 | +21.30 | 18.6% | 5.7% | 12.6% | 0.328 | +0.202 |
| `W_V2_b7_a1_s25_1547` | 641 | 1.00 | 13.9 | +23.94 | +0.520 | 0.73 | 0.32 | -31.10 | 68.6% | +20.00 | +15.43 | 17.9% | 4.4% | 12.5% | 0.663 | +0.392 |
| `W_V2_ES_b11_s25_1547` | 624 | 1.00 | 13.6 | +4.62 | +0.100 | 0.20 | 0.07 | -40.39 | 13.2% | -6.29 | -26.70 | 13.9% | 5.6% | 0.0% | 0.645 | +0.276 |
| `W_V2_ES_b7_s25_1547` | 649 | 1.00 | 14.1 | -6.44 | -0.140 | -0.20 | -0.09 | -49.82 | -18.5% | -17.81 | -39.09 | 16.0% | 4.8% | 0.0% | 0.671 | +0.355 |

## 3.4 Módulo `N_V2` (`NDayLong` rediseñado — `46m DESC`)
| Variante | N legs | Avg Wt | Ops/m | Sum R `NQ 1x` | R/mes | `t` m | Sh | MaxDD | Ret % | `MNQ 1x` | `MNQ adv` | `e±60s` | `x±60s` | `exactPx` | DayJac | Corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `N_ORIG` | 371 | 1.00 | 8.1 | +17.75 | +0.386 | 2.88 | 0.88 | -3.70 | 100.0% | +16.47 | +14.98 | 100.0% | 100.0% | 100.0% | 1.000 | +1.000 |
| `N_V2_d3_b11_ctxsz_ch50` | 187 | 1.22 | 4.9 | +22.55 | +0.490 | 1.77 | 1.03 | -5.08 | 127.0% | +21.80 | +20.93 | 7.9% | 5.0% | 1.3% | 0.569 | +0.589 |
| `N_V2_d3_b11_eod_1547` | 187 | 1.00 | 4.1 | +16.57 | +0.360 | 1.62 | 0.94 | -5.18 | 93.4% | +15.95 | +15.23 | 8.6% | 3.7% | 1.6% | 0.569 | +0.618 |
| `N_V2_d3_b7_ctxsz_eod` | 192 | 1.23 | 5.1 | +15.26 | +0.332 | 1.25 | 0.61 | -7.74 | 86.0% | +14.48 | +13.58 | 18.7% | 5.1% | 5.7% | 0.582 | +0.609 |
| `N_V2_d3_b11_ch50_1547` | 187 | 1.00 | 4.1 | +14.74 | +0.320 | 1.59 | 0.90 | -4.76 | 83.1% | +14.12 | +13.40 | 8.6% | 4.3% | 1.6% | 0.569 | +0.602 |
| `N_V2_d10_b7_ctxsz_eod` | 107 | 1.23 | 2.9 | +14.71 | +0.320 | 1.59 | 0.72 | -4.97 | 82.9% | +14.22 | +13.65 | 21.1% | 7.4% | 5.1% | 0.434 | +0.605 |
| `N_V2_d3_b7_ch35_1543` | 192 | 1.00 | 4.2 | +13.39 | +0.291 | 1.65 | 0.84 | -2.59 | 75.5% | +12.75 | +12.01 | 19.3% | 5.7% | 6.2% | 0.582 | +0.634 |
| `N_V2_d7_b7_ctxsz_eod` | 128 | 1.24 | 3.4 | +13.34 | +0.290 | 1.32 | 0.63 | -6.28 | 75.2% | +12.78 | +12.13 | 24.6% | 6.6% | 8.1% | 0.514 | +0.618 |
| `N_V2_d3_b7_vwap2_1543` | 192 | 1.00 | 4.2 | +13.04 | +0.283 | 1.61 | 0.87 | -2.56 | 73.4% | +12.40 | +11.66 | 19.3% | 3.1% | 6.2% | 0.582 | +0.575 |
| `N_V2_d7_b11_vwap2_1547` | 125 | 1.00 | 2.7 | +11.94 | +0.260 | 1.52 | 0.92 | -3.00 | 67.3% | +11.49 | +10.97 | 8.0% | 4.8% | 2.4% | 0.496 | +0.577 |
| `N_V2_d10_b11_vwap2_1547` | 106 | 1.00 | 2.3 | +11.84 | +0.257 | 1.53 | 0.94 | -2.90 | 66.7% | +11.44 | +10.97 | 6.6% | 5.7% | 2.8% | 0.419 | +0.568 |
| `N_V2_d3_b7_eod_1543` | 192 | 1.00 | 4.2 | +11.36 | +0.247 | 1.23 | 0.60 | -4.57 | 64.0% | +10.72 | +9.98 | 19.3% | 4.7% | 6.2% | 0.582 | +0.622 |
| `N_V2_d7_b11_ch50_1547` | 125 | 1.00 | 2.7 | +10.75 | +0.234 | 1.41 | 0.80 | -4.16 | 60.5% | +10.30 | +9.77 | 8.0% | 4.8% | 2.4% | 0.496 | +0.582 |
| `N_V2_d7_b11_ctx_eod` | 79 | 1.00 | 1.7 | +10.69 | +0.232 | 1.55 | 0.85 | -4.13 | 60.2% | +10.42 | +10.10 | 5.1% | 6.3% | 2.5% | 0.314 | +0.551 |
| `N_V2_d10_b7_eod_1543` | 107 | 1.00 | 2.3 | +10.62 | +0.231 | 1.44 | 0.71 | -4.57 | 59.8% | +10.21 | +9.74 | 22.4% | 6.5% | 6.5% | 0.434 | +0.606 |
| `N_V2_d10_b11_eod_1547` | 106 | 1.00 | 2.3 | +10.51 | +0.228 | 1.22 | 0.73 | -5.24 | 59.2% | +10.11 | +9.64 | 6.6% | 5.7% | 2.8% | 0.419 | +0.590 |
| `N_V2_d7_b7_vwap2_1543` | 128 | 1.00 | 2.8 | +10.44 | +0.227 | 1.53 | 0.83 | -3.54 | 58.8% | +9.97 | +9.44 | 25.0% | 3.9% | 8.6% | 0.514 | +0.546 |
| `N_V2_d7_b11_eod_1547` | 125 | 1.00 | 2.7 | +9.76 | +0.212 | 1.12 | 0.66 | -6.32 | 55.0% | +9.31 | +8.79 | 8.0% | 4.8% | 2.4% | 0.496 | +0.602 |
| `N_V2_d7_b7_eod_1543` | 128 | 1.00 | 2.8 | +9.48 | +0.206 | 1.21 | 0.61 | -4.65 | 53.4% | +9.02 | +8.49 | 25.0% | 6.2% | 8.6% | 0.514 | +0.621 |

## 4. Líneas obligatorias de gobernanza (K55 / K56 / v7)
- **Módulo `T` (`T_V2_DUO_p0900_o20_7m_07`):**
  - Diagnóstico de grilla: 38 variantes; operaciones por celda 202/397/862 (mín/mediana/máx); 0 celdas casi vacías (< 60 op.); número efectivo de variantes 2.0; perillas inertes: ninguna; Spearman(operaciones, R) -0.184.
  - Episodios: media +0.227 (n 737); sin los 3 peores meses +0.265; sin los 3 mejores +0.146; peores {'2022-01': -5.74, '2026-05': -5.51, '2025-04': -4.49}; mejores {'2023-05': 21.68, '2022-05': 22.5, '2024-12': 23.52}.
  - Frecuencia: 16.02 ops/mes, +3.640 R/mes (+0.227 R/op), t mensual 3.43, 63 % de meses positivos, 46 meses
- **Módulo `R` (`R_V2_K11_km25_st05_1547`):**
  - Diagnóstico de grilla: 37 variantes; operaciones por celda 49/154/686 (mín/mediana/máx); 0 celdas casi vacías (< 30 op.); número efectivo de variantes 2.5; perillas inertes: ninguna; Spearman(operaciones, R) -0.913.
  - Episodios: media +0.287 (n 141); sin los 3 peores meses +0.325; sin los 3 mejores +0.217; peores {'2021-11': -2.03, '2023-12': -1.01, '2021-01': -1.01}; mejores {'2023-05': 3.55, '2024-12': 4.23, '2020-09': 4.36}.
  - Frecuencia: 3.07 ops/mes, +0.881 R/mes (+0.287 R/op), t mensual 3.75, 59 % de meses positivos, 46 meses
- **Módulo `W` (`W_V2_b11p2_a2_s25_1547`):**
  - Diagnóstico de grilla: 17 variantes; operaciones por celda 309/575/4692 (mín/mediana/máx); 0 celdas casi vacías (< 86 op.); número efectivo de variantes 1.86; perillas inertes: ninguna; Spearman(operaciones, R) -0.805.
  - Episodios: media +0.119 (n 547); sin los 3 peores meses +0.151; sin los 3 mejores +0.053; peores {'2023-09': -5.5, '2024-07': -3.78, '2023-12': -3.35}; mejores {'2020-08': 10.41, '2022-07': 12.92, '2023-05': 14.58}.
  - Frecuencia: 11.89 ops/mes, +1.410 R/mes (+0.119 R/op), t mensual 2.26, 59 % de meses positivos, 46 meses
- **Módulo `N` (`N_V2_d3_b11_ctxsz_ch50`):**
  - Diagnóstico de grilla: 21 variantes; operaciones por celda 79/128/371 (mín/mediana/máx); 0 celdas casi vacías (< 30 op.); número efectivo de variantes 1.6; perillas inertes: ninguna; Spearman(operaciones, R) -0.608.
  - Episodios: media +0.121 (n 187); sin los 3 peores meses +0.171; sin los 3 mejores +0.059; peores {'2024-05': -2.5, '2025-07': -2.42, '2026-05': -1.89}; mejores {'2020-08': 3.32, '2022-03': 3.35, '2023-05': 5.96}.
  - Frecuencia: 4.07 ops/mes, +0.490 R/mes (+0.121 R/op), t mensual 1.77, 54 % de meses positivos, 46 meses

## 5. Especificación técnica C# para NinjaTrader 8 (blueprint — sin código del proveedor)

Arquitectura propia para implementar los picks Ronda 2 en una estrategia NT8 separada (sin editar `EdgeLabTRZ.cs` ni copiar código del vendedor):

1. **Servicio causal de contexto diario (`ContextoRupturaService`)**:
   - Al cierre de cada sesión `RTH` (`16:00 ET`), contar cuántos cierres de velas `15m` en `09:30–16:00 ET` (`26` barras) cruzan la `EMA(20)` de cierres `15m`; mantener cola de `250` sesiones para percentil causal (`ayer_ok = pct > 0.50`).
   - Leer `VIX` cierre víspera desde feed externo/archivo local y calcular percentil causal `250d` del cambio diario (`vix_ok = pct < 0.60`).
   - A las `09:30 ET`, calcular `r_noche = (open_0930 - open_1800_prev) / sesion20` (`noche_L > 0.10`, `noche_S < -0.10`).
   - Exponer `int ContextScore(int side)` (`0..3`) para filtrado `k >= 2` y dimensionamiento `3/3` (`1.5x–2.0x` configurable).
2. **Módulo `T_V2` (`PreOpenRangeBreakout` / `DecoupledOrb` / `DuoEngine`)**:
   - Dos sub-motores desacoplados con `BarsInProgress = 1` (`1m`):
     - Sub-motor A: rango pre-apertura (`09:00–09:15` o `08:30–09:15 ET`), ruptura evaluada en cierres `5m` desde `09:35 ET`, salida por `2` cierres `5m` consecutivos bajo/sobre `VWAP_RTH` o reloj `15:43/15:47 ET`.
     - Sub-motor B: rango `ORB20/30` (`09:30–09:50` / `09:35–09:55` / `09:30–10:00 ET`), stop `max(stop_mult * sesion20, cost_rt / 0.06)` (piso de costo explícito), sin KNN, sin salida `15:30` condicional, sin step-lock.
   - Tag de órdenes independiente (`T2_A`, `T2_B`) y registro separado del `initialRiskPts` al fill real.
3. **Módulo `R_V2` (agregador coprimo + oscilador alternativo + ensamble 2 relojes)**:
   - Agregar barras `7m`/`11m`/`13m` en línea desde `1m` (`bucket = floor((sessionMin - phaseMin) / barMin)`). Reiniciar buffers ante gap de sesión o empalme de contrato (`empalme`).
   - Calcular oscilador `Z-score` (`(C - SMA20) / StdDev20`) o `Keltner` (`(C - EMA21) / SMA_TR14`) suavizado `EMA(3)`. Exigir proximidad `|C - VWAP_RTH| < 2.5 * SMA_TR`.
   - Ventana de entrada matinal desplazada (`09:35–11:30/12:00 ET`), salida fija `15:43/15:47 ET`, tamaño escalado causalmente (`1.35x–1.50x` si `ContextScore >= 2`, `0.75x` en caso contrario).
4. **Módulo `W_V2` (entrada única VWAP-acceptance + EOD)**:
   - Una sola entrada larga por sesión (sin reentradas, sin salida por cruce de VWAP), en cierres `7m`/`11m` (`09:37–11:30/12:00 ET`) por encima de `VWAP_RTH`.
   - Stop catástrofe `0.25–0.30 * ATR20_daily` (sin cruzar huecos) y salida `15:43/15:47 ET`.
5. **Módulo `N_V2` (Donchian `3d/7d/10d` + salida desacoplada)**:
   - Reemplazar máximo `5d` por máximo contiguo `3d/7d/10d`, confirmación en cierre `7m`/`11m` con pendiente positiva de `VWAP_RTH`.
   - Reemplazar salidas `1m FAILED/VOLLOSS` por `Chandelier ATR` / `2 cierres VWAP` / reloj `15:43/15:47 ET`.
6. **Auditoría anti-copy en vivo**: loguear `signal_close_utc`, `fill_utc`, `fill_px`, `exit_utc`, `exit_px`, `weight`, `initial_risk_pts`, `context_score` y monitorear rolling `e±60s`, `x±60s`, `exactPx` y correlación diaria.

## 6. Advertencias honestas y límites
- **No sobreajustar:** los picks `R2` se eligieron sobre `DESC` (`46m`) con múltiples pruebas por familia (`N` efectiva reportada en `Diagnóstico de grilla`). **Todo resultado aquí es exploratorio en `DESC`**; requiere congelamiento y prueba `PAPER`/forward (o apertura formal de `REP` según protocolo) antes de desplegar capital real.
- **Sizing por convicción (`1.5x–2.0x`):** cuando un pick usa `Avg Wt > 1.0`, la retención `Sum R` refleja tanto mejora de señal como mayor exposición en días `3/3`. Revisar `t_mensual`, `Sharpe`, `MaxDD` y la variante `1.0x` plana en las tablas §3.
- **Régimen largo `2010–2026`:** `NQ` pre-2020 tenía ATR bajo y fricción relativa mucho mayor; el piso de costo `0.06 R` y stops proporcionales a `sesion20`/`ATR20` protegen el largo plazo, pero módulos como `W_V2` son primariamente de régimen moderno (`2020+`).
- **Hermana `ES` de `W_V2`:** reportada en §3.3 por separado con costos canónicos `ES`/`MES` (`W_V2_ES_b11_s25_1547`: `+4.62 R` `ES 1x`, `-6.29 R` `MES 1x`, `-26.70 R` `MES adv` -> **solo `NQ`/`MNQ`**, no `ES`/`MES`).
- **Nota sobre cobertura `DESC` con `atr20`/`sesion20` sin cruzar huecos (`RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md`):** reiniciar `media_previa(..., n=20, min_periods=10)` tras cada hueco `DESC > 5d` descarta las primeras 10 sesiones de cada tramo contiguo (`718/968` sesiones = `74.2%` elegibles en `46m DESC`), lo cual explica parte de la brecha aparente de `R_V2` en `46m` (`72.8%`, `+0.881 R/mes`, `t=3.75`, `MaxDD=-4.00 R` vs `-6.04 R` de `R_ORIG`); en `116m DESC` (`2010–2026`), `R_V2_K11_km25_st05_1547` supera a `R_ORIG` en **`Sum R` (`+68.44` vs `+68.13`, `100.5%`), `t` (`3.57` vs `3.12`), `Sharpe` (`1.13` vs `1.06`) y `MaxDD` (`-8.25` vs `-20.77 R`)** a peso plano `1.0x`.
- **Nota de escala `M.S.h` vs `M.C` en `N_V2`:** los máximos Donchian `3d/7d/10d` de `N_V2` se calcularon explícitamente sobre `M.H` **no ajustado** (`ses_h_raw`, reiniciado en `M.empalme` y `~M.contigua`) para coincidir con la escala cruda de `M.C`.
- **Sin cambio de código del repo existente:** este estudio no tocó `EdgeLabTRZ.cs`, `edgelab/research/fundedsyncstack/*.py` ni ningún archivo previo.
