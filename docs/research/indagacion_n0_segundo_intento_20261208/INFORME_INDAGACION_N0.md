# Indagación Forense: `N0_r2_ah2_d0_CONF_2R` (`SEGUNDO_INTENTO`) + Transferencia Limpia `ES` / `YM`

Fecha: `2026-12-08` | Tiempo: `514.9s` | Script: `tools/indagar_n0_segundo_intento.py`
Gobernanza: `TERMINAL >= 2026-10-01` 100% sellado; para `NQ` solo se inspecciona el `HOLDOUT A5` ya abierto sobre `N0`; **`ES` y `YM` evaluados estrictamente en `DESC+REP` (0 `HOLDOUT`, 0 `EMBARGO`)**.

## 1. Diagnóstico en `NQ`: ¿Por qué `N0_r2_ah2_d0_CONF_2R` ganó en `DESC` y `HOLDOUT A5` pero cayó en `REP`?

### 1A. Desglose año por año y por partición
| Partición | Año | `n` (`ses`) | Suma `R` | Media `R` | `p_ses` | `WR` | `PF_R` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `DESC` | 2018 | 9 (7) | -1.92 | **-0.214** | 0.700 | 33% | 0.62 |
| `DESC` | 2019 | 4 (4) | +1.31 | **+0.328** | 0.260 | 50% | 2.22 |
| `DESC` | 2020 | 47 (28) | +25.66 | **+0.546** | 0.005 | 60% | 2.29 |
| `DESC` | 2021 | 21 (20) | -5.78 | **-0.275** | 0.873 | 33% | 0.58 |
| `DESC` | 2022 | 31 (28) | +5.50 | **+0.178** | 0.249 | 42% | 1.35 |
| `DESC` | 2023 | 16 (14) | +0.38 | **+0.024** | 0.468 | 38% | 1.05 |
| `DESC` | 2024 | 21 (21) | -0.04 | **-0.002** | 0.503 | 43% | 1.00 |
| `DESC` | 2025 | 31 (26) | +5.14 | **+0.166** | 0.232 | 45% | 1.32 |
| `DESC` | 2026 | 27 (21) | +3.57 | **+0.132** | 0.277 | 44% | 1.24 |
| `REP` | 2018 | 9 (5) | +1.90 | **+0.212** | 0.291 | 44% | 1.45 |
| `REP` | 2019 | 2 (2) | +0.49 | **+0.245** | 0.231 | 50% | 3.16 |
| `REP` | 2020 | 8 (7) | +0.43 | **+0.053** | 0.461 | 38% | 1.08 |
| `REP` | 2021 | 8 (8) | -2.01 | **-0.251** | 0.741 | 38% | 0.62 |
| `REP` | 2022 | 14 (11) | -6.25 | **-0.446** | 0.897 | 21% | 0.42 |
| `REP` | 2023 | 3 (3) | +1.69 | **+0.564** | 0.004 | 100% | 99.00 |
| `REP` | 2024 | 9 (7) | -0.14 | **-0.015** | 0.513 | 33% | 0.98 |
| `REP` | 2025 | 7 (7) | +2.74 | **+0.391** | 0.213 | 57% | 1.88 |
| `REP` | 2026 | 12 (10) | -8.51 | **-0.709** | 0.998 | 8% | 0.20 |
| `HOLDOUT` | 2018 | 5 (3) | +0.68 | **+0.137** | 0.321 | 40% | 1.22 |
| `HOLDOUT` | 2019 | 5 (5) | +2.05 | **+0.410** | 0.177 | 60% | 2.97 |
| `HOLDOUT` | 2020 | 5 (5) | +2.04 | **+0.408** | 0.246 | 60% | 1.96 |
| `HOLDOUT` | 2021 | 24 (15) | -1.63 | **-0.068** | 0.633 | 46% | 0.87 |
| `HOLDOUT` | 2022 | 7 (6) | +3.48 | **+0.497** | 0.209 | 57% | 2.10 |
| `HOLDOUT` | 2023 | 10 (10) | +2.55 | **+0.255** | 0.259 | 40% | 1.60 |
| `HOLDOUT` | 2024 | 16 (14) | +7.84 | **+0.490** | 0.076 | 56% | 2.16 |
| `HOLDOUT` | 2025 | 15 (11) | +2.95 | **+0.197** | 0.272 | 53% | 1.40 |
| `HOLDOUT` | 2026 | 18 (16) | +1.69 | **+0.094** | 0.355 | 44% | 1.20 |

### 1B. Prueba de outliers y probabilidad de ver `-0,134 R` en `n=72` (`REP`) por puro azar muestral
- `REP` total: **`n=72`** ops en `60` sesiones, suma = **`-9.66 R`**, media = **`-0.134 R`**.
- Sin la peor sesión (`20220930`, `-3.10 R` en `3` ops): `n=69`, suma = `-6.56 R`, media = `-0.095 R`.
- Sin las 3 peores sesiones: `n=65`, suma = `-2.33 R`, media = `-0.036 R` (no fue un único día anómalo aislado; fueron varias rachas negativas en `2020`, `2021` y `2024`).
- **Varianza muestral esperada (`H = edge real de DESC`):** `DESC` (`n=207`) tiene media `+0.163 R` y desvío por op **`sd_op = 1.306 R`** (`se` para `n=72` = `0.154 R`, `se` por sesión = `0.159 R`). Bajo esa referencia, ver `mean <= -0.134 R` en `n=72` está a **`z = -1.93`**: probabilidad analítica **`p = 0.0266`** (`0.0304` por sesión; bootstrap por sesión B=20.000 = **`0.0297`**, IC90 `[ -0.099, +0.424 ]`).
- **Con referencia combinada `DESC + HOLDOUT` (`n=312`, media `+0.178 R`, `sd_op = 1.294 R`):** `z = -2.05`, `p_analitica = 0.0204`, bootstrap por sesión = **`0.0203`**.

Top-5 peores sesiones de `REP` (`NQ`):
| Sesión | `n` | Suma `R` | Media `R` |
|---:|---:|---:|---:|
| `20220930` | 3 | -3.10 | -1.032 |
| `20200715` | 2 | -2.12 | -1.061 |
| `20240819` | 2 | -2.11 | -1.057 |
| `20260626` | 2 | -2.08 | -1.041 |
| `20260612` | 2 | -1.25 | -0.623 |

### 1C. Composición de Regímenes Macro (`VOL / ESTRES / TASAS`) en `DESC` vs `REP` vs `HOLDOUT A5`
| Eje | Categoría | `% DESC` / `mean_R` | `% REP` / `mean_R` | `% HO` / `mean_R` |
|---|---|---:|---:|---:|
| `vol_reg` | `VOL_ALTA` | 68% (+0.261, n=140) | 72% (-0.301, n=52) | 35% (+0.453, n=37) |
| `vol_reg` | `VOL_BAJA` | 17% (-0.060, n=35) | 12% (+0.272, n=9) | 32% (+0.119, n=34) |
| `vol_reg` | `VOL_MEDIA` | 15% (-0.020, n=32) | 15% (+0.322, n=11) | 32% (+0.024, n=34) |
| `estres_reg` | `BACKWARDATION` | 50% (+0.447, n=103) | 46% (-0.216, n=33) | 24% (+0.502, n=25) |
| `estres_reg` | `CONTANGO` | 50% (-0.118, n=104) | 54% (-0.065, n=39) | 76% (+0.114, n=80) |
| `tasas_reg` | `ALTA_TASA` | 51% (+0.094, n=106) | 62% (-0.233, n=45) | 67% (+0.218, n=70) |
| `tasas_reg` | `ZIRP_BAJA` | 49% (+0.236, n=101) | 38% (+0.030, n=27) | 33% (+0.182, n=35) |

- Reponderando `REP` con los pesos de régimen de `DESC`: `VOL` `-0.134 -> -0.108`, `ESTRES` `-> -0.140`, `TASAS` `-> -0.104` (el sesgo de mezcla explica poco; `REP` cayó dentro de casi todos los regímenes).

### 1D. Meseta vecina en `NQ` (`DESC` y `REP` solamente) y buckets de stop
- Meseta inmediata (`N=0, r in {1,2}, ah in {0,1,2}, d in {0,2}, 4 ejecuciones`): `12/50` positivas en `DESC` (`24%`), pero solo `15/50` positivas en `REP`.
- `Spearman(stop, R)` de `N0` en `NQ`: `DESC=+0.327`, `REP=+0.236`, `HOLDOUT=+0.138` (`PF_R`: `DESC=1.32`, `REP=0.79`, `HOLDOUT=1.44`).

## 2. Prueba Limpia de Transferencia Cruzada (`ES` y `YM` estrictamente en `DESC+REP`, `HOLDOUT A5` SELLADO)

| Instrumento | Regla | `DESC` (`n`, neto `R`, `PF_R`, `p_ses`) | `REP` (`n`, neto `R`, `adv R`, `PF_R`, `p_ses`) |
|---|---|---|---|
| **`ES`** | `N0_r2_ah2_d0_CONF_2R` | n=55, **-0.090**, PF=0.83, p=0.7299 | n=11, **+0.112** (adv +0.085), PF=1.29, p=0.3760 |
| **`ES`** | `N2_r1_ah0_d0_CONF_Z1` | n=7, **-0.099**, PF=0.37, p=0.7453 | n=2, **+nan** (adv +nan), PF=0.08, p=1.0000 |
| **`YM`** | `N0_r2_ah2_d0_CONF_2R` | n=175, **+0.191**, PF=1.42, p=0.0294 | n=47, **-0.005** (adv -0.026), PF=0.99, p=0.5114 |
| **`YM`** | `N2_r1_ah0_d0_CONF_Z1` | n=25, **+0.001**, PF=1.02, p=0.4933 | n=6, **+0.134** (adv +0.113), PF=53.67, p=0.0000 |

Top-5 vecindad inmediata en **`NQ`** (`DESC -> REP`):
- `N2_r1_ah0_d0_CONF_Z1`: DESC n=40 `+0.054R` -> REP n=20 `+0.180R` (p=0.0000)
- `N0_r1_ah2_d0_CONF_2R`: DESC n=260 `+0.080R` -> REP n=99 `+0.152R` (p=0.1334)
- `N0_r1_ah1_d0_CONF_2R`: DESC n=134 `+0.053R` -> REP n=57 `+0.142R` (p=0.2137)
- `N0_r1_ah0_d0_CONF_Z3`: DESC n=74 `-0.064R` -> REP n=19 `+0.081R` (p=0.3207)
- `N0_r1_ah0_d0_CONF_Z2`: DESC n=63 `-0.074R` -> REP n=18 `+0.056R` (p=0.3680)

Top-5 vecindad inmediata en **`ES`** (`DESC -> REP`):
- `N0_r1_ah0_d2_CONF_Z3`: DESC n=34 `+0.053R` -> REP n=11 `+0.423R` (p=0.0000)
- `N0_r2_ah0_d2_CONF_2R`: DESC n=37 `+0.096R` -> REP n=11 `+0.390R` (p=0.0708)
- `N0_r2_ah0_d2_CONF_Z3`: DESC n=37 `+0.046R` -> REP n=11 `+0.376R` (p=0.0000)
- `N0_r1_ah0_d2_CONF_Z2`: DESC n=33 `-0.011R` -> REP n=10 `+0.236R` (p=0.0000)
- `N0_r2_ah0_d2_CONF_Z2`: DESC n=35 `+0.025R` -> REP n=10 `+0.207R` (p=0.0003)

Top-5 vecindad inmediata en **`YM`** (`DESC -> REP`):
- `N0_r1_ah0_d0_CONF_Z3`: DESC n=42 `-0.131R` -> REP n=13 `+0.110R` (p=0.2094)
- `N0_r1_ah2_d0_CONF_Z1`: DESC n=100 `-0.051R` -> REP n=20 `+0.049R` (p=0.0026)
- `N0_r1_ah0_d0_CONF_2R`: DESC n=48 `+0.022R` -> REP n=13 `+0.035R` (p=0.4506)
- `N0_r1_ah1_d0_CONF_Z1`: DESC n=60 `-0.073R` -> REP n=11 `+0.024R` (p=0.1217)
- `N0_r2_ah1_d0_CONF_2R`: DESC n=90 `+0.144R` -> REP n=26 `+0.012R` (p=0.4768)
