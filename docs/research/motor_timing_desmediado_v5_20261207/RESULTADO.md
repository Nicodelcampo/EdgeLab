# MOTOR_TIMING_DESMEDIADO_V5: Motor Multi-Activo Frecuente con Senal de Timing Desmediada (resultado, 2026-12-07)

Estado: RESULTADO — Etapa EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, veredicto **`NO_CONFIRMA`**, corrida `116.7s`). Universo evaluado: **`995`** estrategias en `42` series D1. **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**

> **AFECTADO por K71 (2026-12-09)**: fabrica_primas_prop.cargar_cme_d1_limpio armaba D1 de CME sin ajuste de roll (vía m1_largo.cargar, invisible para la búsqueda del nombre de archivo); sensibilidad chica en DESC+REP (canasta 1,136 → 1,123). Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. Resuelto: 2026-12-09: cargador ajusta por razón; primas_holdout_a6 mide la versión ajustada. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

## 1. Tamizado Frecuente Ortogonal Tanda 5 (`2011–2026-09` OOS Causal)

Criterio causal en `DESC`: `Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25` y `|corr_normal_DESC| <= 0,30` contra `Carril2_Sell16`.

| Variante V5 | Banda | `% dias+ / ops/m` | `DESC Sh` (`2x`) | `REP Sh` | `DR Sh` (`t`) | `% meses +` | `p_placebo` | `corr DESC` / `DR` / `cola 5%` | Pasa |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `FAM_MOTOR_TIMING_DESM_ALL` | `C4_DESCARTE` | `100.0%` / `15.8` | `-0.055` (`-0.203`) | `-0.977` | **`-0.27`** (`-0.91`) | `45.4%` | `0.5882` | `0.147` / `0.136` / **`0.0726`** | NO |
| `FAM_MOTOR_TIMING_DESM_NO_EQ` | `C4_DESCARTE` | `100.0%` / `12.7` | `-0.255` (`-0.4`) | `-0.875` | **`-0.397`** (`-1.34`) | `46.1%` | `0.7843` | `0.0127` / `0.0107` / **`-0.064`** | NO |

## 2. Prueba 1: `MOTOR_V5_TIMING_DESM_DR` (`2011–2026-09 DESC+REP`)

- **Sobreviven el tamiz ortogonal `DESC`:** `0/2` (ninguna).
- **Motor V5 `1x`:** Sharpe **`0.0` (`t = 0.0`, `q_BH = 0.5`)** | `% meses + = 0.0%` | racha `141m` | `MDD@10% = 0.0%` | `p_placebo = 1.0`.
- **Estrés `2x`:** Sharpe **`0.0`** | `corr_cola_izq_5% = 0.0`.

## 3. Prueba 2: `CARTERA_MAESTRA_PROP_V5` (`2020–2026-09 DESC+REP`)

- **Diversificación efectiva (`N_eff`):** **`4.57`** (vs `4.57` de `MAESTRA_V4`) | Empírico puro: Sh **`1.806`** (`q_BH = 6.8e-05`).

| Cartera (`Base_10x` calibrada en vivo) | `Sh vivo` | `% meses +` | Racha | `FTMO 100K sd_750 EV/m` (`P(cob)` / `Q_DLL`) | Mejor `FTMO EV/m` | `Lucid 50K sd_400 EV/m` (`p_ganar`) | `Lucid 150K sd_600` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`A_Solo_Carril2`** | **`0.5`** | **`61.7%`** | `3m` | `$175/m` (`0.314` / `0.567`) | **`$256/m`** (`sd_1250`) | `$72/m` (`0.171`) | `$72/m` |
| **`D_Hibrida_70_30`** | **`0.765`** | **`61.7%`** | `4m` | `$311/m` (`0.473` / `0.311`) | **`$590/m`** (`sd_1250`) | `$149/m` (`0.244`) | `$119/m` |
| **`CARTERA_MAESTRA_V1`** | **`0.816`** | **`66.7%`** | `4m` | `$332/m` (`0.545` / `0.252`) | **`$496/m`** (`sd_1250`) | `$142/m` (`0.248`) | `$111/m` |
| **`CARTERA_MAESTRA_V2`** | **`0.812`** | **`61.7%`** | `4m` | `$310/m` (`0.515` / `0.322`) | **`$586/m`** (`sd_1250`) | `$170/m` (`0.276`) | `$117/m` |
| **`CARTERA_MAESTRA_V4`** | **`0.823`** | **`60.0%`** | `4m` | `$306/m` (`0.525` / `0.340`) | **`$600/m`** (`sd_1250`) | `$160/m` (`0.264`) | `$117/m` |
| **`CARTERA_MAESTRA_V5`** | **`0.823`** | **`60.0%`** | `4m` | `$306/m` (`0.525` / `0.340`) | **`$600/m`** (`sd_1250`) | `$160/m` (`0.264`) | `$117/m` |

## 4. Top-10 Activas Seleccionadas para 2026
- **`FAM_MOTOR_TIMING_DESM_ALL` (`10`):** `VOL_SPIKE_S__NQ` (`t=3.02`), `TURN_TUE_L__EEM` (`t=2.92`), `Z3_MR_S__EEM` (`t=2.56`), `RSI2_S__NG` (`t=2.1`), `PB_SMA20_L__TLT` (`t=2.07`), `HIGHVOL_MR_S__NG` (`t=2.01`), `LOWVOL_MOM_LS__EFA` (`t=1.96`), `EMA20_100_LS__SHY` (`t=1.95`), `VOL_SPIKE_S__ES` (`t=1.93`), `TSMOM126_LS__SI` (`t=1.92`).
- **`FAM_MOTOR_TIMING_DESM_NO_EQ` (`10`):** `RSI2_S__NG` (`t=2.1`), `PB_SMA20_L__TLT` (`t=2.07`), `HIGHVOL_MR_S__NG` (`t=2.01`), `EMA20_100_LS__SHY` (`t=1.95`), `TSMOM126_LS__SI` (`t=1.92`), `TSMOM126_LS__GLD` (`t=1.91`), `RSI5_S__IEF` (`t=1.88`), `TSMOM126_LS__GC` (`t=1.87`), `NR_BO_LS__ZN` (`t=1.8`), `TOM_L__HYG` (`t=1.62`).

**Aporte al referente:** somete a prueba empírica la hipótesis abierta de `MOTOR_V3` operando la señal desmediada causal (`pos - E_causal[pos]`) al ~`100%` de participación diaria sobre `42` series D1 (`veredicto=NO_CONFIRMA`).

> **Corrección 2026-12-30 (K77):** el motor pedía 44 series y corrió 42: faltaban DBC e IEI por el lector. No se remidió; el veredicto era NO_CONFIRMA.
