# Rescate Tier 1A bajo `HOLDOUT-A5` distribuido (`2018-01 .. 2026-09`)

Fecha: `2026-12-07` | Script: `tools/rescate_tier1a_a5.py` | Tiempo total: `451.2s`
Gobernanza: **0 sesiones `HOLDOUT`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; cortes por cuantiles calculados solo en `DESC`; fricción canónica `edgelab.costos` (`base` y `adverso`); compuerta de fricción operable `<= 0,08 R`; M1 conservador `K40`; verificación obligatoria de consistencia **`R` vs puntos** y **buckets de stop**.

## Auditoría técnica y correcciones aplicadas (2026-12-07)

1. **Fix crítico Windows `int32` lookahead en `edgelab/research/fuentes_ticks.py` (L194 y L215):** en Windows C `long` es de 32 bits, por lo que `np.array([0, 15, 30, 45]) * 1_000_000_000` desbordaba a `[0, +2.115s, -0.0647s, +2.050s]` desplazando el tick 3 hacia atrás al minuto anterior; corregido con `dtype=np.int64` y verificado con paridad exacta vs parquet (`tests/research/test_rescate_tier1a_a5.py`). Tras el fix desaparecieron los falsos positivos previos (`ZGAP` y `ORO_ALMUERZO_GC`, pasando este último de `p_Simes=0,0015` a `0,6422`).
2. **Guarda geométrica `_geo_valida` sobre `simular_cierre_linea`:** filtra casos donde un gap de apertura (`limite == 2`) salta más allá del stop impidiendo acreditar pérdidas geométricamente invertidas como `+1,0 R`.
3. **Estándar obligatorio `R` vs puntos (`edgelab/research/riesgo_metricas.py`):** toda corrida evalúa explícitamente `mean_R > 0`, `PF_R > 1,0`, dispersión de stop (`p90/p10`), bandera `alerta_sesgo_puntos` y descomposición por cuartiles de stop congelados en `DESC`.

---

## Resumen ejecutivo por familia (Tier 1A)

| Familia | Vecindad DESC (`<=0,08R` pos/eval) | Elegibles `18-26` / `22-26` | `p_Simes` Lote `REP` | Mejor finalista en `REP` (`n`, neto, `PF_R/pts`, `IC90_low`, `p_ses`, `q_BH`) | Veredicto A5 |
|---|---|---|---:|---|---|
| **1A_CVGAP2_ES_PROPIO** | 16/73 | 0 / 0 | 1.0000 | `HIST_EXACTA` (HIST_REF): n=0, **+nan R** (bruto +nan), PF_R/pts=0.00/0.00, lo=+nan, p=1.0000, q=nan | DESCARTADA_EN_A5 |
| **1B_CVGAP2_NQ_A_ES_CRUZADO** | 32/77 | 1 / 0 | 0.1185 | `M1_hist_hr0_CONF_2R` (DESC_18_26): n=22, **+0.107 R** (bruto +0.130), PF_R/pts=2.51/1.07, lo=-0.042, p=0.1185, q=0.118 | DESCARTADA_EN_A5 |
| **3_ORO_ALMUERZO_GC** | 44/116 | 4 / 0 | 0.6422 | `v1_g2_s1_RUP_SIG_TP_100H_S_MID50` (DESC_18_26): n=35, **+0.102 R** (bruto +0.150), PF_R/pts=1.23/1.34, lo=-0.198, p=0.2883, q=0.642 | DESCARTADA_EN_A5 |
| **6A_TORI_NQ_PROPIO** | 29/110 | 0 / 0 | 1.0000 | `HIST_TORI_k3` (HIST_REF): n=6, **+0.262 R** (bruto +0.310), PF_R/pts=1.75/1.82, lo=-0.415, p=0.2620, q=nan | DESCARTADA_EN_A5 |
| **6B_TORI_ES_A_NQ_CRUZADO** | 2/7 | 0 / 0 | 1.0000 | `HIST_TORI_k3` (HIST_REF): n=0, **+nan R** (bruto +nan), PF_R/pts=0.00/0.00, lo=+nan, p=1.0000, q=nan | DESCARTADA_EN_A5 |
| **2A_ZGAP_NQ_M1_PROPIO** | 9/33 | 0 / 0 | 1.0000 | `HIST_M1_GAPCL` (HIST_REF): n=44, **+0.086 R** (bruto +0.115), PF_R/pts=1.15/1.87, lo=-0.257, p=0.3393, q=nan | DESCARTADA_EN_A5 |
| **2B_ZGAP_ES_A_NQ_CRUZADO** | 1/2 | 1 / 1 | 0.5334 | `M1_c0_o0_m0_e11(FAV_LIM)` (DESC_18_26): n=8, **-0.053 R** (bruto -0.001), PF_R/pts=0.93/0.83, lo=-1.100, p=0.5334, q=0.533 | DESCARTADA_EN_A5 |

**#5 ESPEJOPICOS2-GC (10T nativo):** NO_RESCATAR_AISLADA — 17/20 pistas negativas en REP, canasta REFUTADA (-0,106 R, p=0,9988, potencia=1,0), 0/20 con meseta; pista [6] (+0,789 R, n=17, p_Simes=0,74) es maldición del ganador aislada.

---

## Detalle por familia (Bruto vs Neto vs Adverso, `R` vs Puntos, Épocas y `REP`)

### 1A_CVGAP2_ES_PROPIO (`sym=ES`, `fric_base=0.8877`, `fric_adv=1.3877000000000002`, `p_Simes=1.0000`, `tiempo=25.6s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, bruto, neto, `lo`, `18-21` / `22-26`, `%yr+`, lat `+1/+2`) | REP `<=0,08R` (`n`, bruto, neto, adv, `lo`, `p_ses`, `q_BH`, `p_null`, `%yr+`) | `R` vs Puntos (`DESC -> REP`: `PF_R/pts`, `disp p90/p10`, `alerta`) |
|---|---|---|---|
| `HIST_EXACTA` (HIST_REF) | n=4, br=+nan, **+nan** (lo=+nan), 18-21:+nan / 22-26:+nan, yr+=nan%, lat=+nan/+nan | n=0, br=+nan, **+nan**, adv=+nan, lo=+nan, **p=1.0000**, q=nan, p_null=1.000, yr+=nan% | DESC PF=0.68/1.72 (sum_pts=+8.2, disp=2.4x, al=True) -> REP PF=0.00/0.00 (sum_pts=+0.0, ok=False) |

### 1B_CVGAP2_NQ_A_ES_CRUZADO (`sym=ES`, `fric_base=0.8877`, `fric_adv=1.3877000000000002`, `p_Simes=0.1185`, `tiempo=16.7s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, bruto, neto, `lo`, `18-21` / `22-26`, `%yr+`, lat `+1/+2`) | REP `<=0,08R` (`n`, bruto, neto, adv, `lo`, `p_ses`, `q_BH`, `p_null`, `%yr+`) | `R` vs Puntos (`DESC -> REP`: `PF_R/pts`, `disp p90/p10`, `alerta`) |
|---|---|---|---|
| `M1_hist_hr0_CONF_2R` (DESC_18_26) | n=83, br=+0.140, **+0.114** (lo=+0.043), 18-21:+0.151 / 22-26:+0.083, yr+=78%, lat=+0.090/+0.104 | n=22, br=+0.130, **+0.107**, adv=+0.094, lo=-0.042, **p=0.1185**, q=0.118, p_null=0.120, yr+=71% | DESC PF=2.65/1.75 (sum_pts=+272.1, disp=9.2x, al=True) -> REP PF=2.51/1.07 (sum_pts=+9.0, ok=True) |
| `HIST_EXACTA` (HIST_REF) | n=3, br=+nan, **+nan** (lo=+nan), 18-21:+nan / 22-26:+nan, yr+=nan%, lat=+nan/+nan | n=0, br=+nan, **+nan**, adv=+nan, lo=+nan, **p=1.0000**, q=nan, p_null=1.000, yr+=nan% | DESC PF=2.08/0.59 (sum_pts=-8.2, disp=6.9x, al=True) -> REP PF=0.00/0.00 (sum_pts=+0.0, ok=False) |

Buckets de stop congelados en `DESC` (M1_hist_hr0_CONF_2R):
| Bucket stop (pts) | DESC `n` | DESC `mean_R` | DESC `sum_R` | DESC `sum_pts` | REP `n` | REP `mean_R` | REP `sum_R` | REP `sum_pts` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `[0.00, 27.12]` | 21 | +0.222 | +4.66 | +66.4 | 7 | +0.406 | +2.85 | +42.5 |
| `[27.12, 44.75]` | 21 | +0.093 | +1.96 | +69.6 | 0 | +nan | +0.00 | +0.0 |
| `[44.75, 96.75]` | 20 | +0.155 | +3.10 | +173.7 | 8 | -0.065 | -0.52 | -50.6 |
| `(96.75, inf)` | 21 | -0.011 | -0.24 | -37.6 | 7 | +0.004 | +0.03 | +17.0 |

### 3_ORO_ALMUERZO_GC (`sym=GC`, `fric_base=0.605`, `fric_adv=0.8050000000000002`, `p_Simes=0.6422`, `tiempo=12.6s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, bruto, neto, `lo`, `18-21` / `22-26`, `%yr+`, lat `+1/+2`) | REP `<=0,08R` (`n`, bruto, neto, adv, `lo`, `p_ses`, `q_BH`, `p_null`, `%yr+`) | `R` vs Puntos (`DESC -> REP`: `PF_R/pts`, `disp p90/p10`, `alerta`) |
|---|---|---|---|
| `v1_g0_s1_RUP_SIG_TP_100H_S_MID50` (DESC_18_26) | n=180, br=+0.236, **+0.184** (lo=+0.050), 18-21:+0.329 / 22-26:+0.140, yr+=86%, lat=+0.210/+0.184 | n=44, br=-0.012, **-0.061**, adv=-0.077, lo=-0.335, **p=0.6422**, q=0.642, p_null=0.645, yr+=38% | DESC PF=1.45/1.51 (sum_pts=+513.6, disp=3.0x, al=False) -> REP PF=0.89/0.82 (sum_pts=-64.1, ok=False) |
| `v1_g0_s1_RUP_SIG_TIEMPO_18H_S_MID50` (DESC_18_26) | n=180, br=+0.230, **+0.178** (lo=+0.014), 18-21:+0.295 / 22-26:+0.143, yr+=86%, lat=+0.254/+0.182 | n=44, br=+0.012, **-0.037**, adv=-0.053, lo=-0.376, **p=0.5708**, q=0.642, p_null=0.560, yr+=38% | DESC PF=1.41/1.48 (sum_pts=+518.3, disp=3.0x, al=False) -> REP PF=0.94/1.04 (sum_pts=+14.1, ok=False) |
| `v1_g2_s1_RUP_SIG_TP_100H_S_MID50` (DESC_18_26) | n=161, br=+0.198, **+0.145** (lo=+0.003), 18-21:+0.316 / 22-26:+0.091, yr+=71%, lat=+0.112/+0.176 | n=35, br=+0.150, **+0.102**, adv=+0.086, lo=-0.198, **p=0.2883**, q=0.642, p_null=0.235, yr+=71% | DESC PF=1.34/1.46 (sum_pts=+426.3, disp=3.1x, al=False) -> REP PF=1.23/1.34 (sum_pts=+72.1, ok=True) |
| `v0_g0_s1_RUP_SIG_TP_100H_S_MID50` (DESC_18_26) | n=179, br=+0.183, **+0.131** (lo=+0.003), 18-21:+0.318 / 22-26:+0.065, yr+=86%, lat=+0.195/+0.167 | n=45, br=-0.000, **-0.048**, adv=-0.064, lo=-0.323, **p=0.6127**, q=0.642, p_null=0.600, yr+=38% | DESC PF=1.33/1.22 (sum_pts=+246.5, disp=3.3x, al=False) -> REP PF=0.91/0.84 (sum_pts=-58.9, ok=False) |
| `HIST_ORO_GC` (HIST_REF) | n=291, br=+0.032, **-0.020** (lo=-0.121), 18-21:+0.080 / 22-26:-0.064, yr+=33%, lat=+0.013/-0.008 | n=86, br=-0.147, **-0.201**, adv=-0.219, lo=-0.348, **p=0.9883**, q=nan, p_null=0.995, yr+=38% [sin_filtro n=538->150, neto -0.135->-0.041, fric=0.075R] | DESC PF=0.95/1.03 (sum_pts=+47.8, disp=2.7x, al=True) -> REP PF=0.58/0.94 (sum_pts=-30.9, ok=False) |
| `HIST_ORO_CFD` (HIST_REF) | n=158, br=+0.095, **+0.046** (lo=-0.083), 18-21:+0.020 / 22-26:+0.058, yr+=50%, lat=+0.076/+0.107 | n=39, br=-0.117, **-0.166**, adv=-0.182, lo=-0.411, **p=0.8670**, q=nan, p_null=0.850, yr+=25% [sin_filtro n=277->67, neto -0.116->+0.087, fric=0.070R] | DESC PF=1.12/1.39 (sum_pts=+323.4, disp=3.2x, al=False) -> REP PF=0.66/1.18 (sum_pts=+50.4, ok=False) |

Buckets de stop congelados en `DESC` (v1_g0_s1_RUP_SIG_TP_100H_S_MID50):
| Bucket stop (pts) | DESC `n` | DESC `mean_R` | DESC `sum_R` | DESC `sum_pts` | REP `n` | REP `mean_R` | REP `sum_R` | REP `sum_pts` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `[0.00, 8.78]` | 45 | +0.233 | +10.50 | +87.8 | 4 | +0.640 | +2.56 | +22.0 |
| `[8.78, 11.35]` | 45 | +0.066 | +2.96 | +25.1 | 14 | -0.179 | -2.51 | -19.4 |
| `[11.35, 16.52]` | 45 | +0.346 | +15.58 | +201.7 | 11 | +0.314 | +3.46 | +40.3 |
| `(16.52, inf)` | 45 | +0.091 | +4.08 | +199.1 | 15 | -0.412 | -6.18 | -107.1 |

### 6A_TORI_NQ_PROPIO (`sym=NQ`, `fric_base=1.5454999999999999`, `fric_adv=2.0454999999999997`, `p_Simes=1.0000`, `tiempo=9.6s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, bruto, neto, `lo`, `18-21` / `22-26`, `%yr+`, lat `+1/+2`) | REP `<=0,08R` (`n`, bruto, neto, adv, `lo`, `p_ses`, `q_BH`, `p_null`, `%yr+`) | `R` vs Puntos (`DESC -> REP`: `PF_R/pts`, `disp p90/p10`, `alerta`) |
|---|---|---|---|
| `HIST_TORI_k3` (HIST_REF) | n=30, br=+0.011, **-0.041** (lo=-0.314), 18-21:+0.011 / 22-26:-0.054, yr+=38%, lat=+0.081/-0.047 | n=6, br=+0.310, **+0.262**, adv=+0.247, lo=-0.415, **p=0.2620**, q=nan, p_null=0.290, yr+=67% [sin_filtro n=272->72, neto -0.124->-0.030, fric=0.269R] | DESC PF=0.90/1.60 (sum_pts=+220.1, disp=2.9x, al=True) -> REP PF=1.75/1.82 (sum_pts=+55.2, ok=True) |
| `HIST_TORI_k5` (HIST_REF) | n=78, br=+0.080, **+0.033** (lo=-0.124), 18-21:-0.015 / 22-26:+0.042, yr+=62%, lat=-0.012/+0.066 | n=26, br=+0.362, **+0.316**, adv=+0.302, lo=+0.068, **p=0.0181**, q=nan, p_null=0.015, yr+=83% [sin_filtro n=330->94, neto -0.187->-0.019, fric=0.147R] | DESC PF=1.09/1.13 (sum_pts=+143.7, disp=3.0x, al=False) -> REP PF=2.28/3.24 (sum_pts=+499.6, ok=True) |

Buckets de stop congelados en `DESC` (HIST_TORI_k3):
| Bucket stop (pts) | DESC `n` | DESC `mean_R` | DESC `sum_R` | DESC `sum_pts` | REP `n` | REP `mean_R` | REP `sum_R` | REP `sum_pts` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `[0.00, 23.00]` | 9 | -0.181 | -1.63 | -38.2 | 1 | -1.068 | -1.07 | -24.3 |
| `[23.00, 25.75]` | 7 | +0.046 | +0.32 | +12.7 | 1 | +1.352 | +1.35 | +33.5 |
| `[25.75, 40.50]` | 6 | -0.397 | -2.38 | -77.0 | 2 | +1.011 | +2.02 | +74.4 |
| `(40.50, inf)` | 8 | +0.309 | +2.47 | +322.6 | 2 | -0.366 | -0.73 | -28.3 |

### 6B_TORI_ES_A_NQ_CRUZADO (`sym=NQ`, `fric_base=1.5454999999999999`, `fric_adv=2.0454999999999997`, `p_Simes=1.0000`, `tiempo=6.2s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, bruto, neto, `lo`, `18-21` / `22-26`, `%yr+`, lat `+1/+2`) | REP `<=0,08R` (`n`, bruto, neto, adv, `lo`, `p_ses`, `q_BH`, `p_null`, `%yr+`) | `R` vs Puntos (`DESC -> REP`: `PF_R/pts`, `disp p90/p10`, `alerta`) |
|---|---|---|---|
| `HIST_TORI_k3` (HIST_REF) | n=2, br=+nan, **+nan** (lo=+nan), 18-21:+nan / 22-26:+nan, yr+=nan%, lat=+nan/+nan | n=0, br=+nan, **+nan**, adv=+nan, lo=+nan, **p=1.0000**, q=nan, p_null=1.000, yr+=nan% [sin_filtro n=251->84, neto -1.193->-1.335, fric=0.883R] | DESC PF=99.00/99.00 (sum_pts=+57.7, disp=1.1x, al=False) -> REP PF=0.00/0.00 (sum_pts=+0.0, ok=False) |
| `HIST_TORI_k5` (HIST_REF) | n=13, br=+0.117, **+0.066** (lo=-0.337), 18-21:+nan / 22-26:-0.039, yr+=50%, lat=+0.039/-0.147 | n=1, br=+nan, **+nan**, adv=+nan, lo=+nan, **p=1.0000**, q=nan, p_null=1.000, yr+=nan% [sin_filtro n=249->62, neto -0.434->-0.672, fric=0.412R] | DESC PF=1.16/1.09 (sum_pts=+16.9, disp=2.6x, al=False) -> REP PF=0.00/0.00 (sum_pts=-24.0, ok=False) |

### 2A_ZGAP_NQ_M1_PROPIO (`sym=NQ`, `fric_base=1.5454999999999999`, `fric_adv=2.0454999999999997`, `p_Simes=1.0000`, `tiempo=55.7s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, bruto, neto, `lo`, `18-21` / `22-26`, `%yr+`, lat `+1/+2`) | REP `<=0,08R` (`n`, bruto, neto, adv, `lo`, `p_ses`, `q_BH`, `p_null`, `%yr+`) | `R` vs Puntos (`DESC -> REP`: `PF_R/pts`, `disp p90/p10`, `alerta`) |
|---|---|---|---|
| `HIST_M1_GAPCL` (HIST_REF) | n=142, br=+0.178, **+0.150** (lo=-0.070), 18-21:+nan / 22-26:+0.150, yr+=80%, lat=+0.123/+0.127 | n=44, br=+0.115, **+0.086**, adv=+0.077, lo=-0.257, **p=0.3393**, q=nan, p_null=0.285, yr+=60% [sin_filtro n=154->52, neto +0.122->+0.169, fric=0.026R] | DESC PF=1.25/1.43 (sum_pts=+2532.2, disp=4.3x, al=True) -> REP PF=1.15/1.87 (sum_pts=+1151.7, ok=True) |

Buckets de stop congelados en `DESC` (HIST_M1_GAPCL):
| Bucket stop (pts) | DESC `n` | DESC `mean_R` | DESC `sum_R` | DESC `sum_pts` | REP `n` | REP `mean_R` | REP `sum_R` | REP `sum_pts` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `[0.00, 45.22]` | 36 | -0.139 | -5.02 | -236.0 | 15 | -0.513 | -7.70 | -209.2 |
| `[45.22, 61.50]` | 35 | +0.631 | +22.07 | +1136.9 | 8 | -0.569 | -4.55 | -251.4 |
| `[61.50, 90.16]` | 35 | -0.252 | -8.82 | -685.7 | 10 | +0.517 | +5.17 | +448.0 |
| `(90.16, inf)` | 36 | +0.363 | +13.06 | +2317.0 | 11 | +0.990 | +10.88 | +1164.2 |

### 2B_ZGAP_ES_A_NQ_CRUZADO (`sym=NQ`, `fric_base=1.5454999999999999`, `fric_adv=2.0454999999999997`, `p_Simes=0.5334`, `tiempo=2.6s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, bruto, neto, `lo`, `18-21` / `22-26`, `%yr+`, lat `+1/+2`) | REP `<=0,08R` (`n`, bruto, neto, adv, `lo`, `p_ses`, `q_BH`, `p_null`, `%yr+`) | `R` vs Puntos (`DESC -> REP`: `PF_R/pts`, `disp p90/p10`, `alerta`) |
|---|---|---|---|
| `M1_c0_o0_m0_e11(FAV_LIM)` (DESC_18_26) | n=32, br=+0.747, **+0.694** (lo=+0.208), 18-21:+nan / 22-26:+0.694, yr+=75%, lat=+0.516/+0.089 | n=8, br=-0.001, **-0.053**, adv=-0.070, lo=-1.100, **p=0.5334**, q=0.533, p_null=0.520, yr+=25% | DESC PF=2.17/2.03 (sum_pts=+676.3, disp=2.7x, al=False) -> REP PF=0.93/0.83 (sum_pts=-39.4, ok=False) |
| `HIST_M1_GAPCL` (HIST_REF) | n=0, br=+nan, **+nan** (lo=+nan), 18-21:+nan / 22-26:+nan, yr+=nan%, lat=+nan/+nan | n=0, br=+nan, **+nan**, adv=+nan, lo=+nan, **p=1.0000**, q=nan, p_null=1.000, yr+=nan% | DESC PF=0.00/0.00 (sum_pts=+0.0, disp=nanx, al=False) -> REP PF=0.00/0.00 (sum_pts=+0.0, ok=False) |

Buckets de stop congelados en `DESC` (M1_c0_o0_m0_e11(FAV_LIM)):
| Bucket stop (pts) | DESC `n` | DESC `mean_R` | DESC `sum_R` | DESC `sum_pts` | REP `n` | REP `mean_R` | REP `sum_R` | REP `sum_pts` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `[0.00, 22.38]` | 8 | +1.426 | +11.41 | +239.9 | 2 | +0.921 | +1.84 | +38.2 |
| `[22.38, 27.88]` | 8 | +0.429 | +3.43 | +96.4 | 2 | -1.059 | -2.12 | -55.6 |
| `[27.88, 38.94]` | 8 | -0.049 | -0.39 | -41.6 | 2 | -1.049 | -2.10 | -66.8 |
| `(38.94, inf)` | 8 | +0.970 | +7.76 | +381.6 | 2 | +0.973 | +1.95 | +44.9 |
