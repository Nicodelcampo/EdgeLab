# Calibración del Generador de Regímenes bajo `HOLDOUT-A5`

Fecha: `2026-12-08` | Script: `tools/calibrar_generador_a5.py` | Ventana `VIVO` común: `[20210121, 20260828]` (`n=1066` días) | Tiempo: `46.2s`
Gobernanza: **0 sesiones `HOLDOUT A5`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; nulo `B=60` por volteo de sesión.

## Comparación justa sobre idénticos días `VIVO` (`t >= 315`)

| Variante | Folds act. | Eleg./fold | `R` Total | Sharpe | `MDD_R` | `Ret/MDD` | `p_regimen_Sh` (`nulo med`) | Perfil `VIVO` | E-Process Cartera |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| **`G1_2ET_BASE`** | 5/51 | 0.1 | +13.98 | **0.43** | -8.69 | **1.61** | **0.1000** (`-0.12`) | `SIN_SENAL` | 1.61 -> 0.84 (`ACTIVO`) |
| **`G2_2ET_CALIBRADO_A5`** | 19/51 | 0.5 | -50.00 | **-0.55** | -50.89 | **-0.98** | **0.9000** (`-0.01`) | `REGIMEN_VOL_MEDIA` | -0.98 -> -0.99 (`SONDA`) |
| **`G3_1ET_MESETA_DECORR`** | 50/51 | 3.4 | +61.86 | **0.84** | -26.50 | **2.33** | **0.0500** (`0.00`) | `ESTRUCTURAL_ESTABLE` | 2.33 -> 1.25 (`SONDA`) |
| **`G4_1ET_MESETA_DECORR_EPROC`** | 50/51 | 3.4 | +51.26 | **0.68** | -24.80 | **2.07** | **0.0667** (`0.00`) | `ESTRUCTURAL_ESTABLE` | 2.07 -> 1.45 (`SONDA`) |

## Tablero de Candidatos Activos (`<= 2026-09-30`) — Arquitectura Ganadora: **`G3_1ET_MESETA_DECORR`**

| Candidato | Familia | Inst. | `n_ops` (`189d`) | `mu_R` (`t_ses`) | Meseta | Perfil Régimen | E-Process (`Ret/MDD`) |
|---|---|---|---:|---:|---:|---|---|
| `T1A:3_ORO_ALMUERZO_GC:HIST_ORO_GC` | `T1A_3_ORO_ALMUERZO_GC` | GC | 53 | +0.454 (`2.78`) | 1.00 | `REGIMEN_VOL_BAJA` | `SONDA` (-0.73) |
| `T1A:3_ORO_ALMUERZO_GC:v1_g2_s1_RUP_SIG_TP_100H_S_MID50` | `T1A_3_ORO_ALMUERZO_GC` | GC | 64 | +0.339 (`2.30`) | 1.00 | `ESTRUCTURAL_ESTABLE` | `ACTIVO` (3.47) |
| `FS_O_NQ` | `FRANKLIN_SUB` | NQ | 29 | +1.007 (`2.24`) | 0.60 | `REGIMEN_CONTANGO` | `SONDA` (2.26) |
| `SOMSF_NQ` | `SOMSF` | NQ | 143 | +0.532 (`1.87`) | 0.67 | `ESTRUCTURAL_ESTABLE` | `SONDA` (1.47) |