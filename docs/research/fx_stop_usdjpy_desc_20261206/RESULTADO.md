# FX_STOP_USDJPY_DESC: Estructuras `STOP` en `USDJPY` `DESC` Virgen vs Drift Pasivo y Timing (resultado, 2026-12-06)

Estado: RESULTADO — EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`4` pruebas BH `q <= 0,10`, veredicto **`NO_CONFIRMA`**, corrida `73.3s`). **`HOLDOUT A5` (`EURUSD` y `USDJPY`) y `>= 2026-10-01` SELLADOS (`0` aperturas sábado NY K58).**

- Días hábiles `DESC` evaluados: **`2165`** (`2012-01 → 2026-09`), spot `USDJPY` `76.9 → 158.22` (`+105.7%` drift pasivo largo).

## 1. Pruebas Pre-registradas en `USDJPY DESC` Virgen (Fricción K69 `6J` Recíproca)

| Canasta | `N` est (`Clúster`) | Sh Neto (`t_nw`) | Sh Bruto | `q_BH` | Sh Buy | Sh Sell | `%Ops Buy` | β `USDJPY` | α Sharpe (`t_nw α`) | `p_timing_flip` (`med nulo`) | Pasa? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`CANASTA_REAL_170`** | `200 (170)` | **`-0.033` (`-0.09`)** | `0.657` | `0.7115` | `0.623` | `-0.665` | `51.1%` | `-0.0471` | **`-0.033` (`-0.08`)** | **`0.00498`** (`-3.158`) | `NO` |
| **`FAM_BREAKOUT_HL_RANGE_EXP`** | `36 (22)` | **`-0.201` (`-0.56`)** | `0.204` | `0.7115` | `0.193` | `-0.466` | `50.0%` | `-0.5861` | **`-0.195` (`-0.54`)** | **`0.00498`** (`-1.124`) | `NO` |
| **`FAM_BB_BAND_MACD`** | `25 (25)` | **`-0.154` (`-0.41`)** | `0.279` | `0.7115` | `0.453` | `-0.672` | `49.9%` | `0.4169` | **`-0.159` (`-0.42`)** | **`0.00498`** (`-1.064`) | `NO` |
| **`FAM_ATR_MA_TREND`** | `11 (7)` | **`0.383` (`1.07`)** | `0.826` | `0.5735` | `0.651` | `-0.156` | `55.8%` | `-0.9825` | **`0.393` (`1.09`)** | **`0.00498`** (`-0.67`) | `NO` |

## 2. Diagnóstico `Real vs 20 Nulos Sintéticos` en `USDJPY DESC` (`2.190` días)

- **Real (200 est.) mediana Sh neto / bruto:** `-0.0011` / `0.2355`.
- **20 Nulas sintéticas mediana Sh neto `[rango]`:** `0.2959` `[0.0324, 0.4791]` (`p_mediana = 1.0`).
- **Canasta Nulas mediana Sh vs Real (`-0.033`):** `0.583` (`p_canasta = 1.0`).

## 3. Cruce con Cartera Multi-Frente (`Cripto 1D+4H + Carril 2`, `2021–2026`, `10%` Vol Objetivo)

| Cartera (`DESC+REP 51m`) | `Sharpe` | `t` | `Ret anual` | `MDD` | `Calmar` | `% meses +` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Cripto_1D_4H`** | **`1.645`** | `3.39` | `15.55%` | `-6.67%` | `2.33` | `68.6%` |
| **`Carril2`** | **`0.569`** | `1.17` | `5.19%` | `-11.08%` | `0.47` | `62.7%` |
| **`USDJPY_STOP`** | **`0.236`** | `0.49` | `2.35%` | `-13.17%` | `0.18` | `58.8%` |
| **`Cartera_2F_Cripto_C2`** | **`1.592`** | `3.28` | `10.37%` | `-6.21%` | `1.67` | `68.6%` |
| **`Cartera_3F_Eq_USDJPY`** | **`1.349`** | `2.78` | `7.7%` | `-5.09%` | `1.51` | `68.6%` |
| **`Cartera_3F_40_40_20`** | **`1.525`** | `3.14` | `8.77%` | `-4.02%` | `2.18` | `68.6%` |

- **Correlación mensual `DESC+REP (51m)`:** `USDJPY_STOP` vs `Cripto_1D_4H` = **`0.08`**, `USDJPY_STOP` vs `Carril2` = **`0.051`**.
- **Correlación mensual `REP 2021–2026 (12m)`:** `FX_50_50_REP` vs `Cripto_1D_4H` = `0.23`, `FX_50_50_REP` vs `Carril2` = `-0.052` (Cartera 2F REP `Sh 2.35` → 3F c/ FX `Sh 1.631`).

**Aporte al referente:** separa con precisión estadística el drift largo de `USDJPY` frente al filo genuino de ruptura `STOP` en `2165` días `DESC` vírgenes (`veredicto=NO_CONFIRMA`) y cuantifica su correlación y aporte a la cartera confirmada `Cripto 1D+4H + Carril 2`.
