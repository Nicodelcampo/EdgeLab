# Auditoría Forense de EdgeLab sobre los Pilares Validados

Estado: AUDITORÍA METODOLÓGICA (herramientas `lectura_dos_preguntas`, `vida_ventaja`, `diagnostico_grilla`, nulo circular, cola izquierda 20% y `N_eff`; `TERMINAL >= 2026-10-01` sellado). Tiempo: `30.2s`.

## 1. Descomposición Alfa de Timing vs Beta Pasivo y Stress de Costos (`2x / 3x`)

| Estrategia | % tiempo activo | `R/op` activo | `R/op` fuera regla | **Spread Timing (`act - ctl`)** | `R 2x` | `R 3x` | `Sh act` | `Sh ctl` | `Sh Long-Short` | `p_nulo` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **TEMPORADA_US4 (1990-2005)** | 39.4% | +0.195 | +0.092 | **+0.103** | +0.153 | +0.111 | 0.53 | 0.33 | 0.21 | 0.0230 |
| **TEMPORADA_US4 (DESC+REP)** | 39.8% | +0.093 | +0.077 | **+0.016** | +0.052 | +0.010 | 0.26 | 0.27 | 0.03 | 0.1360 |
| **TEMPORADA_INTL4 (M1 DR)** | 41.0% | +0.169 | -0.080 | **+0.249** | +0.152 | +0.136 | 0.58 | -0.28 | 0.57 | 0.0480 |
| **IBS_US4 (DESC+REP)** | 12.5% | +0.184 | +0.030 | **+0.154** | +0.145 | +0.106 | 1.00 | — | — | 0.0000 |

## 2. Stress de Episodios y Dependencia de Regímenes (`ex Top-3` y `ex 2020/2025/2026`)

| Pilar / Ventana | `meses` | `Sharpe Base` | `ex Top-3 meses` | `ex Bot-3 meses` | `ex 2020/25/26` (`m`) |
|---|---:|---:|---:|---:|---|
| **TEMPORADA_US4 (DR)** | 186 | **0.26** | 0.12 | 0.46 | 0.16 (162) |
| **TEMPORADA_INTL4 (DR)** | 96 | **0.58** | 0.34 | 0.95 | 0.42 (72) |
| **TEMPORADA_INTL4 (HO 33m)** | 20 | **2.45** | 1.92 | 3.70 | 2.28 (15) |
| **IBS_US4 (DR)** | 186 | **1.00** | 0.89 | 1.34 | 1.05 (162) |
| **IBS_YM+RTY (HO 63m)** | 53 | **1.40** | 1.10 | 2.57 | 1.06 (45) |
| **PRIMAS_CANASTA (DR)** | 141 | **1.12** | 1.00 | 1.34 | 1.12 (117) |
| **PRIMAS_CANASTA (HO 48m)** | 48 | **1.02** | 0.63 | 1.74 | 0.22 (39) |
| **CRIPTO_COMBO (DR 51m)** | 51 | **1.62** | 1.36 | 2.23 | 1.51 (36) |
| **CRIPTO_COMBO (HO 18m)** | 18 | **1.47** | 0.41 | 2.28 | 1.39 (12) |

## 3. Modelo de Espacio de Estados (`vida_ventaja` Kalman AR(1))

| Serie analizada | `n_ops` (`meses con ops`) | `rho` | `tau` | `LR (tau=0)` | Vida media (`meses`) | `IC 95% tau` |
|---|---:|---:|---:|---:|---:|---|
| **TEMPORADA_US4 (1990-2026)** | 2452 (253) | 0.00 | 0.40 | 252.32 | estática (τ=0) | `[0.4, 0.4]` |
| **TEMPORADA_INTL4 (M1 DR)** | 616 (65) | 0.00 | 0.40 | 48.90 | estática (τ=0) | `[0.4, 0.4]` |
| **IBS_US4 (1990-2026)** | 3306 (374) | 0.00 | 0.40 | 175.77 | estática (τ=0) | `[0.4, 0.4]` |
| **IBS_US4 (2006-2026 DR)** | 1495 (182) | 0.00 | 0.40 | 114.73 | estática (τ=0) | `[0.4, 0.4]` |

## 4. Correlación Normal vs Cola Izquierda (peor 20% equity US) y `N_eff` (`51m DESC+REP` común)
- **Diversificación efectiva:** 4 pilares `N_eff = 2.73` (`Sh = 1.83`); al sumar **`PRIMAS_CANASTA` (`5` pilares)** pasa a **`N_eff = 3.17` (`Sh = 1.81`)**.

| Pilar | `IBS_US` | `TEMP_US` | `TEMP_INTL4` | `CRIPTO` | `PRIMAS_5` |
|---|---:|---:|---:|---:|---:|
| **IBS_US** (`norm / cola20%`) | +1.00 / +1.00 | +0.24 / +0.23 | +0.22 / +0.21 | -0.33 / -0.12 | +0.22 / +0.68 |
| **TEMP_US** (`norm / cola20%`) | +0.24 / +0.23 | +1.00 / +1.00 | +0.84 / +0.93 | +0.07 / +0.27 | +0.51 / +0.38 |
| **TEMP_INTL4** (`norm / cola20%`) | +0.22 / +0.21 | +0.84 / +0.93 | +1.00 / +1.00 | +0.06 / +0.30 | +0.44 / +0.45 |
| **CRIPTO** (`norm / cola20%`) | -0.33 / -0.12 | +0.07 / +0.27 | +0.06 / +0.30 | +1.00 / +1.00 | -0.02 / -0.19 |
| **PRIMAS_5** (`norm / cola20%`) | +0.22 / +0.68 | +0.51 / +0.38 | +0.44 / +0.45 | -0.02 / -0.19 | +1.00 / +1.00 |
