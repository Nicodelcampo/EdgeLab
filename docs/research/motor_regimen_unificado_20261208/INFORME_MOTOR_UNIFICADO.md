# Motor 2 Etapas Unificado sobre Toda la Base (`HOLDOUT-A5`)

Fecha: `2026-12-08` | Script: `tools/motor_regimen_unificado_a5.py` | Universo: `1381` días `DESC+REP` x `142` estrategias (`42` de rescates Tier 1A/1B/2/3 en `R`) | Tiempo: `15.2s`
Gobernanza: **0 sesiones `HOLDOUT A5`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**.

---

## 1. Desempeño `VIVO` Walk-Forward + Controles y Ablación (`max_corr_mismo_grupo = 0,45`)

| Modelo / Control | Días `VIVO` | `R` Total | `R/día` | Sharpe Anual | `MDD_R` | `Ret/MDD` |
|---|---:|---:|---:|---:|---:|---:|
| **Motor 2 Etapas (`max_corr=0,45`)** | 1092 | +13.98 | +0.0128 | **0.42** | -8.69 | 1.61 |
| Motor 2 Etapas (sin tope corr) | 1092 | +13.98 | +0.0128 | **0.42** | -8.69 | 1.61 |
| Control Estático (match folds) | 1092 | +13.98 | +0.0128 | **0.42** | -8.69 | 1.61 |
| Control 1 Etapa (sin REP) | 1092 | +134.25 | +0.1229 | **1.84** | -11.07 | 12.13 |
| Control Sin Meseta | 1092 | +32.65 | +0.0299 | **0.83** | -8.69 | 3.76 |
| Control Azar | 1092 | +nan | +nan | **0.00** | nan | nan |

- **Control Nulo (volteo por sesión, `B=60`):** `p_regimen_sharpe = 0.1167`, `p_regimen_r_medio = 0.1333`, `FDR empírico = 1.000` (`surv/fold real = 0.10` vs `nulo = 0.14`), vida media = `2` meses.
- **Cartera condicional (`folds_activos = 5/52`):** Sharpe = **1.37** vs Estático match = `1.37`.

## 2. Regímenes Causales y E-Process sobre la Cartera `VIVO` del Generador

- Perfil dominante primera mitad `VIVO`: **`SIN_SENAL`** (`mean_R` 1ra mitad = `+0.0000` -> 2da mitad = `+0.0256`).
- **Gestor E-Process sobre cartera `VIVO`:** `Ret/MDD` base = `1.61` (`MDD=8.69R`) -> gestionado = **`0.84`** (`MDD=7.41R`), `% días full = 97%`, estado actual = `ACTIVO`.

## 3. Pares de Meseta Decorrelacionados Unificados (`17` encontrados, `6` confirmados OOS)

| Familia | Tipo | Par (`A` + `B`) | `corr DESC -> REP` | `Sh Combo DESC -> REP` | `Ret/MDD REP` | Veredicto |
|---|---|---|---:|---:|---:|---|
| `FRANKLIN_SUB` | INTRA_ACTIVO | `FS_O_NQ` + `FS_S_NQ` | -0.02 -> -0.01 | 0.73 -> **1.75** | 4.82 | `CONFIRMADO_OOS` |
| `FRANKLIN_SUB` | INTRA_ACTIVO | `FS_N_NQ` + `FS_O_NQ` | -0.01 -> +0.01 | 1.06 -> **1.38** | 2.82 | `CONFIRMADO_OOS` |
| `FRANKLIN_SUB` | INTRA_ACTIVO | `FS_A20_NQ` + `FS_O_NQ` | -0.04 -> +0.05 | 0.87 -> **1.13** | 2.33 | `CONFIRMADO_OOS` |
| `FRANKLIN_SUB` | INTRA_ACTIVO | `FS_N_NQ` + `FS_S_NQ` | +0.03 -> +0.07 | 1.06 -> **0.95** | 2.32 | `CONFIRMADO_OOS` |
| `FRANKLIN_SUB` | INTRA_ACTIVO | `FS_A20_NQ` + `FS_N_NQ` | +0.00 -> -0.05 | 1.21 -> **0.43** | 0.96 | `CONFIRMADO_OOS` |
| `R_REVERSION` | CROSS_ACTIVO | `RQ5_ES` + `R_NQ` | +0.33 -> +0.19 | 1.64 -> **0.75** | 1.90 | `CONFIRMADO_OOS` |
| `T23_T3_2A_SEGUNDO_INTENTO_NQ` | INTRA_ACTIVO | `T23:T3_2A_SEGUNDO_INTENTO_NQ:N0_r2_ah2_d0_CONF_2R` + `T23:T3_2A_SEGUNDO_INTENTO_NQ:N2_r1_ah0_d0_CONF_Z1` | +0.06 -> -0.25 | 1.14 -> **1.32** | 4.47 | `PARCIAL_OOS` |
| `FRANKLIN_SUB` | INTRA_ACTIVO | `FS_A20_NQ` + `FS_S_NQ` | +0.20 -> +0.56 | 0.80 -> **0.57** | 0.95 | `NO_CONFIRMA` |
| `R_REVERSION` | INTRA_ACTIVO | `RQ5_NQ` + `R_NQ` | +0.38 -> +0.30 | 1.71 -> **0.09** | 0.19 | `PARCIAL_OOS` |
| `T23_T2_2_U1_NQ_A_ES_CRUZADO` | INTRA_ACTIVO | `T23:T2_2_U1_NQ_A_ES_CRUZADO:esc2_N1_x1_AH0_VOL_VUELTA_T1` + `T23:T2_2_U1_NQ_A_ES_CRUZADO:esc2_N1_x2_AH0_RET10_T1` | +0.28 -> +0.09 | 0.96 -> **-0.09** | -0.12 | `NO_CONFIRMA` |
| `T23_T2_1_U1_ES_A_NQ_CRUZADO` | INTRA_ACTIVO | `T23:T2_1_U1_ES_A_NQ_CRUZADO:esc2_N0_x0_AH0_VOL_VUELTA_T1` + `T23:T2_1_U1_ES_A_NQ_CRUZADO:esc2_N0_x2_AH1_E1A_T1` | -0.12 -> -0.05 | 2.67 -> **-0.85** | -0.72 | `NO_CONFIRMA` |
| `T23_T2_1_U1_ES_A_NQ_CRUZADO` | INTRA_ACTIVO | `T23:T2_1_U1_ES_A_NQ_CRUZADO:esc2_N0_x0_AH0_VOL_VUELTA_T1` + `T23:T2_1_U1_ES_A_NQ_CRUZADO:esc2_N0_x2_AH1_E1A_T2` | +0.04 -> -0.06 | 0.95 -> **-0.87** | -0.78 | `NO_CONFIRMA` |
| `T23_T2_1_U1_ES_A_NQ_CRUZADO` | INTRA_ACTIVO | `T23:T2_1_U1_ES_A_NQ_CRUZADO:esc1_N0_x2_AH1_E1A_T3` + `T23:T2_1_U1_ES_A_NQ_CRUZADO:esc2_N0_x2_AH1_E1A_T1` | +0.19 -> -0.00 | 2.34 -> **-0.98** | -0.81 | `NO_CONFIRMA` |
| `T23_T2_1_U1_ES_A_NQ_CRUZADO` | INTRA_ACTIVO | `T23:T2_1_U1_ES_A_NQ_CRUZADO:esc1_N0_x2_AH1_E1A_T3` + `T23:T2_1_U1_ES_A_NQ_CRUZADO:esc2_N0_x2_AH1_E1A_T3` | +0.42 -> +0.37 | 1.07 -> **-1.01** | -0.85 | `NO_CONFIRMA` |
| `T23_T2_1_U1_ES_A_NQ_CRUZADO` | INTRA_ACTIVO | `T23:T2_1_U1_ES_A_NQ_CRUZADO:esc1_N0_x2_AH1_E1A_T3` + `T23:T2_1_U1_ES_A_NQ_CRUZADO:esc2_N0_x2_AH1_E1A_T2` | +0.40 -> -0.03 | 0.85 -> **-1.04** | -0.83 | `NO_CONFIRMA` |

## 4. Tablero de Candidatos HOY (Última Ventana Limpia `REP [20260505, 20260828]`, `p_Simes = 0.2928`, `n = 0`)

| Candidato | Familia | Inst. | `IS t_ses` | `REP mu_R` (`n`, `q_BH`) | Perfil Régimen | E-Process (`Ret/MDD`) |
|---|---|---|---:|---|---|---|
| _Ningún candidato sobrevivió en la última ventana limpia_ | - | - | - | - | - | - |