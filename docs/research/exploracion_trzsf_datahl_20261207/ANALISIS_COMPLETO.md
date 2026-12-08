# Diagnóstico Profundo `T, R, Z, SOM, Franklin` + Exploración `Data Highs & Lows` (`DESC A5`, 2026-12-07)

**Estado:** Parte 1 sobre curvas ya abiertas (`dev` + `holdout` + `fw20261206`). Parte 2 (`Data Highs & Lows`) `EXPLORATORIO_DESC_SOLO` (`0` lecturas en `REP`/`HOLDOUT`). Tiempo: `36.9s`.

## Parte 1 — `T, R, Z, SOM, Franklin`: ¿Cambiaron las expectativas?

| Estrategia (unidad) | Régimen base (`dev`) | `n_dev` | Media `dev` | `n_OOS` | Suma `OOS` | Media `OOS` | Banda MC 90% | Percentil MC | Media post. (`dev` / `0.5×dev`) | `P(μ>0)` (`full`/`half`) |
|---|---|---:|---:|---:|---:|---:|---|---:|---|---|
| `T (pts NQ)` | Full 2012-26 | 2703 | +9.131 | 36 | **+445.48** | +12.374 | [-427.5, +1111.2] | 60.5% | +9.492 / +5.433 | 98.6% / 89.7% |
| `T (pts NQ)` | OOS 2020-26 | 1536 | +15.683 | 36 | **+445.48** | +12.374 | [-378.8, +1550.2] | 42.7% | +15.066 / +8.688 | 98.3% / 89.0% |
| `T (pts NQ)` | Reciente 2024-26 | 614 | +19.429 | 36 | **+445.48** | +12.374 | [-348.8, +1767.2] | 35.4% | +17.820 / +10.321 | 98.2% / 88.7% |
| `R (pts NQ)` | Full 2012-26 | 602 | +21.148 | 8 | **-527.89** | -65.987 | [-256.0, +673.8] | 0.5% | +14.030 / +4.320 | 91.7% / 66.5% |
| `R (pts NQ)` | OOS 2020-26 | 250 | +47.426 | 8 | **-527.89** | -65.987 | [-284.4, +1070.9] | 1.1% | +27.492 / +7.947 | 89.9% / 64.4% |
| `R (pts NQ)` | Reciente 2024-26 | 101 | +75.873 | 8 | **-527.89** | -65.987 | [-14.3, +1378.0] | 0.1% | +27.693 / +2.641 | 81.5% / 53.4% |
| `Z (pts NQ)` | Full 2012-26 | 331 | +16.151 | 10 | **+757.72** | +75.772 | [-263.9, +569.1] | 98.9% | +22.579 / +15.374 | 99.7% / 96.8% |
| `Z (pts NQ)` | OOS 2020-26 | 173 | +31.966 | 10 | **+757.72** | +75.772 | [-221.6, +832.3] | 92.0% | +40.547 / +27.695 | 99.8% / 97.3% |
| `Z (pts NQ)` | Reciente 2024-26 | 68 | +40.178 | 10 | **+757.72** | +75.772 | [-233.0, +1032.8] | 82.6% | +53.361 / +40.712 | 98.7% / 95.6% |
| `SOM (R)` | Full 2012-26 | 3253 | +0.062 | 43 | **+4.58** | +0.106 | [-7.9, +14.1] | 62.0% | +0.064 / +0.035 | 96.7% / 84.0% |
| `SOM (R)` | OOS 2020-26 | 1592 | +0.079 | 43 | **+4.58** | +0.106 | [-6.8, +14.3] | 59.2% | +0.081 / +0.046 | 96.0% / 83.8% |
| `SOM (R)` | Reciente 2024-26 | 648 | +0.099 | 43 | **+4.58** | +0.106 | [-6.4, +15.1] | 53.7% | +0.101 / +0.061 | 92.6% / 81.2% |

### Desglose Holdout (`Oct 1–Nov 13`) vs Forward (`Nov 14–Dec 6`)

- **`T_split`**: `{'hold_n': 26, 'hold_sum': 369.25, 'fw_n': 10, 'fw_sum': 76.23, 'fw_cb_sum': 76.23, 'oos_cb_sum': 445.48}`
- **`R_split`**: `{'hold_n': 5, 'hold_sum': 1441.75, 'fw_n': 3, 'fw_sum': -1969.65, 'fw_cb_sum': -1017.52, 'oos_cb_sum': 424.24}`
- **`Z_split`**: `{'hold_n': 7, 'hold_sum': 960.98, 'fw_n': 3, 'fw_sum': -203.27, 'fw_cb_sum': -182.95, 'oos_cb_sum': 778.04}`
- **`SOM_split`**: `{'hold_n': 29, 'hold_sum': 4.678, 'fw_n': 14, 'fw_sum': -0.097}`

### Correlación diaria OOS (`2026-10-01..2026-12-06`)

```json
{
 "T": {
  "T": 1.0,
  "R": 0.108,
  "Z": -0.161,
  "SOM": 0.295,
  "FRANKLIN": 0.201
 },
 "R": {
  "T": 0.108,
  "R": 1.0,
  "Z": -0.005,
  "SOM": 0.446,
  "FRANKLIN": 0.233
 },
 "Z": {
  "T": -0.161,
  "R": -0.005,
  "Z": 1.0,
  "SOM": -0.215,
  "FRANKLIN": -0.201
 },
 "SOM": {
  "T": 0.295,
  "R": 0.446,
  "Z": -0.215,
  "SOM": 1.0,
  "FRANKLIN": 0.337
 },
 "FRANKLIN": {
  "T": 0.201,
  "R": 0.233,
  "Z": -0.201,
  "SOM": 0.337,
  "FRANKLIN": 1.0
 }
}
```

### Info/mes y Sharpe en `estabilidad_cartera_20261126/SERIES_DIARIAS`

```json
{
 "C2VZ_ES": {
  "sh_anual": 0.68,
  "info_mes": 0.038,
  "tot": 7163.7
 },
 "C2VZ_NQ": {
  "sh_anual": 0.983,
  "info_mes": 0.08,
  "tot": 17713.2
 },
 "ES5N_ES": {
  "sh_anual": 0.45,
  "info_mes": 0.017,
  "tot": 3830.6
 },
 "ES5N_GC": {
  "sh_anual": -0.536,
  "info_mes": 0.024,
  "tot": -3829.0
 },
 "ES5N_NQ": {
  "sh_anual": 0.76,
  "info_mes": 0.048,
  "tot": 11949.3
 },
 "ES5N_RTY": {
  "sh_anual": -0.348,
  "info_mes": 0.01,
  "tot": -1827.8
 },
 "ES5N_YM": {
  "sh_anual": -0.406,
  "info_mes": 0.014,
  "tot": -2462.4
 },
 "FR_ES": {
  "sh_anual": 0.216,
  "info_mes": 0.004,
  "tot": 1910.0
 },
 "FR_GC": {
  "sh_anual": -0.185,
  "info_mes": 0.003,
  "tot": -1523.5
 },
 "FR_NQ": {
  "sh_anual": 0.667,
  "info_mes": 0.037,
  "tot": 12776.1
 },
 "FR_RTY": {
  "sh_anual": -0.386,
  "info_mes": 0.012,
  "tot": -2261.8
 },
 "FR_YM": {
  "sh_anual": -0.702,
  "info_mes": 0.041,
  "tot": -4583.7
 },
 "RQ5_ES": {
  "sh_anual": 0.55,
  "info_mes": 0.025,
  "tot": 7530.3
 },
 "RQ5_GC": {
  "sh_anual": 0.166,
  "info_mes": 0.002,
  "tot": 2484.8
 },
 "RQ5_NQ": {
  "sh_anual": 0.778,
  "info_mes": 0.05,
  "tot": 19223.0
 },
 "RQ5_RTY": {
  "sh_anual": -0.087,
  "info_mes": 0.001,
  "tot": -704.2
 },
 "RQ5_YM": {
  "sh_anual": -0.465,
  "info_mes": 0.018,
  "tot": -4541.0
 },
 "R_ES": {
  "sh_anual": -0.144,
  "info_mes": 0.002,
  "tot": -1324.0
 },
 "R_NQ": {
  "sh_anual": 1.414,
  "info_mes": 0.167,
  "tot": 16481.1
 },
 "SOMSF_NQ": {
  "sh_anual": 0.74,
  "info_mes": 0.046,
  "tot": 25051.8
 },
 "T_ES": {
  "sh_anual": 0.412,
  "info_mes": 0.014,
  "tot": 4506.3
 },
 "T_NQ": {
  "sh_anual": 1.764,
  "info_mes": 0.259,
  "tot": 35155.6
 },
 "V_NQ": {
  "sh_anual": 0.834,
  "info_mes": 0.058,
  "tot": 15634.6
 },
 "Z_NQ": {
  "sh_anual": 0.992,
  "info_mes": 0.082,
  "tot": 7824.4
 },
 "FS_A1_NQ": {
  "sh_anual": -0.416,
  "info_mes": 0.014,
  "tot": -6174.2
 },
 "FS_A20_NQ": {
  "sh_anual": 0.684,
  "info_mes": 0.039,
  "tot": 16880.6
 },
 "FS_C_NQ": {
  "sh_anual": 0.644,
  "info_mes": 0.035,
  "tot": 5144.0
 },
 "FS_E_NQ": {
  "sh_anual": -0.076,
  "info_mes": 0.0,
  "tot": -513.8
 },
 "FS_F_NQ": {
  "sh_anual": 0.715,
  "info_mes": 0.043,
  "tot": 7256.3
 },
 "FS_N_NQ": {
  "sh_anual": 0.689,
  "info_mes": 0.04,
  "tot": 9024.1
 },
 "FS_O_NQ": {
  "sh_anual": 0.512,
  "info_mes": 0.022,
  "tot": 6189.9
 },
 "FS_P_NQ": {
  "sh_anual": 0.295,
  "info_mes": 0.007,
  "tot": 3047.3
 },
 "FS_Q_NQ": {
  "sh_anual": -0.083,
  "info_mes": 0.001,
  "tot": -494.0
 },
 "FS_S_NQ": {
  "sh_anual": 0.476,
  "info_mes": 0.019,
  "tot": 13261.7
 },
 "FS_W_NQ": {
  "sh_anual": -0.114,
  "info_mes": 0.001,
  "tot": -2715.0
 },
 "SOMSF_ES": {
  "sh_anual": 0.253,
  "info_mes": 0.005,
  "tot": 5080.2
 },
 "SOMSF_YM": {
  "sh_anual": -0.457,
  "info_mes": 0.017,
  "tot": -6797.0
 },
 "SOMSF_RTY": {
  "sh_anual": -0.325,
  "info_mes": 0.009,
  "tot": -3909.0
 },
 "C2EVRP_NQ": {
  "sh_anual": 0.226,
  "info_mes": 0.004,
  "tot": 7481.5
 },
 "C2EVRP_ES": {
  "sh_anual": 0.251,
  "info_mes": 0.005,
  "tot": 4078.9
 },
 "C2_D7_ES": {
  "sh_anual": 0.18,
  "info_mes": 0.003,
  "tot": 1781.3
 },
 "C2_D7_GC": {
  "sh_anual": 0.945,
  "info_mes": 0.074,
  "tot": 9028.0
 },
 "C2_D7_NQ": {
  "sh_anual": 0.172,
  "info_mes": 0.002,
  "tot": 2952.9
 },
 "C2_D7_RTY": {
  "sh_anual": -0.172,
  "info_mes": 0.002,
  "tot": -966.5
 },
 "C2_D7_YM": {
  "sh_anual": -0.047,
  "info_mes": 0.0,
  "tot": -328.9
 },
 "C2_D7N_ES": {
  "sh_anual": 0.632,
  "info_mes": 0.033,
  "tot": 8345.9
 },
 "C2_D7N_GC": {
  "sh_anual": 0.522,
  "info_mes": 0.023,
  "tot": 2835.0
 },
 "C2_D7N_NQ": {
  "sh_anual": 0.333,
  "info_mes": 0.009,
  "tot": 6369.6
 },
 "C2_D7N_RTY": {
  "sh_anual": 0.169,
  "info_mes": 0.002,
  "tot": 1075.4
 },
 "C2_D7N_YM": {
  "sh_anual": 0.271,
  "info_mes": 0.006,
  "tot": 2301.3
 },
 "C2_IBS_ES": {
  "sh_anual": 0.116,
  "info_mes": 0.001,
  "tot": 1309.6
 },
 "C2_IBS_NQ": {
  "sh_anual": 0.277,
  "info_mes": 0.006,
  "tot": 5170.4
 },
 "C2_IBS_RTY": {
  "sh_anual": 0.338,
  "info_mes": 0.01,
  "tot": 1955.2
 },
 "C2_IBS_YM": {
  "sh_anual": 0.167,
  "info_mes": 0.002,
  "tot": 1485.8
 },
 "C2_IBSN_ES": {
  "sh_anual": -0.166,
  "info_mes": 0.002,
  "tot": -2273.0
 },
 "C2_IBSN_NQ": {
  "sh_anual": -0.511,
  "info_mes": 0.022,
  "tot": -11838.7
 },
 "C2_IBSN_RTY": {
  "sh_anual": -0.089,
  "info_mes": 0.001,
  "tot": -619.7
 },
 "C2_IBSN_YM": {
  "sh_anual": -0.087,
  "info_mes": 0.001,
  "tot": -853.9
 },
 "C2_TOM_ES": {
  "sh_anual": 0.099,
  "info_mes": 0.001,
  "tot": 913.3
 },
 "C2_TOM_NQ": {
  "sh_anual": 0.206,
  "info_mes": 0.004,
  "tot": 3551.3
 },
 "C2_TOM_RTY": {
  "sh_anual": 0.251,
  "info_mes": 0.005,
  "tot": 1431.2
 },
 "C2_TOM_YM": {
  "sh_anual": 0.209,
  "info_mes": 0.004,
  "tot": 1456.6
 },
 "C2_TOMN_ES": {
  "sh_anual": 0.78,
  "info_mes": 0.051,
  "tot": 9391.2
 },
 "C2_TOMN_NQ": {
  "sh_anual": 0.856,
  "info_mes": 0.061,
  "tot": 18498.5
 },
 "C2_TOMN_RTY": {
  "sh_anual": 0.395,
  "info_mes": 0.013,
  "tot": 2787.2
 },
 "C2_TOMN_YM": {
  "sh_anual": 0.684,
  "info_mes": 0.039,
  "tot": 5831.5
 },
 "C2_TT_ES": {
  "sh_anual": 0.255,
  "info_mes": 0.005,
  "tot": 2411.2
 },
 "C2_TT_NQ": {
  "sh_anual": 0.6,
  "info_mes": 0.03,
  "tot": 8648.0
 },
 "C2_TT_RTY": {
  "sh_anual": 0.109,
  "info_mes": 0.001,
  "tot": 588.3
 },
 "C2_TT_YM": {
  "sh_anual": -0.054,
  "info_mes": 0.0,
  "tot": -406.6
 },
 "C2_TTN_ES": {
  "sh_anual": -0.102,
  "info_mes": 0.001,
  "tot": -873.7
 },
 "C2_TTN_NQ": {
  "sh_anual": -0.076,
  "info_mes": 0.0,
  "tot": -1182.9
 },
 "C2_TTN_RTY": {
  "sh_anual": -0.421,
  "info_mes": 0.015,
  "tot": -1969.2
 },
 "C2_TTN_YM": {
  "sh_anual": 0.153,
  "info_mes": 0.002,
  "tot": 870.4
 },
 "C2_DBO_ES": {
  "sh_anual": -1.631,
  "info_mes": 0.222,
  "tot": -10966.0
 },
 "C2_DBO_GC": {
  "sh_anual": 0.153,
  "info_mes": 0.002,
  "tot": 1933.8
 },
 "C2_DBO_NQ": {
  "sh_anual": 0.029,
  "info_mes": 0.0,
  "tot": 401.8
 },
 "C2_DBON_ES": {
  "sh_anual": -1.091,
  "info_mes": 0.099,
  "tot": -7440.4
 },
 "C2_DBON_GC": {
  "sh_anual": -0.839,
  "info_mes": 0.059,
  "tot": -8004.7
 },
 "C2_DBON_NQ": {
  "sh_anual": -0.661,
  "info_mes": 0.036,
  "tot": -9029.0
 },
 "C2_EVRPN_ES": {
  "sh_anual": 0.163,
  "info_mes": 0.002,
  "tot": 1986.6
 },
 "C2_EVRPN_NQ": {
  "sh_anual": 0.463,
  "info_mes": 0.018,
  "tot": 8907.5
 },
 "C2_P80_ES": {
  "sh_anual": 0.226,
  "info_mes": 0.004,
  "tot": 3015.7
 },
 "C2_P80_NQ": {
  "sh_anual": 0.213,
  "info_mes": 0.004,
  "tot": 4623.2
 },
 "C2_P80_YM": {
  "sh_anual": 0.207,
  "info_mes": 0.004,
  "tot": 2035.8
 },
 "C2_P80N_ES": {
  "sh_anual": 0.506,
  "info_mes": 0.021,
  "tot": 2155.7
 },
 "C2_P80N_NQ": {
  "sh_anual": 0.795,
  "info_mes": 0.053,
  "tot": 6878.8
 },
 "C2_P80N_YM": {
  "sh_anual": 0.475,
  "info_mes": 0.019,
  "tot": 1812.5
 },
 "C2_ROT_ES": {
  "sh_anual": 0.086,
  "info_mes": 0.001,
  "tot": 753.5
 },
 "C2_ROT_GC": {
  "sh_anual": 0.258,
  "info_mes": 0.006,
  "tot": 3056.2
 },
 "C2_ROTN_ES": {
  "sh_anual": 0.305,
  "info_mes": 0.008,
  "tot": 3878.0
 },
 "C2_ROTN_GC": {
  "sh_anual": 0.224,
  "info_mes": 0.004,
  "tot": 1976.8
 },
 "C2_VBB_ES": {
  "sh_anual": -0.29,
  "info_mes": 0.007,
  "tot": -2905.9
 },
 "C2_VBB_NQ": {
  "sh_anual": 0.266,
  "info_mes": 0.006,
  "tot": 4328.8
 },
 "C2_VBB_YM": {
  "sh_anual": -0.553,
  "info_mes": 0.025,
  "tot": -4354.5
 },
 "C2_VBBN_ES": {
  "sh_anual": 0.692,
  "info_mes": 0.04,
  "tot": 7325.3
 },
 "C2_VBBN_NQ": {
  "sh_anual": 1.131,
  "info_mes": 0.107,
  "tot": 22117.5
 },
 "C2_VBBN_YM": {
  "sh_anual": 0.366,
  "info_mes": 0.011,
  "tot": 2804.1
 },
 "C2_VZN_ES": {
  "sh_anual": -0.004,
  "info_mes": 0.0,
  "tot": -41.0
 },
 "C2_VZN_NQ": {
  "sh_anual": 0.09,
  "info_mes": 0.001,
  "tot": 1617.0
 }
}
```

---

## Parte 2 — `Data Highs & Lows` (`08:30 ET` Macro y `14:00 ET` FOMC, `DESC A5`, `NQ` y `ES`)

| Símbolo | Estrategia | `N` | `ops/m` | Sharpe neto | `PF` | `R_medio` | `% años +` | `Sh Long (N)` | `Sh Short (N)` |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| `ES` | `DHL_830_BO_OCO_shock2x_from835` | 638 | 4.43 | **-0.031** | 0.98 | -0.2041 | 33.3% | 0.27 (348) | -0.60 (290) |
| `ES` | `DHL_830_BO_OCO_shock2x_from930` | 632 | 4.39 | **-0.088** | 0.95 | -0.1214 | 38.1% | 0.13 (333) | -0.41 (299) |
| `ES` | `FOMC_1400_SWEEP_M5` | 75 | 0.52 | **-0.193** | 0.79 | -0.3988 | 38.1% | -0.28 (34) | 0.03 (41) |
| `ES` | `FOMC_1400_BO_OCO` | 105 | 0.73 | **-0.237** | 0.74 | -0.3452 | 47.6% | -0.52 (53) | 0.01 (52) |
| `ES` | `DHL_830_IMP_CONT_shock2x` | 361 | 2.51 | **-0.394** | 0.81 | -0.2836 | 28.6% | -0.37 (211) | -0.15 (150) |
| `ES` | `DHL_830_BO_OCO_shock3x_from835` | 315 | 2.19 | **-0.444** | 0.78 | -0.2503 | 33.3% | 0.09 (172) | -0.76 (143) |
| `ES` | `DHL_830_IMP_FADE_shock2x` | 361 | 2.51 | **-0.470** | 0.78 | -0.2247 | 28.6% | 0.04 (150) | -0.70 (211) |
| `ES` | `DHL_830_IMP_FADE_shock3x` | 186 | 1.29 | **-0.487** | 0.74 | -0.1645 | 33.3% | -0.02 (76) | -0.68 (110) |
| `ES` | `DHL_830_SWEEP_M5_shock2x` | 594 | 4.12 | **-0.548** | 0.79 | -0.2143 | 23.8% | -0.26 (265) | -0.67 (329) |
| `ES` | `DHL_830_BO_OCO_all_from835` | 2818 | 19.57 | **-0.687** | 0.81 | -0.6031 | 9.5% | -0.16 (1401) | -1.03 (1417) |
| `ES` | `DHL_830_SWEEP_M5_all` | 2301 | 15.98 | **-2.088** | 0.60 | -0.4424 | 4.8% | -1.14 (1150) | -1.90 (1151) |
| `NQ` | `FOMC_1400_SWEEP_M5` | 78 | 0.54 | **0.411** | 1.72 | -0.1903 | 42.9% | 0.34 (29) | 0.24 (49) |
| `NQ` | `DHL_830_BO_OCO_shock2x_from930` | 612 | 4.25 | **0.035** | 1.02 | -0.0756 | 42.9% | 0.24 (305) | -0.34 (307) |
| `NQ` | `DHL_830_IMP_FADE_shock3x` | 188 | 1.31 | **-0.031** | 0.98 | -0.0037 | 47.6% | -0.06 (78) | 0.01 (110) |
| `NQ` | `DHL_830_IMP_FADE_shock2x` | 357 | 2.48 | **-0.074** | 0.95 | -0.2468 | 42.9% | -0.09 (150) | -0.02 (207) |
| `NQ` | `DHL_830_IMP_CONT_shock2x` | 357 | 2.48 | **-0.138** | 0.91 | -0.1168 | 28.6% | -0.19 (207) | 0.02 (150) |
| `NQ` | `DHL_830_BO_OCO_all_from835` | 2874 | 19.96 | **-0.220** | 0.94 | -0.4453 | 14.3% | 0.08 (1423) | -0.41 (1451) |
| `NQ` | `FOMC_1400_BO_OCO` | 105 | 0.73 | **-0.257** | 0.70 | -0.3843 | 47.6% | -0.59 (60) | 0.02 (45) |
| `NQ` | `DHL_830_SWEEP_M5_shock2x` | 568 | 3.94 | **-0.335** | 0.85 | -0.2321 | 33.3% | -0.04 (281) | -0.58 (287) |
| `NQ` | `DHL_830_BO_OCO_shock3x_from835` | 302 | 2.10 | **-0.372** | 0.77 | -0.1831 | 23.8% | -0.07 (162) | -0.46 (140) |
| `NQ` | `DHL_830_BO_OCO_shock2x_from835` | 617 | 4.28 | **-0.395** | 0.82 | -0.2086 | 28.6% | -0.02 (314) | -0.55 (303) |
| `NQ` | `DHL_830_SWEEP_M5_all` | 2220 | 15.42 | **-0.945** | 0.75 | -0.4278 | 9.5% | -0.43 (1135) | -1.02 (1085) |