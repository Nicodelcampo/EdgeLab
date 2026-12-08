# Rescate Tier 2 (Cruzados) y Tier 3 (Indicadores Propios en `R`) bajo `HOLDOUT-A5` (`2018-01 .. 2026-09`)

Fecha: `2026-12-08` | Script: `tools/rescate_tier2_3_a5.py` | Tiempo total: `1063.8s`
Gobernanza: **0 sesiones `HOLDOUT`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; estándar `R` vs puntos, regímenes causales (`VOL/ESTRES/TASAS/EVENTO`), gestor E-process y pares decorrelacionados intra-familia.

## Resumen ejecutivo por familia (Tier 2 y Tier 3)

| Tier | Familia | Vecindad DESC (`<=0,08R`) | Eleg. `18-26`/`22-26` | `p_Simes` REP | Mejor finalista (`n`, neto `R`, `PF_R/pts`, `p_ses`, `q_BH`) | Pares decorr. | Veredicto A5 |
|---|---|---|---:|---:|---|---:|---|
| TIER2 | **T2_1_U1_ES_A_NQ_CRUZADO** | 23/193 | 2/4 | 0.0000 | `esc2_N0_x2_AH1_E1A_T2` (DESC_22_26): n=12, **+0.120 R**, PF_R/pts=99.00/99.00, p=0.0000, q=0.000 | 7 | PISTA_REGIMEN_DEBIL |
| TIER2 | **T2_2_U1_NQ_A_ES_CRUZADO** | 21/207 | 1/1 | 0.7587 | `esc2_N1_x2_AH0_RET10_T1` (DESC_22_26): n=11, **+0.020 R**, PF_R/pts=1.23/0.82, p=0.3793, q=0.759 | 0 | DESCARTADA_EN_A5 |
| TIER2 | **T2_3_U1_NQ_A_YM_CRUZADO** | 21/213 | 1/0 | 0.5661 | `esc2_N0_x1_AH1_VOL_VUELTA_T1` (DESC_18_26): n=14, **-0.037 R**, PF_R/pts=0.92/0.77, p=0.5661, q=0.566 | 6 | DESCARTADA_EN_A5 |
| TIER3 | **T3_1A_DOBLE_RETROCESO_NQ** | 14/144 | 0/0 | 1.0000 | `HIST_DR_BASE` (HIST_REF): n=509, **-0.041 R**, PF_R/pts=0.88/0.96, p=0.8684, q=nan | 0 | DESCARTADA_EN_A5 |
| TIER3 | **T3_1B_DOBLE_RETROCESO_ES** | 18/144 | 0/0 | 1.0000 | `HIST_DR_BASE` (HIST_REF): n=369, **-0.019 R**, PF_R/pts=0.93/0.88, p=0.6960, q=nan | 5 | DESCARTADA_EN_A5 |
| TIER3 | **T3_1C_DOBLE_RETROCESO_ES_NQ** | 16/144 | 0/0 | 1.0000 | `HIST_DR_BASE` (HIST_REF): n=223, **+0.145 R**, PF_R/pts=1.28/1.35, p=0.0366, q=nan | 0 | PISTA_REGIMEN_DEBIL |
| TIER3 | **T3_2A_SEGUNDO_INTENTO_NQ** | 17/144 | 1/3 | 0.0001 | `N2_r1_ah0_d0_CONF_Z1` (DESC_22_26): n=16, **+0.212 R**, PF_R/pts=10.44/20.08, p=0.0000, q=0.000 | 0 | **CANDIDATA A HOLDOUT A5** |
| TIER3 | **T3_2B_SEGUNDO_INTENTO_ES_NQ** | 3/41 | 0/0 | 1.0000 | `HIST_SI_BASE` (HIST_REF): n=17, **+0.048 R**, PF_R/pts=1.37/1.13, p=0.3391, q=nan | 0 | DESCARTADA_EN_A5 |
| TIER3 | **T3_3_EXPANSION_ZONAS_NQ** | 15/60 | 0/3 | 0.8325 | `v1_R1_nz1_vel2_CON_E1A_ZONAS` (DESC_22_26): n=12, **-0.283 R**, PF_R/pts=0.59/0.25, p=0.7953, q=0.833 | 3 | DESCARTADA_EN_A5 |
| TIER3 | **T3_4_ESPEJO_REGLA_NQ** | 4/72 | 0/0 | 1.0000 | `HIST_ER_BASE` (HIST_REF): n=1367, **-0.015 R**, PF_R/pts=0.96/1.01, p=0.7117, q=nan | 0 | DESCARTADA_EN_A5 |

---

## Detalle por familia (`R` vs Puntos, Regímenes, E-Process y Pares Decorrelacionados)

### T2_1_U1_ES_A_NQ_CRUZADO (TIER2, `sym=NQ`, `p_Simes=0.0000`, `tiempo=67.1s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `esc2_N0_x2_AH1_E1A_T1` (DESC_18_26) | n=43, **+0.099** (+0.087/+0.106), lat=+0.197/+0.462 | n=16, **-0.060**, adv=-0.076, **p=0.7354**, q=0.947, null=0.750 | PF=0.55/0.66, disp=2.7x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 1.57->1.57 |
| `esc2_N0_x0_AH0_VOL_VUELTA_T1` (DESC_18_26) | n=40, **+0.317** (+0.271/+0.330), lat=+0.149/+0.277 | n=10, **-0.464**, adv=-0.483, **p=0.9468**, q=0.947, null=0.955 | PF=0.37/0.39, disp=1.9x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 1.91->1.22 |
| `esc2_N0_x2_AH1_E1A_T3` (DESC_22_26) | n=29, **+0.147** (+nan/+0.147), lat=+0.160/+0.462 | n=12, **+0.056**, adv=+0.040, **p=0.2916**, q=0.729, null=0.645 | PF=1.63/3.56, disp=2.8x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 4.63->4.63 |
| `esc2_N0_x2_AH1_E1A_T2` (DESC_22_26) | n=29, **+0.101** (+nan/+0.101), lat=+0.112/+0.450 | n=12, **+0.120**, adv=+0.104, **p=0.0000**, q=0.000, null=0.595 | PF=99.00/99.00, disp=2.8x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 4.10->4.10 |
| `esc1_N0_x2_AH1_E1A_T3` (DESC_22_26) | n=99, **+0.068** (+nan/+0.068), lat=+0.103/+0.160 | n=34, **-0.126**, adv=-0.142, **p=0.9267**, q=0.947, null=0.895 | PF=0.49/0.49, disp=3.1x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 0.55->0.20 |
| `BASE_U1_ESCALA1` (HIST_REF) | n=120, **-0.111** (-0.149/-0.098), lat=-0.120/+0.004 | n=36, **-0.230**, adv=-0.247, **p=0.9954**, q=nan, null=0.995 | PF=0.34/0.35, disp=2.6x, ok=False | `SIN_SENAL` | E-proc `Ret/MDD` -0.92->-0.88 |

Pares decorrelacionados intra-familia en `DESC -> REP` (T2_1_U1_ES_A_NQ_CRUZADO):
- `esc2_N0_x0_AH0_VOL_VUELTA_T1` + `esc2_N0_x2_AH1_E1A_T2`: `corr=+0.04->-0.06`, `Sh combo=1.02->-0.84`, veredicto=`NO_CONFIRMA`
- `esc2_N0_x2_AH1_E1A_T1` + `esc2_N0_x0_AH0_VOL_VUELTA_T1`: `corr=-0.11->-0.05`, `Sh combo=2.75->-0.85`, veredicto=`NO_CONFIRMA`
- `esc2_N0_x2_AH1_E1A_T1` + `esc1_N0_x2_AH1_E1A_T3`: `corr=+0.14->-0.00`, `Sh combo=2.33->-0.96`, veredicto=`NO_CONFIRMA`
- `esc1_N0_x2_AH1_E1A_T3` + `esc2_N0_x2_AH1_E1A_T2`: `corr=+0.36->-0.02`, `Sh combo=0.80->-0.97`, veredicto=`NO_CONFIRMA`
- `esc2_N0_x2_AH1_E1A_T3` + `esc1_N0_x2_AH1_E1A_T3`: `corr=+0.45->+0.37`, `Sh combo=0.83->-0.97`, veredicto=`NO_CONFIRMA`

### T2_2_U1_NQ_A_ES_CRUZADO (TIER2, `sym=ES`, `p_Simes=0.7587`, `tiempo=75.8s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `esc2_N1_x1_AH0_VOL_VUELTA_T1` (DESC_18_26) | n=36, **+0.265** (+0.312/+0.172), lat=+0.270/+0.270 | n=16, **-0.282**, adv=-0.303, **p=0.9249**, q=0.925, null=0.835 | PF=0.32/0.30, disp=2.6x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 1.01->0.47 |
| `esc2_N1_x2_AH0_RET10_T1` (DESC_22_26) | n=61, **+0.044** (+nan/+0.044), lat=+0.023/+0.024 | n=11, **+0.020**, adv=+0.012, **p=0.3793**, q=0.759, null=0.660 | PF=1.23/0.82, disp=4.9x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 2.16->2.16 |
| `BASE_U1_ESCALA1` (HIST_REF) | n=589, **-0.016** (-0.018/-0.014), lat=-0.017/-0.010 | n=202, **-0.016**, adv=-0.029, **p=0.7680**, q=nan, null=0.740 | PF=0.87/0.79, disp=8.4x, ok=False | `SIN_SENAL` | E-proc `Ret/MDD` -0.71->-0.83 |

### T2_3_U1_NQ_A_YM_CRUZADO (TIER2, `sym=YM`, `p_Simes=0.5661`, `tiempo=74.8s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `esc2_N0_x1_AH1_VOL_VUELTA_T1` (DESC_18_26) | n=31, **+0.291** (+0.413/+0.142), lat=+0.199/+0.215 | n=14, **-0.037**, adv=-0.059, **p=0.5661**, q=0.566, null=0.620 | PF=0.92/0.77, disp=2.2x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 2.88->1.96 |
| `BASE_U1_ESCALA1` (HIST_REF) | n=302, **-0.093** (-0.092/-0.094), lat=-0.082/-0.069 | n=71, **-0.060**, adv=-0.078, **p=0.8404**, q=nan, null=0.830 | PF=0.72/0.58, disp=3.4x, ok=False | `SIN_SENAL` | E-proc `Ret/MDD` -0.91->-0.89 |

Pares decorrelacionados intra-familia en `DESC -> REP` (T2_3_U1_NQ_A_YM_CRUZADO):
- `esc2_N0_x1_AH1_RET10_T1` + `esc2_N0_x0_AH1_VOL_VUELTA_T1`: `corr=+0.19->-0.72`, `Sh combo=0.64->1.01`, veredicto=`PARCIAL_OOS`
- `esc2_N0_x1_AH1_VOL_VUELTA_T1` + `esc2_N0_x0_AH1_VOL_VUELTA_T1`: `corr=+0.20->+0.01`, `Sh combo=0.76->0.91`, veredicto=`PARCIAL_OOS`
- `esc2_N0_x0_AH1_VOL_VUELTA_T1` + `esc0_N0_x0_AH0_VOL_VUELTA_T1`: `corr=+0.00->+0.05`, `Sh combo=0.68->0.70`, veredicto=`PARCIAL_OOS`
- `esc2_N0_x1_AH1_VOL_VUELTA_T1` + `esc2_N0_x1_AH1_RET10_T1`: `corr=+0.39->+0.50`, `Sh combo=0.73->-0.39`, veredicto=`NO_CONFIRMA`
- `esc2_N0_x1_AH1_VOL_VUELTA_T1` + `esc0_N0_x0_AH0_VOL_VUELTA_T1`: `corr=-0.05->+0.01`, `Sh combo=0.86->-0.48`, veredicto=`NO_CONFIRMA`

### T3_1A_DOBLE_RETROCESO_NQ (TIER3, `sym=NQ`, `p_Simes=1.0000`, `tiempo=12.3s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `HIST_DR_BASE` (HIST_REF) | n=1565, **-0.012** (-0.019/-0.008), lat=-0.011/-0.013 | n=509, **-0.041**, adv=-0.049, **p=0.8684**, q=nan, null=0.885 | PF=0.88/0.96, disp=7.2x, ok=False | `SIN_SENAL` | E-proc `Ret/MDD` -0.61->-0.58 |

### T3_1B_DOBLE_RETROCESO_ES (TIER3, `sym=ES`, `p_Simes=1.0000`, `tiempo=8.9s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `HIST_DR_BASE` (HIST_REF) | n=1050, **-0.044** (-0.051/-0.041), lat=-0.037/-0.027 | n=369, **-0.019**, adv=-0.042, **p=0.6960**, q=nan, null=0.735 | PF=0.93/0.88, disp=3.9x, ok=False | `SIN_SENAL` | E-proc `Ret/MDD` -0.95->-0.65 |

Pares decorrelacionados intra-familia en `DESC -> REP` (T3_1B_DOBLE_RETROCESO_ES):
- `m0_r2_i1_rt1_P2_2R` + `m1_r2_i0_rt1_P2_3R`: `corr=+0.15->+0.09`, `Sh combo=0.70->-0.08`, veredicto=`NO_CONFIRMA`
- `m0_r2_i1_rt1_P2_MM` + `m1_r2_i0_rt1_P2_3R`: `corr=+0.20->+0.12`, `Sh combo=0.73->-0.13`, veredicto=`NO_CONFIRMA`
- `m0_r2_i1_rt1_P2_ATR_MM` + `m1_r2_i0_rt1_P2_3R`: `corr=+0.17->+0.16`, `Sh combo=0.60->-0.24`, veredicto=`NO_CONFIRMA`
- `m0_r2_i0_rt1_P2_MM` + `m1_r2_i0_rt1_P2_3R`: `corr=+0.33->-0.01`, `Sh combo=0.59->-0.40`, veredicto=`NO_CONFIRMA`
- `m0_r2_i1_rt1_P2_3R` + `m1_r2_i0_rt1_P2_3R`: `corr=+0.33->+0.37`, `Sh combo=0.58->-0.67`, veredicto=`NO_CONFIRMA`

### T3_1C_DOBLE_RETROCESO_ES_NQ (TIER3, `sym=NQ`, `p_Simes=1.0000`, `tiempo=8.7s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `HIST_DR_BASE` (HIST_REF) | n=648, **-0.115** (-0.071/-0.135), lat=-0.076/-0.062 | n=223, **+0.145**, adv=+0.128, **p=0.0366**, q=nan, null=0.050 | PF=1.28/1.35, disp=2.9x, ok=True | `REGIMEN_VOL_BAJA` (exc `VOL_MEDIA` -> REP `+0.192`) | E-proc `Ret/MDD` -0.67->-0.73 |

### T3_2A_SEGUNDO_INTENTO_NQ (TIER3, `sym=NQ`, `p_Simes=0.0001`, `tiempo=100.8s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `N0_r2_ah2_d0_CONF_2R` (DESC_18_26) | n=207, **+0.163** (+0.238/+0.115), lat=+0.143/+0.114 | n=72, **-0.134**, adv=-0.149, **p=0.8095**, q=0.809, null=0.795 | PF=0.79/0.62, disp=4.3x, ok=False | `REGIMEN_ESTRES` (exc `CONTANGO` -> REP `-0.216`) | E-proc `Ret/MDD` 1.44->1.57 |
| `N0_r1_ah0_d0_CONF_Z1` (DESC_22_26) | n=24, **+0.143** (+nan/+0.143), lat=+0.189/+0.120 | n=13, **-0.065**, adv=-0.080, **p=0.6541**, q=0.809, null=0.620 | PF=0.73/0.82, disp=3.1x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 2.42->2.42 |
| `N0_r2_ah2_d0_CONF_Z1` (DESC_22_26) | n=56, **+0.075** (+nan/+0.075), lat=+0.060/+0.013 | n=28, **-0.051**, adv=-0.064, **p=0.6827**, q=0.809, null=0.710 | PF=0.73/0.84, disp=4.0x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 1.00->0.54 |
| `N2_r1_ah0_d0_CONF_Z1` (DESC_22_26) | n=26, **+0.097** (+nan/+0.097), lat=+0.160/+0.154 | n=16, **+0.212**, adv=+0.197, **p=0.0000**, q=0.000, null=0.005 | PF=10.44/20.08, disp=3.6x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 4.17->4.17 |
| `HIST_SI_BASE` (HIST_REF) | n=752, **-0.057** (-0.104/-0.030), lat=-0.052/-0.030 | n=223, **-0.043**, adv=-0.057, **p=0.8585**, q=nan, null=0.840 | PF=0.80/0.84, disp=4.1x, ok=False | `SIN_SENAL` | E-proc `Ret/MDD` -0.96->-0.98 |

### T3_2B_SEGUNDO_INTENTO_ES_NQ (TIER3, `sym=NQ`, `p_Simes=1.0000`, `tiempo=79.5s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `HIST_SI_BASE` (HIST_REF) | n=82, **-0.091** (+0.052/-0.161), lat=+0.104/+0.306 | n=17, **+0.048**, adv=+0.028, **p=0.3391**, q=nan, null=0.320 | PF=1.37/1.13, disp=2.0x, ok=True | `SIN_SENAL` | E-proc `Ret/MDD` -0.69->-0.62 |

### T3_3_EXPANSION_ZONAS_NQ (TIER3, `sym=NQ`, `p_Simes=0.8325`, `tiempo=51.5s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `v1_R1_nz1_vel2_CON_E1C_A` (DESC_22_26) | n=27, **+0.426** (+nan/+0.426), lat=-0.078/-0.087 | n=12, **-0.306**, adv=-0.317, **p=0.8239**, q=0.833, null=0.895 | PF=0.56/0.24, disp=3.1x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 1.08->1.13 |
| `v1_R1_nz1_vel2_CON_E1A_A` (DESC_22_26) | n=27, **+0.410** (+nan/+0.410), lat=+0.019/+0.076 | n=12, **-0.313**, adv=-0.324, **p=0.8325**, q=0.833, null=0.895 | PF=0.55/0.23, disp=3.1x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 0.99->1.04 |
| `v1_R1_nz1_vel2_CON_E1A_ZONAS` (DESC_22_26) | n=27, **+0.407** (+nan/+0.407), lat=-0.022/+0.049 | n=12, **-0.283**, adv=-0.293, **p=0.7953**, q=0.833, null=0.885 | PF=0.59/0.25, disp=3.1x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 1.12->1.04 |
| `HIST_EZ_BASE` (HIST_REF) | n=7, **-0.251** (+nan/+0.078), lat=-0.267/-0.177 | n=2, **+nan**, adv=+nan, **p=1.0000**, q=nan, null=1.000 | PF=0.00/0.00, disp=1.7x, ok=False | `-` |

Pares decorrelacionados intra-familia en `DESC -> REP` (T3_3_EXPANSION_ZONAS_NQ):
- `v0_R0_nz1_vel2_FAV_E1A_1R` + `v1_R1_nz2_vel2_FAV_E1A_1R`: `corr=+0.13->+0.00`, `Sh combo=0.69->0.66`, veredicto=`PARCIAL_OOS`
- `v0_R0_nz2_vel2_FAV_E1A_1R` + `v1_R1_nz2_vel2_FAV_E1A_1R`: `corr=+0.15->-0.14`, `Sh combo=0.63->0.61`, veredicto=`PARCIAL_OOS`
- `v0_R0_nz1_vel2_FAV_E1A_1R` + `v0_R0_nz2_vel2_FAV_E1A_1R`: `corr=+0.43->+0.52`, `Sh combo=0.62->-1.96`, veredicto=`NO_CONFIRMA`

### T3_4_ESPEJO_REGLA_NQ (TIER3, `sym=NQ`, `p_Simes=1.0000`, `tiempo=368.4s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `HIST_ER_BASE` (HIST_REF) | n=4508, **-0.043** (-0.037/-0.044), lat=-0.045/-0.051 | n=1367, **-0.015**, adv=-0.033, **p=0.7117**, q=nan, null=0.700 | PF=0.96/1.01, disp=2.2x, ok=False | `SIN_SENAL` | E-proc `Ret/MDD` -0.92->-0.92 |
