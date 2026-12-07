# MOTOR_PROP_RETIROS: Motor Unificado Intradía `sin_overnight` para Retiros de Props (resultado, 2026-12-06)

Estado: RESULTADO — EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, veredicto **`NO_CONFIRMA`**, corrida `215.8s`). **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**

- Celdas evaluadas en M1 real: **`30`** (`5` arquetipos × `6` instrumentos CME) → **`30/30`** cumplen `friccion/R <= 0,08`.

## 1. Censo de Materia Prima (`2012–2026 DESC+REP`, Top 10 por Sharpe Neto)

| Celda (`Regla__Inst`) | `Ops` DR | `Fric/R` | `R/op Neto` | Sh Neto | Sh Bruto | `t` Neto |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`PROP_GAP_FADE_RTH__RTY`** | `326` | `0.0149` | `+0.0495` | **`0.391`** | `0.524` | `1.3` |
| **`PROP_NR7_STOP_RTH__CL`** | `332` | `0.0223` | `+0.0303` | **`0.312`** | `0.561` | `1.03` |
| **`PROP_C2VZ_GLOBEX__RTY`** | `1212` | `0.0229` | `+0.0147` | **`0.24`** | `0.685` | `0.8` |
| **`PROP_NR7_STOP_RTH__NQ`** | `349` | `0.0258` | `+0.0222` | **`0.215`** | `0.446` | `0.71` |
| **`PROP_NR7_STOP_RTH__GC`** | `292` | `0.0362` | `+0.0160` | **`0.175`** | `0.589` | `0.58` |
| **`PROP_GAP_FADE_RTH__NQ`** | `625` | `0.0214` | `-0.0027` | **`-0.027`** | `0.211` | `-0.09` |
| **`PROP_GAP_CONT_RTH__GC`** | `1140` | `0.0371` | `-0.0021` | **`-0.037`** | `0.641` | `-0.12` |
| **`PROP_GAP_CONT_RTH__YM`** | `911` | `0.0268` | `-0.0053` | **`-0.063`** | `0.274` | `-0.21` |
| **`PROP_C2VZ_GLOBEX__NQ`** | `1988` | `0.0286` | `-0.0040` | **`-0.084`** | `0.704` | `-0.28` |
| **`PROP_NR7_STOP_RTH__ES`** | `318` | `0.0411` | `-0.0125` | **`-0.121`** | `0.265` | `-0.4` |

## 2. Prueba 1: `MOTOR_PROP_NUEVO_WF` (`2016–2026-09` OOS Causal `DESC+REP`)

- **Sharpe OOS (`DESC+REP`):** **`-0.296` (`t = -0.84`, `q_BH = 0.7987`)** | `DESC=-0.146` | `REP=-0.835`.
- **Estabilidad mensual:** **`38.5%` meses positivos**, peor racha sin ganar `18` meses | **`p_placebo_wf = 0.7451`** (`med_nulo = 0.001`).

| Cuenta / Riesgo diario `σ` | `pasa (0,5x)` | `p_ganar (0,5x)` | `retiros` | `EV total` | `EV / mes` | `días` | `p_ganar (1,0x)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `50K` (`sd_200`) | `0.118` | **`0.053`** | `0.08` | `$-27` | **`$-4/m`** | `143` | `0.038` |
| `50K` (`sd_300`) | `0.159` | **`0.070`** | `0.11` | `$26` | **`$5/m`** | `107` | `0.053` |
| `50K` (`sd_400`) | `0.096` | **`0.030`** | `0.04` | `$-44` | **`$-13/m`** | `73` | `0.021` |
| `150K` (`sd_400`) | `0.066` | **`0.037`** | `0.06` | `$-134` | **`$-18/m`** | `160` | `0.023` |
| `150K` (`sd_600`) | `0.110` | **`0.056`** | `0.09` | `$-45` | **`$-8/m`** | `118` | `0.040` |

## 3. Prueba 2: Cruce `MOTOR_PROP_NUEVO_WF` + `DIVERSIFICADA10` (`2020–2026 DESC+REP`, igual vol)

- **Correlación diaria `MOTOR_PROP_NUEVO_WF` vs `DIVERSIFICADA10`:** **`0.0043`**.
- **`DIVERSIFICADA10` sola (`0,5x`):** Sh **`1.444`**, `68.3%` meses + (racha `3m`) | `50K EV/mes = $268`, `p_ganar = 0.107`.
- **`UNIFICADO_50_50_EQVOL` (`0,5x`):** Sh **`1.062` (`q_BH = 0.0173`)**, `60.0%` meses + (racha `4m`) | `50K EV/mes = $338`, `p_ganar = 0.160`.

**Aporte al referente:** une los bloques intradía de mayor stop-frente-a-fricción (`Gap ATR`, `ORB30`, `NR7 STOP`, `C2VZ Globex`) bajo selección decorrelacionada causal y los mide directamente por probabilidad de pase, EV mensual y rachas en simulador K28 de prop (`veredicto=NO_CONFIRMA`).
