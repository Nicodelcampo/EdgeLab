# Mesetas Amplias Decorrelacionadas, Mapa Causal de Regímenes y Mejora del Generador

Fecha: `2026-12-08` | Script: `tools/buscar_mesetas_decorrelacionadas.py` | Base: `SERIES_DIARIAS` (`DESC n=1040`, `REP n=341`, `100` estrategias)
Gobernanza: **0 sesiones `HOLDOUT A5`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; selección/cortes solo en `DESC` y verificación pura en `REP`.

---

## 1. Pares de Meseta Amplia Decorrelacionados (Misma Familia, `corr_DESC <= 0,45`, Validados en `REP`)

- Total descubiertos en `DESC`: **`7`** pares **INTRA-ACTIVO** (mismo símbolo, distinta versión) y **`1`** pares **CROSS-ACTIVO** (misma familia en dos activos).
- Confirmados OOS en `REP` (`mean_A > 0` y `mean_B > 0` y `corr_REP <= 0,55`): **`5`** INTRA-ACTIVO y **`1`** CROSS-ACTIVO.

### Top Pares INTRA-ACTIVO (dos versiones rentables y decorrelacionadas de la misma familia en el mismo activo)

| Familia | Par (`A` vs `B`) | `corr DESC -> REP` | `Jaccard DESC` | `Sh A -> B` (`DESC`) | `Sh Combo DESC` | `Sh A -> B` (`REP`) | `Sh Combo REP` | `Ret/MDD REP` | Veredicto |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `FRANKLIN_SUB` | `FS_O_NQ` + `FS_S_NQ` | -0.02 -> -0.01 | 0.34 | 0.49 / 0.52 | **0.73** | 1.50 / 0.94 | **1.75** | 4.82 | `CONFIRMADO_OOS` |
| `FRANKLIN_SUB` | `FS_N_NQ` + `FS_O_NQ` | -0.01 -> +0.01 | 0.31 | 0.99 / 0.49 | **1.06** | 0.49 / 1.50 | **1.38** | 2.82 | `CONFIRMADO_OOS` |
| `FRANKLIN_SUB` | `FS_A20_NQ` + `FS_O_NQ` | -0.04 -> +0.05 | 0.27 | 0.72 / 0.49 | **0.87** | 0.07 / 1.50 | **1.13** | 2.33 | `CONFIRMADO_OOS` |
| `FRANKLIN_SUB` | `FS_N_NQ` + `FS_S_NQ` | +0.03 -> +0.07 | 0.26 | 0.99 / 0.52 | **1.06** | 0.49 / 0.94 | **0.95** | 2.32 | `CONFIRMADO_OOS` |
| `FRANKLIN_SUB` | `FS_A20_NQ` + `FS_N_NQ` | +0.00 -> -0.05 | 0.20 | 0.72 / 0.99 | **1.21** | 0.07 / 0.49 | **0.43** | 0.96 | `CONFIRMADO_OOS` |
| `FRANKLIN_SUB` | `FS_A20_NQ` + `FS_S_NQ` | +0.20 -> +0.56 | 0.55 | 0.72 / 0.52 | **0.80** | 0.07 / 0.94 | **0.57** | 0.95 | `NO_CONFIRMA` |
| `R_REVERSION` | `RQ5_NQ` + `R_NQ` | +0.38 -> +0.30 | 0.19 | 1.09 / 1.74 | **1.71** | -0.50 / 0.55 | **0.09** | 0.19 | `PARCIAL_OOS` |

### Top Pares CROSS-ACTIVO (misma estrategia decorrelacionada entre instrumentos)

| Familia | Par (`A` vs `B`) | `corr DESC -> REP` | `Sh A / B` (`DESC`) | `Sh Combo DESC` | `Sh A / B` (`REP`) | `Sh Combo REP` | `Ret/MDD REP` | Veredicto |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `R_REVERSION` | `RQ5_ES` + `R_NQ` | +0.33 -> +0.19 | 0.93 / 1.74 | **1.64** | 0.62 / 0.55 | **0.75** | 1.90 | `CONFIRMADO_OOS` |

---

## 2. Mapa Causal de Regímenes y Gestor E-Process sobre el Núcleo (`DESC -> REP`)

| Estrategia | Perfil `DESC` | `mean_R DESC -> REP` | Filtro Causal `DESC` | `REP` Sin -> Con Filtro | E-Process Base `Ret/MDD` -> Gest. `Ret/MDD` | `% Días Full` / Estado |
|---|---|---:|---|---|---:|---|
| `T_NQ` | `ESTRUCTURAL_ESTABLE` | +0.117 -> +0.083 | `-` | +0.083 | 14.95 (`mdd=8.5R`) -> **9.58** (`mdd=10.1R`) | 84% / `SONDA` |
| `T_ES` | `ESTRUCTURAL_ESTABLE` | +0.014 -> +0.075 | `-` | +0.075 | 1.38 (`mdd=24.5R`) -> **1.06** (`mdd=18.5R`) | 46% / `SONDA` |
| `R_NQ` | `ESTRUCTURAL_ESTABLE` | +0.313 -> +0.112 | `-` | +0.112 | 8.16 (`mdd=5.9R`) -> **11.41** (`mdd=3.9R`) | 93% / `ACTIVO` |
| `R_ES` | `REGIMEN_VOL_MEDIA` | -0.036 -> -0.090 | `vol_reg != VOL_ALTA` | -0.090 -> +0.091 | -0.74 (`mdd=31.5R`) -> **-0.78** (`mdd=21.2R`) | 61% / `SONDA` |
| `Z_NQ` | `REGIMEN_VOL_ALTA` | +0.193 -> +0.212 | `vol_reg != VOL_MEDIA` | +0.212 -> +0.185 | 7.47 (`mdd=3.9R`) -> **4.80** (`mdd=5.1R`) | 88% / `ACTIVO` |
| `SOMSF_NQ` | `ESTRUCTURAL_ESTABLE` | +0.062 -> +0.026 | `-` | +0.026 | 1.89 (`mdd=31.9R`) -> **0.60** (`mdd=27.0R`) | 54% / `SONDA` |
| `SOMSF_ES` | `ESTRUCTURAL_ESTABLE` | +0.003 -> +0.051 | `-` | +0.051 | 0.65 (`mdd=27.5R`) -> **0.89** (`mdd=16.0R`) | 48% / `SONDA` |
| `FR_NQ` | `ESTRUCTURAL_ESTABLE` | +0.064 -> -0.006 | `-` | -0.006 | 1.60 (`mdd=15.6R`) -> **3.92** (`mdd=7.5R`) | 84% / `SONDA` |
| `FR_ES` | `REGIMEN_VOL_ALTA` | +0.010 -> -0.004 | `vol_reg != VOL_BAJA` | -0.004 -> -0.117 | 0.19 (`mdd=16.4R`) -> **1.43** (`mdd=10.1R`) | 78% / `SONDA` |
| `FR_GC` | `REGIMEN_ESTRES` | -0.009 -> -0.080 | `estres_reg != CONTANGO` | -0.080 -> +0.010 | -0.31 (`mdd=22.8R`) -> **-0.34** (`mdd=20.1R`) | 75% / `SONDA` |

---

## 3. Ablación del Generador 2 Etapas (`max_corr_mismo_grupo = None` vs `0,45`)

| Variante Generador | Uncond Sharpe | Uncond `Ret/MDD` | Uncond `MDD_R` | Cond. Sharpe | Cond. `Ret/MDD` | Surv/Fold |
|---|---:|---:|---:|---:|---:|---:|
| Sin tope de correlación (`None`) | 0.35 | 1.33 | -12.69 | 0.90 | 1.33 | 0.15 |
| **Con `max_corr_mismo_grupo = 0,45`** | **0.35** | **1.33** | **-12.69** | **0.90** | **1.33** | 0.15 |

Última ventana limpia (`REP` [20260505, 20260828]): `0` sobrevivientes (`p_Simes = 0.2928`).
