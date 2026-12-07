# FABRICA_FRECUENTE_PROP_V4: Tanda 4 de Estrategias Frecuentes Ortogonales para Props (resultado, 2026-12-06)

Estado: RESULTADO — Etapa EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, veredicto **`CONFIRMA`**, corrida `92.6s`). **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**

## 1. Tamizado Frecuente Ortogonal Tanda 4 (`2011–2026-09`)

Criterio causal en `DESC`: `Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25` y `|corr_normal_DESC| <= 0,30` contra `Carril2_Sell16`.

| Familia V4 | Banda | `% dias+ / ops/m` | `DESC Sh` (`2x`) | `REP Sh` | `DR Sh` (`t`) | `% meses +` | `p_placebo` | `corr DESC` / `DR` / `cola 5%` | Pasa |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `FAM_INTRA_ON_FADE_RRNEG` | `C4_DESCARTE` | `86.0%` / `44.8` | `-2.347` (`-4.225`) | `-1.898` | **`-2.246`** (`-7.69`) | `24.1%` | `1.0` | `0.01` / `0.0147` / **`-0.0663`** | NO |
| `FAM_INTRA_LONDON_FIX_FX` | `C4_DESCARTE` | `63.6%` / `18.3` | `-1.113` (`-2.065`) | `-1.215` | **`-1.136`** (`-3.89`) | `38.3%` | `1.0` | `-0.0239` / `-0.0124` / **`-0.0709`** | NO |
| `FAM_INTRA_NOISE_BAND_NO_EQ` | `C4_DESCARTE` | `98.2%` / `68.7` | `-2.252` (`-4.665`) | `-1.477` | **`-2.078`** (`-7.12`) | `31.2%` | `1.0` | `-0.0292` / `-0.0189` / **`-0.0473`** | NO |
| `FAM_BONOS_METALES_MOM_ACTIVO` | `C1_ALTA` | `93.0%` / `6.6` | `0.536` (`0.49`) | `1.89` | **`0.798`** (`2.7`) | `53.2%` | `0.098` | `0.0665` / `0.058` / **`0.0308`** | **SI** |
| `FAM_FX_G10_TREND_ACTIVO` | `C4_DESCARTE` | `88.4%` / `6.2` | `-0.596` (`-0.737`) | `-0.069` | **`-0.472`** (`-1.53`) | `33.3%` | `0.9804` | `-0.042` / `-0.0477` / **`0.0331`** | NO |

## 2. Prueba 1: `CANASTA_V4_FRECUENTE_DR` (`2011–2026-09 DESC+REP`)

- **Sobreviven el tamiz ortogonal `DESC`:** `1/5` (FAM_BONOS_METALES_MOM_ACTIVO).
- **Canasta V4 `1x`:** Sharpe **`0.785` (`t = 2.7`, `q_BH = 0.00344`)** | `% meses + = 53.2%` | racha `8m` | `MDD@10% = -15.58%` | `p_placebo = 0.0196`.
- **Estrés `2x`:** Sharpe **`0.738`** | `corr_cola_izq_5% = 0.0334`.

## 3. Prueba 2: `CARTERA_MAESTRA_PROP_V4` (`2020–2026-09 DESC+REP`)

- **Diversificación efectiva (`N_eff`):** **`4.57`** (vs `4.56` de `MAESTRA_V2`) | Empírico puro: Sh **`1.806`** (`q_BH = 6.8e-05`).

| Cartera (`Base_10x` calibrada en vivo) | `Sh vivo` | `% meses +` | Racha | `FTMO 100K sd_750 EV/m` (`P(cob)` / `Q_DLL`) | Mejor `FTMO EV/m` | `Lucid 50K sd_400 EV/m` (`p_ganar`) | `Lucid 150K sd_600` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`A_Solo_Carril2`** | **`0.5`** | **`61.7%`** | `3m` | `$175/m` (`0.314` / `0.567`) | **`$256/m`** (`sd_1250`) | `$72/m` (`0.171`) | `$72/m` |
| **`D_Hibrida_70_30`** | **`0.765`** | **`61.7%`** | `4m` | `$311/m` (`0.473` / `0.311`) | **`$590/m`** (`sd_1250`) | `$149/m` (`0.244`) | `$119/m` |
| **`CARTERA_MAESTRA_V1`** | **`0.816`** | **`66.7%`** | `4m` | `$332/m` (`0.545` / `0.252`) | **`$496/m`** (`sd_1250`) | `$142/m` (`0.248`) | `$111/m` |
| **`CARTERA_MAESTRA_V2`** | **`0.812`** | **`61.7%`** | `4m` | `$310/m` (`0.515` / `0.322`) | **`$586/m`** (`sd_1250`) | `$170/m` (`0.276`) | `$117/m` |
| **`CARTERA_MAESTRA_V4`** | **`0.823`** | **`60.0%`** | `4m` | `$306/m` (`0.525` / `0.340`) | **`$600/m`** (`sd_1250`) | `$160/m` (`0.264`) | `$117/m` |

**Aporte al referente:** evalúa la Tanda 4 de estrategias de alta participación diaria/semanal (M1 `sin_overnight` con `RR` negativo `0,5:1`, banda de ruido Zarattini no-equity y rotación `3d` macro/FX) manteniendo `|corr_normal_DESC| <= 0,30` (`veredicto=CONFIRMA`).
