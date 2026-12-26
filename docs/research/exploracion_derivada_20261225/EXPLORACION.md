# Segunda Exploración Derivada — Multiactivo (`14` Futuros) y Lógica Híbrida

Estado: EXPLORACION — strictly `DESC` (`< 2026-10-01`). `REP` y `HOLDOUT` sellados. Derivada directamente de los hallazgos de `docs/research/ruptura_previa_mejora_20261225/EXPLORACION.md`: (1) `delay +5m` con `vela=5` y `VWAP RTH` elimina el whip de `09:31` y reduce la caída por latencia; (2) el piso de fricción `<= 0,06 R` rescata `2011–2019`; (3) el consenso `3/3` de contextos casi duplica la ganancia sin decaer `+1m`.

## 1. Transferencia multiactivo (`14` futuros reales, `DESC`, `K33` declarado en `CL, NG, SI, HG, ZB, ZN, EMD`)
| Mercado | Apertura / Cierre NY | `K33` | `Cont ALL` Neto (`t_m`) | `Cont ALL` R/mes | `Cont 2020+` Neto (`t_m`) | `Fade ALL` Neto (`t_m`) | `Solo Frescas` Neto (`t_m`) |
| :--- | :---: | :---: | :---: | ---: | :---: | :---: | :---: |
| `NQ` | 09:35–15:55 | med. | +0.088 (+2.94) | +0.64 | +0.256 (+3.35) | -0.048 (-2.51) | +0.099 (+1.80) |
| `ES` | 09:35–15:55 | med. | -0.018 (-0.90) | -0.13 | +0.001 (+0.01) | -0.057 (-4.34) | -0.029 (-0.79) |
| `YM` | 09:35–15:55 | med. | -0.029 (-1.36) | -0.21 | -0.001 (-0.01) | -0.055 (-3.03) | -0.056 (-1.49) |
| `RTY` | 09:35–15:55 | med. | +0.050 (+0.91) | +0.34 | +0.037 (+0.52) | -0.115 (-2.93) | +0.018 (+0.21) |
| `EMD` | 09:35–15:55 | est. | -0.000 (-0.01) | -0.00 | +0.012 (+0.16) | -0.122 (-6.04) | -0.021 (-0.36) |
| `GC` | 08:25–16:30 | med. | -0.054 (-3.05) | -0.39 | -0.023 (-0.58) | -0.051 (-3.25) | -0.022 (-0.64) |
| `CL` | 09:05–16:30 | est. | -0.033 (-1.39) | -0.25 | +0.006 (+0.10) | -0.043 (-2.24) | -0.022 (-0.49) |
| `NG` | 09:05–16:30 | est. | -0.030 (-1.30) | -0.24 | +0.009 (+0.17) | -0.054 (-3.44) | -0.023 (-0.71) |
| `SI` | 08:25–16:30 | est. | -0.046 (-3.55) | -0.33 | -0.061 (-2.24) | -0.056 (-5.04) | -0.038 (-2.11) |
| `HG` | 08:25–16:30 | est. | -0.077 (-5.91) | -0.56 | -0.089 (-3.55) | -0.042 (-3.40) | -0.071 (-3.28) |
| `6E` | 03:05–16:30 | med. | -0.057 (-3.65) | -0.42 | -0.054 (-1.80) | -0.051 (-4.29) | +0.006 (+0.16) |
| `6B` | 03:05–16:30 | med. | -0.066 (-5.69) | -0.49 | -0.065 (-4.44) | -0.066 (-6.55) | -0.053 (-2.49) |
| `ZB` | 08:25–15:00 | est. | -0.056 (-7.87) | -0.43 | -0.052 (-4.20) | -0.045 (-6.57) | -0.045 (-3.40) |
| `ZN` | 08:25–15:00 | est. | -0.061 (-8.44) | -0.48 | -0.070 (-5.68) | -0.049 (-5.90) | -0.049 (-5.02) |

## 2. Lógica derivada e híbrida (`NQ, ES, RTY`, `DESC`, `ALL 2008–2026`)
| Variante | `ALL` ops/mes | `ALL` Neto R | `ALL` R/mes (`t_m`) | `Sh` | `MaxDD` | `2020+` R/mes (`t_m`) | Corr `ORB_NQ` | Banda V3 (`peso`) | `LECTURA-A1` |
| :--- | ---: | ---: | :---: | ---: | ---: | :---: | ---: | :---: | :---: |
| `H0_NQ_delay0935_s020` | 7.2 | +0.088 | **+0.64 (+2.94)** | +0.89 | -15.3 | +1.77 (+3.35) | +0.37 | `C3` (0.25) | `TRIAJE` |
| `H1_NQ_delay0935_Conv2x` | 7.2 | +0.123 | **+0.89 (+3.11)** | +0.95 | -15.2 | +2.28 (+3.21) | +0.37 | `C3` (0.25) | `TRIAJE` |
| `H1b_NQ_delay0935_esp1_Conv2x` | 7.2 | +0.102 | **+0.74 (+2.63)** | +0.80 | -18.7 | +1.94 (+2.74) | +0.37 | `C4` (0.00) | `TRIAJE` |
| `H2_NQ_solo_frescas_v2` | 6.8 | -0.003 | **-0.02 (-0.11)** | -0.03 | -17.5 | +0.12 (+0.25) | +0.38 | `C4` (0.00) | `TRIAJE` |
| `H3a_NQ_delay0932_s020` | 7.2 | +0.084 | **+0.60 (+2.99)** | +0.91 | -14.4 | +1.60 (+3.46) | +0.39 | `C4` (0.00) | `TRIAJE` |
| `H3b_NQ_delay0940_s020` | 7.2 | +0.057 | **+0.41 (+2.06)** | +0.63 | -15.1 | +1.39 (+2.83) | +0.35 | `C4` (0.00) | `TRIAJE` |
| `H4_NQ_midday_1030_s025` | 6.0 | +0.032 | **+0.19 (+1.28)** | +0.39 | -15.8 | +0.28 (+0.87) | +0.56 | `C4` (0.00) | `TRIAJE` |
| `H5_CANASTA_NQ_ES_RTY` | 17.9 | +0.057 | **+1.02 (+2.27)** | +0.69 | -28.7 | +2.90 (+2.55) | +0.37 | `C4` (0.00) | `TRIAJE` |

## 3. Gobernanza (K55/K56, v7, LECTURA-A1)
- Diagnóstico de grilla: no aplica — exploración dirigida derivada sobre 14 mercados nativos y 8 variantes híbridas pre-definidas desde Phase 3.
- **`H1_NQ_delay0935_Conv2x`:** Frecuencia: 7.25 ops/mes, +0.889 R/mes (+0.123 R/op), t mensual 3.11, 55 % de meses positivos, 130 meses
- **`H1_NQ_delay0935_Conv2x`:** Episodios: media +0.123 (n 943); sin los 3 peores meses +0.146; sin los 3 mejores +0.078; peores {'202310': -7.36, '202508': -5.92, '202008': -4.86}; mejores {'202305': 12.91, '202205': 14.84, '202407': 15.77}.
- **`H5_CANASTA_NQ_ES_RTY`:** Frecuencia: 17.87 ops/mes, +1.021 R/mes (+0.057 R/op), t mensual 2.27, 50 % de meses positivos, 130 meses
- **`H5_CANASTA_NQ_ES_RTY`:** Episodios: media +0.057 (n 2323); sin los 3 peores meses +0.070; sin los 3 mejores +0.030; peores {'202310': -9.41, '202207': -8.97, '202003': -7.4}; mejores {'202305': 14.3, '202407': 19.86, '202205': 30.88}.
- Lectura en dos preguntas: Pregunta 1 = `TRIAJE` (`DESC` exploratorio; no gasta `REP` ni `HOLDOUT`). Pregunta 2 = contraste contra `ORB_NQ` y dirección `Cont` vs `Fade` por clase.
