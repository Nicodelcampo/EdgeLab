# Rescate Tier 1B bajo `HOLDOUT-A5` distribuido (`2018-01 .. 2026-09`)

Fecha: `2026-12-08` | Script: `tools/rescate_tier1b_a5.py` | Tiempo total: `563.6s`
Gobernanza: **0 sesiones `HOLDOUT`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; cortes solo en `DESC`; estándar **`R` vs puntos**, buckets de stop, regímenes causales (`VOL/ESTRES/TASAS/EVENTO`), gestor E-process y pares decorrelacionados intra-familia.

## Resumen ejecutivo por familia (Tier 1B M1-compatibles)

| Familia | Vecindad DESC (`<=0,08R`) | Eleg. `18-26`/`22-26` | `p_Simes` REP | Mejor finalista (`n`, neto `R`, `PF_R/pts`, `p_ses`, `q_BH`) | Pares decorr. | Veredicto A5 |
|---|---|---|---:|---|---:|---|
| **1B_1_CVGAP2_YM_PROPIO** | 28/77 | 1/0 | 0.9418 | `50T_vw1_pt1_CONF_2R_hr4` (DESC_18_26): n=11, **-0.164 R**, PF_R/pts=0.26/0.23, p=0.9418, q=0.942 | 0 | DESCARTADA_EN_A5 |
| **1B_4A_U1_CFD_6B_PROPIO** | 17/198 | 0/0 | 1.0000 | `BASE_U1_ESCALA1` (HIST_REF): n=52, **-0.087 R**, PF_R/pts=0.57/0.61, p=0.9197, q=nan | 0 | DESCARTADA_EN_A5 |
| **1B_2A_CONF_CVR_NQ_PROPIO** | 2/146 | 0/0 | 1.0000 | `HIST_CONF_TOP1` (HIST_REF): n=64, **-0.010 R**, PF_R/pts=0.99/1.20, p=0.5211, q=nan | 0 | DESCARTADA_EN_A5 |
| **1B_2B_CONF_CVR_ES_PROPIO** | 32/144 | 0/0 | 1.0000 | `HIST_CONF_TOP1` (HIST_REF): n=1, **+nan R**, PF_R/pts=99.00/99.00, p=1.0000, q=nan | 2 | DESCARTADA_EN_A5 |
| **1B_3A_IFH_LUX_NQ_PROPIO** | 6/106 | 0/0 | 1.0000 | Sin finalistas | 0 | DESCARTADA_EN_A5 |
| **1B_3B_IFH_LUX_ES_A_NQ_CRUZADO** | 0/0 | 0/0 | 1.0000 | Sin finalistas | 0 | DESCARTADA_EN_A5 |
| **1B_4B_U1_CFD_NQ_ESCALADO** | 13/214 | 0/0 | 1.0000 | `BASE_U1_ESCALA1` (HIST_REF): n=179, **-0.016 R**, PF_R/pts=0.91/0.67, p=0.6806, q=nan | 0 | DESCARTADA_EN_A5 |

## Corridas Tier 1B excluidas de proxy M1

- **U1-ZONAS-ES-R** (`u1_zonas`): REQUIERE_ALMACEN_FOOTPRINT (`ZONAS_AVZP2_ES.parquet` generado en ticks 25T; no usar proxy LUX-IMB)
- **IF-AVCL-NQ-R** (`intento_fallido_avcl`): REQUIERE_ALMACEN_FOOTPRINT (`ZONAS_AVCL_NQ.parquet` generado en ticks 50T)
- **ESPEJO10TT-GC** (`espejo_macro_tiempo`): REQUIERE_TICKS_NATIVOS_10T (barras 10 ticks)
- **HFT-GC-P10-VETO-R** (`hft_gc_p10_veto`): REQUIERE_TICKS_NATIVOS_HFTGCP10 (almacén HFT GC)
- **HFT-GC-P10-CAPTP-R** (`hft_gc_p10_captp`): REQUIERE_TICKS_NATIVOS_HFTGCP10 (almacén HFT GC)
- **CVGAP-CFD-NQ-R** (`corredor_vol_gaps`): BLOQUEADA_HIST (familia `CORREDOR_VOL_GAPS_CFD_NQ` ya consumió su única apertura A4)

---

## Detalle por familia (`R` vs Puntos, Regímenes, E-Process y Pares Decorrelacionados)

### 1B_1_CVGAP2_YM_PROPIO (`sym=YM`, `p_Simes=0.9418`, `tiempo=29.7s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `50T_vw1_pt1_CONF_2R_hr4` (DESC_18_26) | n=56, **+0.236** (+0.365/+0.170), lat=+0.231/+0.231 | n=11, **-0.164**, adv=-0.173, **p=0.9418**, q=0.942, null=0.915 | PF=0.26/0.23, disp=4.3x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 3.41->3.02 |
| `HIST_EXACTA` (HIST_REF) | n=2, **+nan** (+nan/+nan), lat=+nan/+nan | n=2, **+nan**, adv=+nan, **p=1.0000**, q=nan, null=1.000 | PF=99.00/99.00, disp=3.2x, ok=False | `-` |

### 1B_4A_U1_CFD_6B_PROPIO (`sym=6B`, `p_Simes=1.0000`, `tiempo=130.3s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `BASE_U1_ESCALA1` (HIST_REF) | n=223, **-0.055** (-0.039/-0.085), lat=-0.055/-0.049 | n=52, **-0.087**, adv=-0.117, **p=0.9197**, q=nan, null=0.895 | PF=0.57/0.61, disp=2.1x, ok=False | `SIN_SENAL` | E-proc `Ret/MDD` -0.99->-1.00 |

### 1B_2A_CONF_CVR_NQ_PROPIO (`sym=NQ`, `p_Simes=1.0000`, `tiempo=15.4s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `HIST_CONF_TOP1` (HIST_REF) | n=193, **+0.065** (+0.160/+0.044), lat=+0.004/+0.021 | n=64, **-0.010**, adv=-0.027, **p=0.5211**, q=nan, null=0.490 | PF=0.99/1.20, disp=2.8x, ok=False | `REGIMEN_VOL_BAJA` (exc `VOL_ALTA` -> REP `+0.072`) | E-proc `Ret/MDD` 0.34->-0.26 |
| `HIST_CONF_TOP2` (HIST_REF) | n=161, **-0.106** (-0.316/-0.060), lat=-0.135/-0.171 | n=44, **-0.112**, adv=-0.126, **p=0.8498**, q=nan, null=0.855 | PF=0.73/0.76, disp=2.7x, ok=False | `REGIMEN_VOL_BAJA` (exc `VOL_ALTA` -> REP `-0.399`) | E-proc `Ret/MDD` -0.86->-0.57 |

### 1B_2B_CONF_CVR_ES_PROPIO (`sym=ES`, `p_Simes=1.0000`, `tiempo=12.2s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `HIST_CONF_TOP1` (HIST_REF) | n=28, **+0.010** (-0.519/+0.187), lat=-0.152/-0.084 | n=1, **+nan**, adv=+nan, **p=1.0000**, q=nan, null=1.000 | PF=99.00/99.00, disp=1.0x, ok=False | `ESTRUCTURAL_ESTABLE` | E-proc `Ret/MDD` 0.29->0.80 |
| `HIST_CONF_TOP2` (HIST_REF) | n=28, **-0.076** (+0.191/-0.248), lat=-0.089/-0.113 | n=8, **+0.106**, adv=+0.073, **p=0.3040**, q=nan, null=0.445 | PF=1.40/1.63, disp=1.8x, ok=True | `SIN_SENAL` | E-proc `Ret/MDD` -0.24->-0.01 |

Pares decorrelacionados intra-familia en `DESC -> REP` (1B_2B_CONF_CVR_ES_PROPIO):
- `w1_g1_r0_ny1_REV_SIG_ORIG_100_EXT` + `w0_g0_r0_ny1_REV_SIG_MID_50_EXT`: `corr=+0.06->-0.14`, `Sh combo=0.79->-0.05`, veredicto=`NO_CONFIRMA`
- `w1_g1_r1_ny1_REV_SIG_ORIG_100_EXT` + `w0_g0_r0_ny1_REV_SIG_MID_50_EXT`: `corr=+0.06->-0.14`, `Sh combo=0.79->-0.05`, veredicto=`NO_CONFIRMA`

### 1B_3A_IFH_LUX_NQ_PROPIO (`sym=NQ`, `p_Simes=1.0000`, `tiempo=14.8s`)

### 1B_3B_IFH_LUX_ES_A_NQ_CRUZADO (`sym=NQ`, `p_Simes=1.0000`, `tiempo=9.3s`)

### 1B_4B_U1_CFD_NQ_ESCALADO (`sym=NQ`, `p_Simes=1.0000`, `tiempo=75.2s`)
| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |
|---|---|---|---|---|
| `BASE_U1_ESCALA1` (HIST_REF) | n=532, **-0.030** (-0.018/-0.044), lat=-0.024/-0.019 | n=179, **-0.016**, adv=-0.026, **p=0.6806**, q=nan, null=0.665 | PF=0.91/0.67, disp=6.3x, ok=False | `SIN_SENAL` | E-proc `Ret/MDD` -0.70->-0.37 |
