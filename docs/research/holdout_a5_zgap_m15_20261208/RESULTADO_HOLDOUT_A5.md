# Resultado Apertura Única `HOLDOUT A5` — `ZONAS_GAPS_M15`

Fecha: `2026-12-08` | `cid`: `ZONAS_GAPS_M15::holdout_a5_20261208` | Tiempo: `125.4s` | **Veredicto Final: RECHAZADA_EN_HOLDOUT_A5**
Gobernanza: cortes calculados SOLO en `DESC`; `HOLDOUT_VENTANAS.jsonl` registrado antes de leer `HOLDOUT A5` (`potencia K27 = 0.186`, `n_ho=670`); **`TERMINAL >= 2026-10-01` 100% SELLADO**.

## Resultados congelados por partición (`DESC` -> `REP` -> `HOLDOUT A5`)

### `M1_c0_o0_m1_e11(FAV_LIM)` (PRIMARIA, celda=`[1, 0, 0, 1, 3, 2, 2, 2, 2, 4, 11]`)
| Partición | `n` (`ses`) | Bruto `R` | Neto `R` | Adv `R` | `p_ses` | `p_null (B=500)` | `PF_R / PF_pts` | `%yr+` | `sesgo_pts_ok` |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| `DESC_18_26` | 2009 (568) | +0.144 | **+0.100** | +0.085 | **0.0023** | 0.004 | 1.14 / 1.19 | 67% | True |
| `DESC_22_26` | 1625 (424) | +0.117 | **+0.073** | +0.059 | **0.0281** | 0.026 | 1.11 / 1.12 | 80% | True |
| `REP_18_26` | 651 (181) | +0.156 | **+0.112** | +0.098 | **0.0504** | 0.030 | 1.16 / 1.15 | 78% | True |
| `REP_22_26` | 581 (145) | +0.171 | **+0.128** | +0.114 | **0.0403** | 0.054 | 1.19 / 1.16 | 100% | True |
| `HOLDOUT_A5_18_26` | 670 (275) | +0.044 | **-0.001** | -0.016 | **0.5062** | 0.480 | 1.00 / 1.06 | 56% | False |
| `HOLDOUT_A5_22_26` | 506 (204) | +0.076 | **+0.032** | +0.018 | **0.3320** | 0.342 | 1.05 / 1.14 | 80% | True |

- Sizing en `HOLDOUT A5 (18-26)` (`MNQ $2/pt`): `1 MNQ fijo` = **$+2,151** (`MDD $3,066`, `Ret/MDD=0.70`) vs `inv_stop_floor (1R=$200)` = **$-362** (`MDD $6,982`, `Ret/MDD=-0.05`).
- E-Process (`DESC+REP+HO`): base `Ret/MDD=4.23` (`MDD=64.50R`) -> gestionado **`6.85`** (`MDD=16.21R`), estado `SONDA`.
- `Spearman(stop, R)` en `HOLDOUT A5`: `+0.558` | Régimen (`DESC->HO`): `ESTRUCTURAL_ESTABLE`.

### `M1_c0_o0_m0_e23(CON_LIM)` (PAR_DECORR, celda=`[1, 0, 0, 0, 3, 2, 2, 2, 2, 4, 23]`)
| Partición | `n` (`ses`) | Bruto `R` | Neto `R` | Adv `R` | `p_ses` | `p_null (B=500)` | `PF_R / PF_pts` | `%yr+` | `sesgo_pts_ok` |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| `DESC_18_26` | 3214 (698) | +0.084 | **+0.046** | +0.033 | **0.0768** | 0.084 | 1.07 / 1.05 | 67% | True |
| `DESC_22_26` | 2552 (497) | +0.086 | **+0.048** | +0.036 | **0.0853** | 0.078 | 1.07 / 1.02 | 80% | True |
| `REP_18_26` | 990 (212) | +0.070 | **+0.031** | +0.018 | **0.2742** | 0.270 | 1.04 / 0.99 | 67% | True |
| `REP_22_26` | 871 (156) | +0.046 | **+0.009** | -0.004 | **0.4375** | 0.438 | 1.01 / 0.96 | 60% | True |
| `HOLDOUT_A5_18_26` | 1168 (358) | -0.004 | **-0.045** | -0.059 | **0.8324** | 0.808 | 0.93 / 0.84 | 33% | False |
| `HOLDOUT_A5_22_26` | 860 (248) | -0.003 | **-0.043** | -0.056 | **0.7914** | 0.812 | 0.94 / 0.83 | 40% | False |

- Sizing en `HOLDOUT A5 (18-26)` (`MNQ $2/pt`): `1 MNQ fijo` = **$-12,300** (`MDD $15,511`, `Ret/MDD=-0.79`) vs `inv_stop_floor (1R=$200)` = **$-12,213** (`MDD $17,157`, `Ret/MDD=-0.71`).
- E-Process (`DESC+REP+HO`): base `Ret/MDD=1.93` (`MDD=64.61R`) -> gestionado **`1.91`** (`MDD=28.09R`), estado `SONDA`.
- `Spearman(stop, R)` en `HOLDOUT A5`: `+0.480` | Régimen (`DESC->HO`): `ESTRUCTURAL_ESTABLE`.

### Desglose anual en `HOLDOUT A5` — `M1_c0_o0_m1_e11(FAV_LIM)`
| Año | `n` (`ses`) | Suma `R` | Media `R` | `p_ses` | `WR` | `PF_R` |
|---:|---:|---:|---:|---:|---:|---:|
| 2018 | 5 (5) | -2.76 | **-0.552** | 0.885 | 20% | 0.35 |
| 2019 | 7 (7) | -6.57 | **-0.938** | 1.000 | 0% | 0.00 |
| 2020 | 81 (28) | +13.48 | **+0.166** | 0.190 | 33% | 1.25 |
| 2021 | 71 (31) | -20.85 | **-0.294** | 0.979 | 20% | 0.64 |
| 2022 | 81 (42) | +15.40 | **+0.190** | 0.132 | 35% | 1.30 |
| 2023 | 37 (25) | +3.91 | **+0.106** | 0.340 | 30% | 1.15 |
| 2024 | 63 (35) | +9.75 | **+0.155** | 0.250 | 33% | 1.25 |
| 2025 | 121 (48) | -20.10 | **-0.166** | 0.869 | 28% | 0.77 |
| 2026 | 204 (54) | +7.07 | **+0.035** | 0.377 | 32% | 1.05 |

## Verificación del Par Decorrelacionado en `HOLDOUT A5` (`FAV_LIM + CON_LIM`)

- Sesiones activas en `HOLDOUT A5`: `385` | `corr_HOLDOUT` = **`-0.015`**
- Suma `R` primaria = `-0.65 R` | Suma `R` secundaria = `-52.96 R` | Combo 50/50 = **`-26.81 R`** (`MDD=46.60 R`, **`Ret/MDD=-0.58`**).
