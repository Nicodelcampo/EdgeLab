# Módulo 3 — Predictores Causales, Curvas de Decaimiento, Regeneración y Régimen

Estado: RESULTADO — evaluación causal sobre `2012–2026-09` (`HOLDOUT A5` `63m` y `TERMINAL` sellados en `NaN`).

![Predictores, Decaimiento y Regeneración](m3_predictores_decaimiento.png)

## 1. Qué rasgos del presente (`< T_k`) predicen el rendimiento futuro (`24m`, `N_obs = 4679`)
| Predictor causal | `Spearman IC medio` | `t (clúster 7 orígenes)` | `OOS Lift (Q5-Q1)` | `% orígenes mismo signo` |
| :--- | :---: | :---: | :---: | :---: |
| `t_IS` | **`+0.3253`** | `+10.99` | `+1.014` | `1.0` |
| `Sharpe_IS` | **`+0.3236`** | `+11.00` | `+1.018` | `1.0` |
| `Calmar_IS` | **`+0.3132`** | `+11.02` | `+0.972` | `1.0` |
| `multiasset_pass_rate` | **`+0.3123`** | `+8.09` | `+0.854` | `1.0` |
| `pct_anios_pos_IS` | **`+0.2959`** | `+9.69` | `+0.885` | `1.0` |
| `es_H1_intradia` | **`-0.2781`** | `-7.41` | `-0.776` | `1.0` |
| `retencion_2x_IS` | **`+0.2377`** | `+10.94` | `+0.506` | `1.0` |
| `N_trades_anio` | **`-0.2175`** | `-6.43` | `-0.780` | `1.0` |
| `R2_linealidad` | **`-0.1686`** | `-10.38` | `-0.627` | `1.0` |
| `es_MEAN_REV` | **`-0.1566`** | `-4.90` | `-0.343` | `1.0` |
| `es_TREND_BO` | **`+0.1415`** | `+3.07` | `+0.302` | `0.86` |
| `neg_corr_media_pool` | **`-0.1400`** | `-2.56` | `-0.332` | `0.86` |
| `top5_days_share_IS` | **`-0.1142`** | `-4.87` | `-0.389` | `1.0` |
| `es_multiactivo` | **`-0.0232`** | `-1.19` | `-0.138` | `0.57` |
| `es_CALENDAR_SESS` | **`+0.0231`** | `+1.10` | `+0.082` | `0.57` |
| `es_VOL_REGIME` | **`+0.0154`** | `+1.08` | `+0.064` | `0.57` |
| `skew_IS` | **`+0.0145`** | `+0.34` | `+0.003` | `0.57` |

## 2. Curvas de Decaimiento OOS (`m = 1 .. 36` meses post-selección)
| Grupo / Cartera | `1-6m` | `7-12m` | `13-18m` | `19-24m` | `25-36m` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `Arq_MEAN_REV` | `0.081` | `0.369` | `1.599` | `0.848` | `-0.02` |
| `Arq_TREND_BO` | `0.762` | `-0.689` | `0.338` | `0.575` | `0.117` |
| `Arq_VOL_REGIME` | `0.037` | `0.066` | `1.754` | `0.554` | `-0.293` |
| `Arq_CALENDAR_SESS` | `0.331` | `-0.508` | `0.475` | `1.042` | `0.346` |
| `Arq_CROSS_ASSET` | `1.755` | `0.108` | `0.779` | `1.301` | `0.303` |
| `TF_H1` | `0.9` | `-0.074` | `-0.093` | `1.03` | `0.107` |
| `TF_D1` | `0.443` | `-0.455` | `1.63` | `0.865` | `-0.076` |
| `Port_K1_Top1` | `0.468` | `-0.844` | `0.756` | `1.459` | `0.65` |
| `Port_K10_Decorr` | `0.823` | `0.247` | `1.006` | `1.219` | `0.478` |
| `Port_K50_Broad` | `1.518` | `-0.001` | `1.373` | `1.017` | `0.473` |

## 3. Simulación Walk-Forward Continua (`2012-01 → 2026-09`, `10% vol`, `DESC+REP` A5)
| Estrategia Meta-Motor | `Sh OOS` | `Ret ann (@10% vol)` | `MDD (@10% vol)` | `Calmar` |
| :--- | :---: | :---: | :---: | :---: |
| `PRIOR_P5_Frozen_2012` | **`0.703`** | `7.03%` | `-14.16%` | `0.5` |
| `PRIOR_P5_Regen_24m` | **`0.668`** | `6.68%` | `-17.17%` | `0.39` |
| `PRIOR_P5_Regen_12m` | **`0.636`** | `6.36%` | `-18.12%` | `0.35` |
| `PRIOR_P5_Regen_6m` | **`0.586`** | `5.86%` | `-19.04%` | `0.31` |
| `PRIOR_P5_Regen_3m` | **`0.473`** | `4.73%` | `-20.51%` | `0.23` |
| `PRIOR_P5_RegimeAdapt_6m` | **`0.551`** | `5.51%` | `-19.69%` | `0.28` |
| `NEUTRO_P1_Regen_12m` | **`0.18`** | `1.8%` | `-25.19%` | `0.07` |
| `NULO_P1_Regen_12m` | **`-0.313`** | `-3.13%` | `-50.5%` | `-0.06` |

Diagnóstico de grilla: no aplica — evaluación estrictamente walk-forward causal sin optimización sobre tramos futuros.
Episodios: medidos en los `7` orígenes (`2012..2024`) y en el tramo continuo `2012–2026-09` (`DESC+REP` A5).

Aporte al referente: identifica qué predictores causales predicen mejor `Sh_OOS` y compara el half-life, cadencia óptima de regeneración y adaptación al régimen en 343.8s.
