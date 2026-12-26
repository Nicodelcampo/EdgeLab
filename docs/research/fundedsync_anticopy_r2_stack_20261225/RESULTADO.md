# Stack Combinado Anti-Copy Ronda 2 — `V2` vs `Original` (FundedSync, `DESC`)

Estado: RESULTADO EXPLORATORIO (estrictamente `DESC` en partición `HOLDOUT-A5`, `< 2026-10-01`).
Fuentes combinadas: [TRWN `RESULTADO.md`](../fundedsync_anticopy_r2_trwn_20261225/RESULTADO.md) y [ZVS `RESULTADO.md`](../fundedsync_anticopy_r2_zvs_20261225/RESULTADO.md). Sin código propietario ni edición de `EdgeLabTRZ.cs`. `A20` excluida del núcleo (`-0,15 R/op` en `2010–2026 DESC` y fallo en `NQ REP`).

## 1. Comparativa de Stacks — `2020–2026 DESC` (`46` meses, `MNQ 1x` primario + `adv` / `NQ 1x`)
| Stack | Orig Sum R (`Sh` / `DD`) | V2 Sum R (`Sh` / `DD`) | **Ret % `MNQ`** | `Ret % NQ` | V2 `t_m` | V2 `%m+` | V2 `adv` | Peor día `V2` (vs Orig) | Días `< -2R` | **Corr diaria** | `e±60s`\* | `x±60s`\* | `exactPx`\* | `DayJac`\* |
| :--- | :---: | :---: | :---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`TRZ`** | +208.1 (2.70 / -14.2) | **+251.6** (1.96 / -18.9) | **120.9%** | 121.1% | 3.83 | 67% | +242.9 | -4.46 (-3.36) | 41 | **+0.359** | 2.6% | 2.3% | 1.9% | 0.533 |
| **`TRZV`** | +239.8 (2.81 / -18.3) | **+319.7** (2.01 / -27.8) | **133.3%** | 132.3% | 3.94 | 70% | +308.2 | -4.74 (-4.08) | 72 | **+0.429** | 4.4% | 4.5% | 2.3% | 0.588 |
| **`TRZ_V25`** | +265.8 (2.95 / -14.8) | **+319.7** (2.01 / -27.8) | **120.3%** | 119.6% | 3.94 | 70% | +308.2 | -4.74 (-4.49) | 72 | **+0.451** | 4.1% | 5.8% | 3.0% | 0.592 |
| **`CORE_TRZVS`** | +340.4 (2.99 / -14.8) | **+406.2** (2.14 / -27.1) | **119.3%** | 118.4% | 4.20 | 70% | +392.1 | -5.48 (-4.41) | 98 | **+0.527** | 22.9% | 6.9% | 22.3% | 0.677 |
| **`FULL_7`** | +336.4 (2.44 / -23.2) | **+489.5** (2.08 / -37.7) | **145.5%** | 133.3% | 4.07 | 70% | +470.7 | -6.52 (-8.48) | 148 | **+0.526** | 24.3% | 11.7% | 20.6% | 0.783 |

\*Sincronización **cruzada total**: porcentaje de operaciones de **cualquier** módulo `V2` que coincide a `±60s` (entrada/salida) o `±0.25 pt` mismo día contra **cualquier** operación del stack `Original` completo (cota superior más severa que el cruce módulo-a-módulo).

## 2. Comparativa de Stacks — `2018–2026 DESC` (`60` meses, `MNQ 1x`)
| Stack | Orig Sum R (`Sh` / `DD`) | V2 Sum R (`Sh` / `DD`) | **Ret % `MNQ`** | V2 `t_m` | V2 `adv` | **Corr diaria** | `e±60s`\* | `x±60s`\* | `exactPx`\* | `DayJac`\* |
| :--- | :---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`TRZ`** | +207.1 (2.01 / -23.9) | **+258.1** (1.64 / -21.6) | **124.6%** | 3.68 | +244.4 | **+0.364** | 2.5% | 2.3% | 2.4% | 0.538 |
| **`TRZV`** | +242.1 (2.16 / -23.9) | **+345.3** (1.78 / -27.8) | **142.6%** | 3.97 | +326.9 | **+0.436** | 4.3% | 4.9% | 3.1% | 0.595 |
| **`TRZ_V25`** | +286.1 (2.41 / -19.8) | **+345.3** (1.78 / -27.8) | **120.7%** | 3.97 | +326.9 | **+0.455** | 4.0% | 6.2% | 3.9% | 0.602 |
| **`CORE_TRZVS`** | +352.0 (2.15 / -33.3) | **+483.5** (2.02 / -27.1) | **137.3%** | 4.51 | +460.1 | **+0.530** | 22.8% | 7.1% | 23.3% | 0.684 |
| **`FULL_7`** | +284.6 (1.32 / -73.4) | **+572.6** (1.91 / -37.7) | **201.2%** | 4.28 | +539.4 | **+0.546** | 23.5% | 11.3% | 22.8% | 0.792 |

## 3. Chequeo historia larga — `2010–2026 DESC` (`116` meses, `MNQ 1x`)
| Stack | Orig Sum R (`Sh` / `DD`) | V2 Sum R (`Sh` / `DD`) | V2 `t_m` | V2 `adv` | **Corr diaria** |
| :--- | :---: | :---: | ---: | ---: | ---: |
| **`TRZ`** | +113.2 (0.53 / -121.1) | **+269.0** (1.04 / -43.3) | 3.24 | +223.3 | **+0.375** |
| **`TRZV`** | +144.2 (0.63 / -125.6) | **+340.6** (0.99 / -65.0) | 3.08 | +267.1 | **+0.451** |
| **`TRZ_V25`** | +115.4 (0.41 / -198.6) | **+340.6** (0.99 / -65.0) | 3.08 | +267.1 | **+0.476** |
| **`CORE_TRZVS`** | +144.0 (0.40 / -242.3) | **+421.8** (0.93 / -139.5) | 2.89 | +319.5 | **+0.542** |
| **`FULL_7`** | -858.9 (-1.40 / -1192.4) | **+496.8** (0.88 / -172.9) | 2.72 | +340.7 | **+0.562** |

## 4. Correlación diaria interna entre patas `V2` (`2020–2026 DESC`)
| | `T_V2` | `R_V2` | `Z_V2` | `V_V2` | `W_V2` | `S_V2` | `N_V2` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`T_V2`** | +1.00 | +0.43 | -0.02 | +0.54 | +0.35 | +0.46 | +0.37 |
| **`R_V2`** | +0.43 | +1.00 | -0.00 | +0.29 | +0.22 | +0.46 | +0.19 |
| **`Z_V2`** | -0.02 | -0.00 | +1.00 | -0.02 | +0.03 | +0.03 | -0.06 |
| **`V_V2`** | +0.54 | +0.29 | -0.02 | +1.00 | +0.21 | +0.32 | +0.25 |
| **`W_V2`** | +0.35 | +0.22 | +0.03 | +0.21 | +1.00 | +0.25 | +0.46 |
| **`S_V2`** | +0.46 | +0.46 | +0.03 | +0.32 | +0.25 | +1.00 | +0.19 |
| **`N_V2`** | +0.37 | +0.19 | -0.06 | +0.25 | +0.46 | +0.19 | +1.00 |

## 5. Líneas de gobernanza (K55 / K56 / v7)
- Diagnóstico de grilla: no aplica — agregación directa de los 7 módulos congelados de Ronda 2 (TRWN + ZVS) sin búsqueda adicional ni optimización de pesos.
- **`TRZ` `V2` (46m `MNQ 1x`, por día):** Frecuencia: 11.93 ops/mes, +5.470 R/mes (+0.458 R/op), t mensual 3.83, 67 % de meses positivos, 46 meses
- **`TRZ` `V2` (46m `MNQ 1x`, por día):** Episodios: media +0.458 (n 549); sin los 3 peores meses +0.530; sin los 3 mejores +0.328; peores {'202310': -7.34, '202201': -6.45, '202312': -5.79}; mejores {'202412': 23.24, '202205': 27.65, '202305': 32.25}.
- **`CORE_TRZVS` `V2` (46m `MNQ 1x`, por día):** Frecuencia: 14.20 ops/mes, +8.830 R/mes (+0.622 R/op), t mensual 4.20, 70 % de meses positivos, 46 meses
- **`CORE_TRZVS` `V2` (46m `MNQ 1x`, por día):** Episodios: media +0.622 (n 653); sin los 3 peores meses +0.726; sin los 3 mejores +0.475; peores {'202310': -15.7, '202201': -10.7, '202605': -9.68}; mejores {'202001': 37.5, '202308': 38.43, '202305': 43.72}.
- **`FULL_7` `V2` (46m `MNQ 1x`, por día):** Frecuencia: 16.46 ops/mes, +10.641 R/mes (+0.647 R/op), t mensual 4.07, 70 % de meses positivos, 46 meses
- **`FULL_7` `V2` (46m `MNQ 1x`, por día):** Episodios: media +0.647 (n 757); sin los 3 peores meses +0.746; sin los 3 mejores +0.483; peores {'202310': -17.97, '202201': -11.38, '202312': -10.82}; mejores {'202308': 40.49, '202412': 46.99, '202305': 64.15}.

## 6. Nota honesta
- La retención `> 100%` en `DESC` refleja **dos efectos reales**: (a) rediseño estructural alrededor de los mecanismos ganadores (`W_V2` elimina el churn de `W_ORIG`; `T_V2` combina pre-open + `ORB20 7m` sin KNN comercial; `V_V2` usa `CONTEXTO_RUPTURA` bidireccional), y (b) riesgo de selección por haber iterado sobre los mismos años `DESC` (`2018–2026`). **Por eso debe tratarse como candidata para *paper* / demo NT8 y validación limpia futura, nunca como pronóstico garantizado.**
