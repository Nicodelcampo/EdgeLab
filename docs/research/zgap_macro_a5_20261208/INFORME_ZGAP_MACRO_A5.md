# Deep-Dive `ZONAS_GAPS` Macro (`M15` y `M30` en `NQ`, `ES`, `YM`) + Integración a Cartera

Fecha: `2026-12-08` | Script: `tools/profundizar_zgap_macro_a5.py` | Tiempo: `9.7s`
Gobernanza: **0 sesiones `HOLDOUT A5`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; cortes congelados en `DESC`; piso `fric/R <= 0,08`.

## 1. Barrido Macro Multi-Activo (`NQ`, `ES`, `YM` en `M15` y `M30`)

| Campaña | Vecindad DESC (`<=0,08R`) | Eleg. | `p_Simes` | Mejor regla (`origen`) | `REP` (`n`, neto `R`, adv `R`, `p_ses`, `q_BH`, `null`) | `PF_R/pts`, `Sp(stop,R)` | Veredicto A5 |
|---|---|---:|---:|---|---|---|---|
| **ZGAP_NQ_M15** | 7/25 | 1/1 | 0.0504 | `M1_c0_o0_m1_e11(FAV_LIM)` (DESC_18_26) | n=651, **+0.112** (adv +0.098), p=0.0504, q=0.050, null=0.050 | 1.16/1.15, Sp=+0.474 | **CANDIDATA BORDE A HOLDOUT A5** |
| **ZGAP_NQ_M30** | 9/25 | 0/0 | 1.0000 | `HIST_M1_GAPCL` (HIST_REF) | n=9, **-0.407** (adv -0.412), p=0.8312, q=nan, null=0.780 | 0.45/0.49, Sp=+0.833 | DESCARTADA_EN_A5 |
| **ZGAP_ES_M15** | 2/5 | 0/0 | 1.0000 | `HIST_M1_GAPCL` (HIST_REF) | n=0, **+nan** (adv +nan), p=1.0000, q=nan, null=1.000 | 0.00/0.00, Sp=+0.000 | DESCARTADA_EN_A5 |
| **ZGAP_ES_M30** | 3/6 | 0/0 | 1.0000 | `HIST_M1_GAPCL` (HIST_REF) | n=0, **+nan** (adv +nan), p=1.0000, q=nan, null=1.000 | 0.00/0.00, Sp=+0.000 | DESCARTADA_EN_A5 |
| **ZGAP_YM_M15** | 7/25 | 2/1 | 0.8912 | `M1_c0_o0_m1_e11(FAV_LIM)` (DESC_18_26) | n=183, **-0.049** (adv -0.070), p=0.6617, q=0.891, null=0.660 | 0.93/0.82, Sp=+0.420 | DESCARTADA_EN_A5 |
| **ZGAP_YM_M30** | 9/24 | 0/0 | 1.0000 | `HIST_M1_GAPCL` (HIST_REF) | n=0, **+nan** (adv +nan), p=1.0000, q=nan, null=1.000 | 0.00/0.00, Sp=+0.000 | DESCARTADA_EN_A5 |

## 2. Diagnóstico Profundo de `ZGAP_NQ_M15` (`M1_c0_o0_m1_e11(FAV_LIM)` + par `M1_c0_o0_m0_e23(CON_LIM)`)

- **Primaria (`FAV_LIM`, celda=`[1, 0, 0, 1, 3, 2, 2, 2, 2, 4, 11]`):** `DESC n=2009` (`+0.100 R`, `p_ses=0.0023`) -> `REP n=651` (`+0.112 R`, `adv=+0.098 R`, `p_ses=0.0504` [borde `0,05`], `q_BH=0.050`, `p_null=0.050`, `%yr+=78%`).
- **`R` vs Puntos y `Spearman(stop, R)`:** en `REP` `PF_R=1.16` vs `PF_pts=1.15`, dispersión `p90/p10=4.1x`, `Spearman(stop, R)`: `DESC=+0.555` | `REP=+0.474` -> **Régimen A (`> +0,12` -> piso obligatorio `fric/R <= 0,08` + `inv_stop_floor_min1`, nunca `cap` estrecho)**.
- **Regímenes y E-process:** perfil=`ESTRUCTURAL_ESTABLE`, E-process `Ret/MDD 5.86 -> 7.14` (`SONDA`).
- **Par decorrelacionado (`M1_c0_o0_m0_e23(CON_LIM)`, celda=`[1, 0, 0, 0, 3, 2, 2, 2, 2, 4, 23]`):** `DESC n=3214` (`+0.046 R`) -> `REP n=990` (`+0.031 R`, `p_ses=0.2742`), par `CONFIRMADO_OOS` (`corr +0.12->+0.14`, `Sh combo=1.35`).
- **Referencia histórica (`HIST_M1_GAPCL`):** `DESC n=71` (`+0.112 R`) -> `REP n=31` (`+0.391 R`, `p_ses=0.0659`, `100% yr+`).

### 2A. Sensibilidad a latencia (`+0 / +1 / +2` velas `M15`) en `DESC` y `REP` (`NQ_M15`)
| Regla | Latencia | `DESC` (`n`, neto `R`) | `REP` (`n`, neto `R`, adv `R`, `p_ses`) |
|---|---|---|---:|
| `M1_c0_o0_m1_e11(FAV_LIM)` | `+0` vela M15 | n=2009, +0.100 | n=651, **+0.112** (adv +0.098), p=0.0504 |
| `M1_c0_o0_m1_e11(FAV_LIM)` | `+1` vela M15 | n=1454, +0.029 | n=480, **-0.148** (adv -0.162), p=0.9751 |
| `M1_c0_o0_m1_e11(FAV_LIM)` | `+2` vela M15 | n=1139, +0.029 | n=383, **-0.219** (adv -0.232), p=0.9967 |
| `M1_c0_o0_m0_e23(CON_LIM)` | `+0` vela M15 | n=3214, +0.046 | n=990, **+0.031** (adv +0.018), p=0.2742 |
| `M1_c0_o0_m0_e23(CON_LIM)` | `+1` vela M15 | n=2605, -0.027 | n=814, **-0.069** (adv -0.080), p=0.8974 |
| `M1_c0_o0_m0_e23(CON_LIM)` | `+2` vela M15 | n=2199, -0.035 | n=673, **-0.112** (adv -0.123), p=0.9738 |

### 2B. Sizing por operación en `REP` (`MNQ $2/pt`, `1R = $200`)
| Regla | Política | Tomadas (`% om.`) | Suma USD | `PF` | `MDD USD` | `Ret/MDD` | `Sharpe día` |
|---|---|---:|---:|---:|---:|---:|---:|
| `M1_c0_o0_m1_e11(FAV_LIM)` | `fijo_1m` | 651/651 (0%) | **$+6,006** | 1.15 | $2,745 | **2.19** | 1.31 |
| `M1_c0_o0_m1_e11(FAV_LIM)` | `inv_stop_floor_min1` | 651/651 (0%) | **$+15,584** | 1.20 | $5,294 | **2.94** | 2.18 |
| `M1_c0_o0_m1_e11(FAV_LIM)` | `inv_stop_cap_2.5x` | 645/651 (1%) | **$+13,179** | 1.17 | $5,393 | **2.44** | 1.99 |
| `M1_c0_o0_m1_e11(FAV_LIM)` | `exacto_1R_cont` | 651/651 (0%) | **$+14,588** | 1.16 | $6,651 | **2.19** | 1.88 |
| `M1_c0_o0_m1_e11(FAV_LIM)` | `sublineal_a050` | 651/651 (0%) | **$+14,726** | 1.15 | $5,895 | **2.50** | 1.67 |
| `M1_c0_o0_m0_e23(CON_LIM)` | `fijo_1m` | 990/990 (0%) | **$-1,037** | 0.99 | $7,858 | **-0.13** | -0.16 |
| `M1_c0_o0_m0_e23(CON_LIM)` | `inv_stop_floor_min1` | 990/990 (0%) | **$+2,930** | 1.02 | $9,343 | **0.31** | 0.33 |
| `M1_c0_o0_m0_e23(CON_LIM)` | `inv_stop_cap_2.5x` | 957/990 (3%) | **$+2,882** | 1.02 | $7,731 | **0.37** | 0.35 |
| `M1_c0_o0_m0_e23(CON_LIM)` | `exacto_1R_cont` | 990/990 (0%) | **$+6,088** | 1.04 | $8,446 | **0.72** | 0.65 |
| `M1_c0_o0_m0_e23(CON_LIM)` | `sublineal_a050` | 990/990 (0%) | **$+5,162** | 1.04 | $11,224 | **0.46** | 0.48 |
| `HIST_M1_GAPCL` | `fijo_1m` | 31/31 (0%) | **$+1,824** | 1.64 | $1,250 | **1.46** | 2.91 |
| `HIST_M1_GAPCL` | `inv_stop_floor_min1` | 31/31 (0%) | **$+2,449** | 1.75 | $1,390 | **1.76** | 3.61 |
| `HIST_M1_GAPCL` | `inv_stop_cap_2.5x` | 28/31 (10%) | **$+3,341** | 2.41 | $711 | **4.70** | 5.33 |
| `HIST_M1_GAPCL` | `exacto_1R_cont` | 31/31 (0%) | **$+2,421** | 1.94 | $725 | **3.34** | 4.35 |
| `HIST_M1_GAPCL` | `sublineal_a050` | 31/31 (0%) | **$+2,177** | 1.74 | $1,297 | **1.68** | 3.40 |

### 2C. Desglose año por año de `NQ_M15 M1_c0_o0_m1_e11(FAV_LIM)` (`DESC` vs `REP`)
| Bloque | Año | `n` (`ses`) | Suma `R` | Media `R` | `WR` | `PF_R` |
|---|---:|---:|---:|---:|---:|---:|
| `DESC` | 2018 | 15 (14) | -0.93 | **-0.062** | 27% | 0.92 |
| `DESC` | 2019 | 5 (5) | -1.23 | **-0.246** | 20% | 0.51 |
| `DESC` | 2020 | 264 (74) | +66.59 | **+0.252** | 34% | 1.37 |
| `DESC` | 2021 | 100 (51) | +16.89 | **+0.169** | 37% | 1.28 |
| `DESC` | 2022 | 376 (118) | +66.56 | **+0.177** | 34% | 1.26 |
| `DESC` | 2023 | 74 (47) | +7.81 | **+0.106** | 34% | 1.16 |
| `DESC` | 2024 | 157 (77) | +10.08 | **+0.064** | 36% | 1.10 |
| `DESC` | 2025 | 498 (101) | +47.02 | **+0.094** | 32% | 1.14 |
| `DESC` | 2026 | 520 (81) | -12.27 | **-0.024** | 28% | 0.97 |
| `REP` | 2018 | 12 (3) | -8.58 | **-0.715** | 8% | 0.26 |
| `REP` | 2019 | 8 (6) | -3.29 | **-0.412** | 25% | 0.48 |
| `REP` | 2020 | 35 (14) | +3.13 | **+0.089** | 29% | 1.13 |
| `REP` | 2021 | 15 (13) | +7.32 | **+0.488** | 40% | 1.82 |
| `REP` | 2022 | 68 (32) | +15.27 | **+0.225** | 35% | 1.34 |
| `REP` | 2023 | 12 (11) | +5.25 | **+0.437** | 33% | 1.81 |
| `REP` | 2024 | 98 (25) | +11.80 | **+0.120** | 32% | 1.17 |
| `REP` | 2025 | 136 (39) | +3.90 | **+0.029** | 31% | 1.04 |
| `REP` | 2026 | 267 (38) | +38.15 | **+0.143** | 32% | 1.21 |

## 3. Correlación Cross-Asset e Intra-Familia (`M15`/`M30`)

| Par (`A + B`) | Tipo | `corr DESC -> REP` | `Sh combo DESC -> REP` | `Ret/MDD REP` | Veredicto |
|---|---|---:|---:|---:|---|
| `NQ_M15:M1_c0_o0_m1_e11(FAV_LIM)` + `NQ_M15:M1_c0_o0_m0_e23(CON_LIM)` | `INTRA_ACTIVO` | +0.12 -> +0.14 | 1.37 -> **1.34** | 2.82 | `CONFIRMADO_OOS` |
| `NQ_M15:M1_c0_o0_m1_e11(FAV_LIM)` + `YM_M15:M1_c0_o0_m1_e11(FAV_LIM)` | `CROSS_ACTIVO` | +0.19 -> -0.04 | 1.50 -> **0.96** | 1.35 | `PARCIAL_OOS` |
| `NQ_M15:M1_c0_o0_m0_e23(CON_LIM)` + `YM_M15:M1_c0_o0_m1_e11(FAV_LIM)` | `CROSS_ACTIVO` | +0.03 -> -0.02 | 1.14 -> **0.14** | 0.15 | `PARCIAL_OOS` |

## 4. Integración en Cartera con `G3_1ET_MESETA_DECORR` y `SERIES_DIARIAS ERC_Topes` (`REP`, `n=255` días)

- Sleeve **`NQ_M15_FAV_LIM`**: `corr` vs `G3_1ET_MESETA_DECORR` = `-0.063` (`DESC`) / **`+0.078` (`REP`)** | `corr` vs `ERC_Topes` = `-0.032` (`DESC`) / **`+0.077` (`REP`)**.
- Sleeve **`NQ_M15_PAR_FAV_CON`**: `corr` vs `G3_1ET_MESETA_DECORR` = `-0.007` (`DESC`) / **`+0.135` (`REP`)** | `corr` vs `ERC_Topes` = `+0.035` (`DESC`) / **`+0.151` (`REP`)**.

| Base | Sleeve `ZGAP` | Peso `w` | `Sharpe REP` | `Ret/MDD REP` | `Lucid 50K P(pass)` (`EV`, `MDD p95`) | `FTMO 100K P(pass)` (`EV`) |
|---|---|---:|---:|---:|---|---|
| `G3_1ET_MESETA_DECORR` | `NQ_M15_FAV_LIM` | 0% | **2.14** | **6.05** | 43.0% (`$+912`, `$2,056`) | 18.8% (`$+964`) |
| `G3_1ET_MESETA_DECORR` | `NQ_M15_FAV_LIM` | 10% | **2.30** | **5.99** | 46.9% (`$+1006`, `$2,068`) | 21.5% (`$+1180`) |
| `G3_1ET_MESETA_DECORR` | `NQ_M15_FAV_LIM` | 15% | **2.39** | **5.96** | 49.2% (`$+1060`, `$2,086`) | 22.6% (`$+1265`) |
| `G3_1ET_MESETA_DECORR` | `NQ_M15_FAV_LIM` | 20% | **2.47** | **5.93** | 50.7% (`$+1097`, `$2,105`) | 23.4% (`$+1329`) |
| `G3_1ET_MESETA_DECORR` | `NQ_M15_FAV_LIM` | 25% | **2.54** | **5.66** | 52.6% (`$+1142`, `$2,119`) | 25.4% (`$+1492`) |
| `G3_1ET_MESETA_DECORR` | `NQ_M15_PAR_FAV_CON` | 0% | **2.14** | **6.05** | 43.0% (`$+912`, `$2,056`) | 18.8% (`$+964`) |
| `G3_1ET_MESETA_DECORR` | `NQ_M15_PAR_FAV_CON` | 10% | **2.25** | **5.78** | 46.2% (`$+990`, `$2,078`) | 20.9% (`$+1132`) |
| `G3_1ET_MESETA_DECORR` | `NQ_M15_PAR_FAV_CON` | 15% | **2.30** | **5.65** | 48.0% (`$+1031`, `$2,081`) | 21.6% (`$+1185`) |
| `G3_1ET_MESETA_DECORR` | `NQ_M15_PAR_FAV_CON` | 20% | **2.36** | **5.51** | 49.4% (`$+1066`, `$2,095`) | 22.0% (`$+1217`) |
| `G3_1ET_MESETA_DECORR` | `NQ_M15_PAR_FAV_CON` | 25% | **2.40** | **5.38** | 50.5% (`$+1091`, `$2,105`) | 22.4% (`$+1249`) |
| `ERC_Topes_CORE` | `NQ_M15_FAV_LIM` | 0% | **0.88** | **1.32** | 25.4% (`$+490`, `$2,263`) | 7.6% (`$+65`) |
| `ERC_Topes_CORE` | `NQ_M15_FAV_LIM` | 10% | **1.09** | **1.73** | 28.0% (`$+551`, `$2,294`) | 9.1% (`$+188`) |
| `ERC_Topes_CORE` | `NQ_M15_FAV_LIM` | 15% | **1.21** | **1.94** | 30.1% (`$+602`, `$2,292`) | 10.2% (`$+273`) |
| `ERC_Topes_CORE` | `NQ_M15_FAV_LIM` | 20% | **1.32** | **2.06** | 32.1% (`$+651`, `$2,321`) | 11.1% (`$+345`) |
| `ERC_Topes_CORE` | `NQ_M15_FAV_LIM` | 25% | **1.44** | **2.18** | 34.5% (`$+708`, `$2,333`) | 11.6% (`$+385`) |
| `ERC_Topes_CORE` | `NQ_M15_PAR_FAV_CON` | 0% | **0.88** | **1.32** | 25.4% (`$+490`, `$2,263`) | 7.6% (`$+65`) |
| `ERC_Topes_CORE` | `NQ_M15_PAR_FAV_CON` | 10% | **1.03** | **1.73** | 27.4% (`$+538`, `$2,280`) | 8.6% (`$+151`) |
| `ERC_Topes_CORE` | `NQ_M15_PAR_FAV_CON` | 15% | **1.11** | **1.95** | 28.4% (`$+562`, `$2,282`) | 9.0% (`$+177`) |
| `ERC_Topes_CORE` | `NQ_M15_PAR_FAV_CON` | 20% | **1.20** | **2.03** | 30.1% (`$+603`, `$2,304`) | 9.6% (`$+225`) |
| `ERC_Topes_CORE` | `NQ_M15_PAR_FAV_CON` | 25% | **1.28** | **2.12** | 31.8% (`$+643`, `$2,311`) | 10.3% (`$+287`) |