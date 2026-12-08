# Re-corrida con Enfoque Macro (`M5` y `M15`) bajo `HOLDOUT-A5` (`2018-01 .. 2026-09`)

Fecha: `2026-12-08` | Script: `tools/rescate_macro_tf_a5.py` | Tiempo total: `509.1s`
Gobernanza: **0 sesiones `HOLDOUT`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; estándar `R` vs puntos, regímenes causales, E-process y pares decorrelacionados intra-familia.

| TF | Familia | Vecindad DESC (`<=0,08R`) | Eleg. `18-26`/`22-26` | `p_Simes` REP | Mejor finalista (`n`, neto `R`, `PF_R/pts`, `p_ses`, `q_BH`) | Pares decorr. | Veredicto A5 |
|---|---|---|---:|---:|---|---:|---|
| M5 | **MAC_1A_TORI_NQ_M5** | 22/110 | 0/1 | 0.4791 | `k2_g1_enf0_A_F_CIE_SWING_100_S_LINEA` (DESC_22_26): n=169, **+0.007 R**, PF_R/pts=1.01/1.30, p=0.4791, q=0.479 | 8 | DESCARTADA_EN_A5 |
| M5 | **MAC_2A_ZGAP_NQ_M5** | 10/29 | 0/0 | 1.0000 | `HIST_M1_GAPCL` (HIST_REF): n=39, **+0.168 R**, PF_R/pts=1.49/0.91, p=0.1933, q=nan | 0 | DESCARTADA_EN_A5 |
| M5 | **MAC_3_CVGAP2_NQ_A_ES_M5** | 49/91 | 3/2 | 0.4764 | `M1_pt2_ex1_CONF_S_EXT_2R` (DESC_22_26): n=15, **+0.015 R**, PF_R/pts=1.41/2.97, p=0.3292, q=0.476 | 27 | DESCARTADA_EN_A5 |
| M5 | **MAC_4A_DOBLE_RETRO_NQ_M5** | 27/144 | 1/5 | 0.7111 | `m0_r2_i0_rt1_P2_2R` (DESC_22_26): n=15, **+0.302 R**, PF_R/pts=1.83/1.47, p=0.1722, q=0.711 | 0 | DESCARTADA_EN_A5 |
| M5 | **MAC_5_CONF_CVR_NQ_M5** | 30/146 | 0/0 | 1.0000 | `HIST_CONF_TOP1` (HIST_REF): n=29, **+0.075 R**, PF_R/pts=1.12/0.90, p=0.3936, q=nan | 2 | DESCARTADA_EN_A5 |
| M5 | **MAC_6A_ESPEJO_REGLA_NQ_M5** | 10/72 | 0/1 | 0.4123 | `d0_e1_rth1_ef0_sm1` (DESC_22_26): n=43, **+0.029 R**, PF_R/pts=1.08/1.35, p=0.4123, q=0.412 | 0 | DESCARTADA_EN_A5 |
| M5 | **MAC_7_SEGUNDO_INTENTO_NQ_M5** | 13/63 | 0/0 | 1.0000 | `HIST_SI_BASE` (HIST_REF): n=35, **+0.029 R**, PF_R/pts=1.31/1.84, p=0.3098, q=nan | 0 | DESCARTADA_EN_A5 |
| M15 | **MAC_1B_TORI_NQ_M15** | 34/110 | 0/2 | 0.4647 | `k0_g2_enf1_REV_CIE_CORTO_45_S_ESTRUCTURA55` (DESC_22_26): n=67, **+0.079 R**, PF_R/pts=1.20/1.22, p=0.2324, q=0.465 | 11 | DESCARTADA_EN_A5 |
| M15 | **MAC_2B_ZGAP_NQ_M15** | 7/25 | 1/1 | 0.0504 | `M1_c0_o0_m1_e11(FAV_LIM)` (DESC_18_26): n=651, **+0.112 R**, PF_R/pts=1.16/1.15, p=0.0504, q=0.050 | 1 | PISTA_REGIMEN_DEBIL |
| M15 | **MAC_4B_DOBLE_RETRO_NQ_M15** | 38/144 | 0/5 | 0.4309 | `m0_r2_i0_rt1_P2_2R` (DESC_22_26): n=14, **+0.143 R**, PF_R/pts=1.36/1.33, p=0.3212, q=0.431 | 0 | DESCARTADA_EN_A5 |
| M15 | **MAC_6B_ESPEJO_REGLA_NQ_M15** | 6/72 | 0/0 | 1.0000 | `HIST_ER_BASE` (HIST_REF): n=601, **+0.004 R**, PF_R/pts=1.01/1.01, p=0.4688, q=nan | 0 | DESCARTADA_EN_A5 |

---

## Detalle por familia (`R` vs Puntos, Regímenes, E-Process y Pares Decorrelacionados)

### MAC_1A_TORI_NQ_M5 (`M5`, `sym=NQ`, `p_Simes=0.4791`, `tiempo=14.1s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `k2_g1_enf0_A_F_CIE_SWING_100_S_LINEA` (DESC_22_26) | n=501, **+0.134** (+nan/+0.134), lat=+0.124/+0.095 | n=169, **+0.007**, adv=-0.005, **p=0.4791**, q=0.479, null=0.545 | PF=1.01/1.30, disp=4.6x, ok=True | `REGIMEN_VOL_MEDIA` (exc `VOL_BAJA` -> REP `-0.005`) | E-proc `Ret/MDD` 2.40->4.61 |
| `HIST_TORI_k3` (HIST_REF) | n=76, **-0.097** (+0.122/-0.170), lat=-0.006/+0.010 | n=19, **-0.536**, adv=-0.552, **p=0.9902**, q=nan, null=0.975 | PF=0.36/0.55, disp=3.8x, ok=False | `REGIMEN_ZIRP_BAJA` (exc `ALTA_TASA` -> REP `-0.440`) | E-proc `Ret/MDD` -0.87->-0.67 |
| `HIST_TORI_k5` (HIST_REF) | n=199, **-0.022** (+0.110/-0.085), lat=-0.018/-0.052 | n=61, **-0.292**, adv=-0.305, **p=0.9950**, q=nan, null=0.995 | PF=0.52/0.45, disp=4.6x, ok=False | `REGIMEN_VOL_MEDIA` (exc `VOL_ALTA` -> REP `-0.259`) | E-proc `Ret/MDD` -0.60->-0.43 |

Pares decorrelacionados intra-familia en `DESC -> REP` (MAC_1A_TORI_NQ_M5):
- `k2_g1_enf0_A_F_CIE_SWING_100_S_LINEA` + `k1_g1_enf0_A_F_SIG_SWING_100_S_LINEA`: `corr=+0.36->+0.45`, `Sh combo=0.80->0.36`, veredicto=`PARCIAL_OOS`
- `k1_g1_enf0_A_F_SIG_SWING_100_S_LINEA` + `k0_g1_enf0_A_F_CIE_SWING_100_S_LINEA`: `corr=+0.41->+0.47`, `Sh combo=0.64->0.30`, veredicto=`PARCIAL_OOS`
- `k2_g1_enf0_A_F_SIG_SWING_100_S_LINEA` + `k1_g1_enf0_A_F_SIG_SWING_100_S_LINEA`: `corr=+0.36->+0.44`, `Sh combo=0.80->0.28`, veredicto=`PARCIAL_OOS`
- `k2_g1_enf0_A_F_CIE_SWING_100_S_LINEA` + `k1_g1_enf0_A_F_CIE_SWING_100_S_LINEA`: `corr=+0.36->+0.46`, `Sh combo=0.79->0.24`, veredicto=`PARCIAL_OOS`
- `k1_g1_enf0_A_F_CIE_SWING_100_S_LINEA` + `k0_g1_enf0_A_F_CIE_SWING_100_S_LINEA`: `corr=+0.41->+0.49`, `Sh combo=0.62->0.18`, veredicto=`PARCIAL_OOS`

### MAC_2A_ZGAP_NQ_M5 (`M5`, `sym=NQ`, `p_Simes=1.0000`, `tiempo=78.5s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `HIST_M1_GAPCL` (HIST_REF) | n=106, **+0.038** (+0.002/+0.044), lat=+0.096/+0.109 | n=39, **+0.168**, adv=+0.163, **p=0.1933**, q=nan, null=0.160 | PF=1.49/0.91, disp=5.1x, ok=True | `REGIMEN_VOL_MEDIA` (exc `VOL_BAJA` -> REP `+0.116`) | E-proc `Ret/MDD` 1.08->0.44 |

### MAC_3_CVGAP2_NQ_A_ES_M5 (`M5`, `sym=ES`, `p_Simes=0.4764`, `tiempo=17.5s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `50T_vw1_pt1_CONF_2R_hr2` (DESC_18_26) | n=51, **+0.056** (+0.082/+0.028), lat=+0.049/+0.047 | n=14, **-0.150**, adv=-0.154, **p=0.9762**, q=0.976, null=0.995 | PF=0.03/0.05, disp=3.3x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 0.46->0.46 |
| `50T_pt1_ex1_MERC_S_EXT_2R` (DESC_18_26) | n=73, **+0.036** (+0.064/+0.004), lat=+0.038/+0.034 | n=18, **+0.012**, adv=+0.009, **p=0.3811**, q=0.476, null=0.330 | PF=1.24/2.14, disp=3.9x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 2.64->2.64 |
| `50T_pt1_ex1_MERC_S_EXT_MID50` (DESC_18_26) | n=73, **+0.036** (+0.064/+0.004), lat=+0.038/+0.034 | n=18, **+0.012**, adv=+0.009, **p=0.3811**, q=0.476, null=0.330 | PF=1.24/2.14, disp=3.9x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 2.64->2.64 |
| `M1_pt2_ex1_CONF_S_EXT_2R` (DESC_22_26) | n=49, **+0.038** (+nan/+0.038), lat=-0.002/-0.004 | n=15, **+0.015**, adv=+0.012, **p=0.3292**, q=0.476, null=0.745 | PF=1.41/2.97, disp=6.5x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 6.35->6.35 |
| `M1_pt2_ex1_CONF_S_E1_2R` (DESC_22_26) | n=49, **+0.040** (+nan/+0.040), lat=-0.002/-0.005 | n=15, **+0.015**, adv=+0.011, **p=0.3419**, q=0.476, null=0.750 | PF=1.37/2.97, disp=6.7x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 6.25->6.25 |
| `HIST_EXACTA` (HIST_REF) | n=5, **-0.202** (+nan/+nan), lat=-0.204/-0.202 | n=0, **+nan**, adv=+nan, **p=1.0000**, q=nan, null=1.000 | PF=0.00/0.00, disp=nanx, ok=False | `-` |

Pares decorrelacionados intra-familia en `DESC -> REP` (MAC_3_CVGAP2_NQ_A_ES_M5):
- `M1_pt1_ex1_MERC_S_EXT_MID50` + `50T_pt2_ex1_CONF_S_E1_MID50`: `corr=+0.04->-0.00`, `Sh combo=0.93->1.46`, veredicto=`CONFIRMADO_OOS`
- `M1_pt1_ex1_MERC_S_EXT_2R` + `50T_pt2_ex1_CONF_S_E1_MID50`: `corr=+0.04->-0.00`, `Sh combo=0.95->1.35`, veredicto=`CONFIRMADO_OOS`
- `50T_pt1_ex1_MERC_S_EXT_2R` + `50T_pt2_ex1_CONF_S_E1_MID50`: `corr=+0.31->+0.49`, `Sh combo=1.02->1.30`, veredicto=`CONFIRMADO_OOS`
- `50T_pt1_ex1_MERC_S_EXT_MID50` + `50T_pt2_ex1_CONF_S_E1_MID50`: `corr=+0.31->+0.49`, `Sh combo=1.02->1.30`, veredicto=`CONFIRMADO_OOS`
- `50T_pt1_ex1_MERC_S_EXT_2R` + `M1_pt1_ex1_MERC_S_EXT_MID50`: `corr=+0.21->+0.01`, `Sh combo=1.11->0.46`, veredicto=`CONFIRMADO_OOS`

### MAC_4A_DOBLE_RETRO_NQ_M5 (`M5`, `sym=NQ`, `p_Simes=0.7111`, `tiempo=11.6s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `m0_r2_i1_rt1_P2_MM` (DESC_18_26) | n=31, **+0.143** (+0.244/+0.059), lat=+0.128/+0.131 | n=9, **-0.383**, adv=-0.387, **p=0.9939**, q=0.994, null=0.990 | PF=0.05/0.09, disp=3.2x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 0.24->0.15 |
| `m0_r2_i0_rt1_P2_2R` (DESC_22_26) | n=30, **+0.241** (+nan/+0.241), lat=-0.043/-0.045 | n=15, **+0.302**, adv=+0.298, **p=0.1722**, q=0.711, null=0.245 | PF=1.83/1.47, disp=5.1x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 3.86->3.12 |
| `m0_r2_i0_rt1_P2_3R` (DESC_22_26) | n=30, **+0.257** (+nan/+0.257), lat=-0.021/-0.025 | n=15, **+0.227**, adv=+0.223, **p=0.2678**, q=0.711, null=0.340 | PF=1.52/1.50, disp=5.1x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 3.53->2.77 |
| `m0_r2_i0_rt1_P2_ATR_2R` (DESC_22_26) | n=30, **+0.223** (+nan/+0.223), lat=-0.032/-0.030 | n=15, **+0.060**, adv=+0.057, **p=0.4181**, q=0.711, null=0.505 | PF=1.14/1.18, disp=3.8x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 2.49->1.98 |
| `m1_r2_i0_rt1_P2_ATR_2R` (DESC_22_26) | n=22, **+0.144** (+nan/+0.144), lat=-0.006/-0.011 | n=11, **-0.044**, adv=-0.046, **p=0.5926**, q=0.711, null=0.620 | PF=0.81/2.02, disp=3.4x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 1.83->1.83 |
| `m1_r2_i0_rt1_P2_ATR_3R` (DESC_22_26) | n=22, **+0.144** (+nan/+0.144), lat=+0.016/+0.012 | n=11, **-0.044**, adv=-0.046, **p=0.5926**, q=0.711, null=0.620 | PF=0.81/2.02, disp=3.4x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 1.83->1.83 |
| `HIST_DR_BASE` (HIST_REF) | n=1561, **-0.010** (-0.042/+0.012), lat=-0.005/+0.001 | n=507, **-0.053**, adv=-0.061, **p=0.8704**, q=nan, null=0.865 | PF=0.87/0.89, disp=7.1x, ok=False | `SIN_SENAL` | E-proc `Ret/MDD` -0.64->-0.72 |

### MAC_5_CONF_CVR_NQ_M5 (`M5`, `sym=NQ`, `p_Simes=1.0000`, `tiempo=7.2s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `HIST_CONF_TOP1` (HIST_REF) | n=80, **+0.254** (+0.033/+0.354), lat=+0.140/+0.023 | n=29, **+0.075**, adv=+0.060, **p=0.3936**, q=nan, null=0.430 | PF=1.12/0.90, disp=2.9x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 1.99->1.28 |
| `HIST_CONF_TOP2` (HIST_REF) | n=37, **-0.009** (+0.307/-0.083), lat=-0.083/-0.087 | n=10, **-0.377**, adv=-0.384, **p=0.9457**, q=nan, null=0.900 | PF=0.30/0.65, disp=4.5x, ok=False | `REGIMEN_ESTRES` (exc `CONTANGO` -> REP `-0.437`) | E-proc `Ret/MDD` -0.58->-0.70 |

Pares decorrelacionados intra-familia en `DESC -> REP` (MAC_5_CONF_CVR_NQ_M5):
- `HIST_CONF_TOP1` + `w1_g1_r0_ny1_REV_SIG_ORIG_100_EXT`: `corr=-0.03->+0.02`, `Sh combo=0.85->0.58`, veredicto=`CONFIRMADO_OOS`
- `HIST_CONF_TOP1` + `w1_g1_r1_ny1_REV_SIG_ORIG_100_EXT`: `corr=-0.03->+0.02`, `Sh combo=0.85->0.58`, veredicto=`CONFIRMADO_OOS`

### MAC_6A_ESPEJO_REGLA_NQ_M5 (`M5`, `sym=NQ`, `p_Simes=0.4123`, `tiempo=83.7s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `d0_e1_rth1_ef0_sm1` (DESC_22_26) | n=110, **+0.210** (+nan/+0.210), lat=+0.212/+0.120 | n=43, **+0.029**, adv=+0.016, **p=0.4123**, q=0.412, null=0.355 | PF=1.08/1.35, disp=3.6x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 5.07->4.42 |
| `HIST_ER_BASE` (HIST_REF) | n=3531, **-0.041** (-0.024/-0.047), lat=-0.003/-0.034 | n=1132, **-0.076**, adv=-0.092, **p=0.9909**, q=nan, null=0.995 | PF=0.84/0.82, disp=2.8x, ok=False | `SIN_SENAL` | E-proc `Ret/MDD` -0.97->-0.94 |

### MAC_7_SEGUNDO_INTENTO_NQ_M5 (`M5`, `sym=NQ`, `p_Simes=1.0000`, `tiempo=19.9s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `HIST_SI_BASE` (HIST_REF) | n=112, **-0.020** (-0.018/-0.021), lat=+0.010/+0.054 | n=35, **+0.029**, adv=+0.015, **p=0.3098**, q=nan, null=0.330 | PF=1.31/1.84, disp=3.4x, ok=True | `REGIMEN_VOL_MEDIA` (exc `VOL_BAJA` -> REP `+0.012`) | E-proc `Ret/MDD` -0.17->-0.07 |

### MAC_1B_TORI_NQ_M15 (`M15`, `sym=NQ`, `p_Simes=0.4647`, `tiempo=5.2s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `k0_g2_enf1_REV_CIE_CORTO_45_S_ESTRUCTURA55` (DESC_22_26) | n=187, **+0.135** (+nan/+0.135), lat=+0.055/+0.048 | n=67, **+0.079**, adv=+0.067, **p=0.2324**, q=0.465, null=0.280 | PF=1.20/1.22, disp=4.7x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 3.46->3.98 |
| `k2_g1_enf1_REV_CIE_SWING_100_S_LINEA` (DESC_22_26) | n=198, **+0.203** (+nan/+0.203), lat=+0.188/+0.209 | n=65, **-0.085**, adv=-0.094, **p=0.6691**, q=0.669, null=0.755 | PF=0.88/0.98, disp=4.2x, ok=False | `REGIMEN_VOL_ALTA` (exc `VOL_MEDIA` -> REP `-0.074`) | E-proc `Ret/MDD` 1.24->1.16 |
| `HIST_TORI_k3` (HIST_REF) | n=141, **+0.047** (-0.076/+0.115), lat=+0.041/+0.120 | n=43, **-0.326**, adv=-0.340, **p=0.9747**, q=nan, null=0.965 | PF=0.55/0.62, disp=4.1x, ok=False | `REGIMEN_DIA_NORMAL` (exc `EVENTO_MACRO` -> REP `-0.353`) | E-proc `Ret/MDD` -0.39->-0.39 |
| `HIST_TORI_k5` (HIST_REF) | n=253, **+0.046** (+0.124/-0.006), lat=+0.048/+0.022 | n=72, **+0.122**, adv=+0.113, **p=0.1125**, q=nan, null=0.095 | PF=1.34/1.68, disp=5.0x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 2.00->1.29 |

Pares decorrelacionados intra-familia en `DESC -> REP` (MAC_1B_TORI_NQ_M15):
- `k0_g2_enf1_REV_CIE_SWING_100_S_LINEA` + `k2_g1_enf0_A_F_CIE_SWING_100_S_LINEA`: `corr=+0.02->+0.02`, `Sh combo=0.78->0.56`, veredicto=`CONFIRMADO_OOS`
- `k0_g2_enf1_REV_CIE_CORTO_45_S_ESTRUCTURA55` + `k2_g1_enf0_A_F_CIE_SWING_100_S_LINEA`: `corr=-0.04->-0.00`, `Sh combo=0.73->0.27`, veredicto=`CONFIRMADO_OOS`
- `k0_g2_enf1_REV_CIE_SWING_100_S_LINEA` + `k1_g1_enf0_A_F_SIG_SWING_100_S_LINEA`: `corr=-0.02->-0.04`, `Sh combo=0.87->0.02`, veredicto=`PARCIAL_OOS`
- `k0_g2_enf1_REV_CIE_SWING_100_S_LINEA` + `k2_g1_enf1_REV_CIE_SWING_100_S_LINEA`: `corr=-0.03->+0.03`, `Sh combo=0.87->0.02`, veredicto=`PARCIAL_OOS`
- `k0_g2_enf1_REV_CIE_SWING_100_S_LINEA` + `k1_g1_enf0_A_F_CIE_SWING_100_S_LINEA`: `corr=-0.02->-0.05`, `Sh combo=0.87->-0.01`, veredicto=`NO_CONFIRMA`

### MAC_2B_ZGAP_NQ_M15 (`M15`, `sym=NQ`, `p_Simes=0.0504`, `tiempo=89.6s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `M1_c0_o0_m1_e11(FAV_LIM)` (DESC_18_26) | n=2009, **+0.100** (+0.212/+0.073), lat=+0.029/+0.029 | n=651, **+0.112**, adv=+0.098, **p=0.0504**, q=0.050, null=0.050 | PF=1.16/1.15, disp=4.1x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 5.86->7.14 |
| `HIST_M1_GAPCL` (HIST_REF) | n=71, **+0.112** (-0.083/+0.152), lat=+0.033/+0.118 | n=31, **+0.391**, adv=+0.383, **p=0.0659**, q=nan, null=0.110 | PF=1.94/1.64, disp=8.9x, ok=True | `REGIMEN_CONTANGO` (exc `BACKWARDATION` -> REP `+0.342`) | E-proc `Ret/MDD` 2.82->2.36 |

Pares decorrelacionados intra-familia en `DESC -> REP` (MAC_2B_ZGAP_NQ_M15):
- `M1_c0_o0_m1_e11(FAV_LIM)` + `M1_c0_o0_m0_e23(CON_LIM)`: `corr=+0.12->+0.14`, `Sh combo=1.38->1.35`, veredicto=`CONFIRMADO_OOS`

### MAC_4B_DOBLE_RETRO_NQ_M15 (`M15`, `sym=NQ`, `p_Simes=0.4309`, `tiempo=8.8s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `m1_r2_i0_rt1_P2_ATR_2R` (DESC_22_26) | n=20, **+0.201** (+nan/+0.201), lat=+0.026/+0.006 | n=11, **+0.057**, adv=+0.054, **p=0.4029**, q=0.431, null=0.450 | PF=1.26/2.81, disp=3.5x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 4.00->4.00 |
| `m1_r2_i0_rt1_P2_ATR_3R` (DESC_22_26) | n=20, **+0.201** (+nan/+0.201), lat=+0.051/+0.031 | n=11, **+0.038**, adv=+0.035, **p=0.4309**, q=0.431, null=0.475 | PF=1.17/2.60, disp=3.5x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 3.82->3.82 |
| `m1_r2_i0_rt1_P2_2R` (DESC_22_26) | n=20, **+0.192** (+nan/+0.192), lat=+0.067/+0.016 | n=11, **+0.062**, adv=+0.059, **p=0.3948**, q=0.431, null=0.440 | PF=1.28/2.65, disp=3.7x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 3.31->3.31 |
| `m1_r2_i0_rt1_P2_3R` (DESC_22_26) | n=20, **+0.192** (+nan/+0.192), lat=+0.093/+0.041 | n=11, **+0.075**, adv=+0.072, **p=0.3784**, q=0.431, null=0.435 | PF=1.33/2.79, disp=3.7x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 3.41->3.41 |
| `m0_r2_i0_rt1_P2_2R` (DESC_22_26) | n=25, **+0.258** (+nan/+0.258), lat=-0.007/+0.050 | n=14, **+0.143**, adv=+0.139, **p=0.3212**, q=0.431, null=0.295 | PF=1.36/1.33, disp=4.9x, ok=True | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 2.77->2.05 |
| `HIST_DR_BASE` (HIST_REF) | n=1493, **+0.003** (-0.019/+0.019), lat=+0.018/+0.017 | n=482, **-0.053**, adv=-0.062, **p=0.8682**, q=nan, null=0.915 | PF=0.87/0.89, disp=7.0x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` -0.43->-0.74 |

### MAC_6B_ESPEJO_REGLA_NQ_M15 (`M15`, `sym=NQ`, `p_Simes=1.0000`, `tiempo=22.8s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `HIST_ER_BASE` (HIST_REF) | n=1996, **-0.059** (-0.078/-0.050), lat=-0.051/-0.061 | n=601, **+0.004**, adv=-0.010, **p=0.4688**, q=nan, null=0.445 | PF=1.01/1.01, disp=4.0x, ok=True | `SIN_SENAL` | E-proc `Ret/MDD` -0.92->-0.90 |
