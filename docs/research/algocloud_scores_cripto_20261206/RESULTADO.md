# ALGOCLOUD_SCORES_CRIPTO: 6 Arquetipos Ortogonales `AlgoCloud SCORES` en Cripto PIT 1D (resultado, 2026-12-06)

Estado: RESULTADO — EF2 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`6` pruebas BH `q <= 0,10`, veredicto **`CONFIRMA`**, corrida `7.6s`). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS.**

- Referencia `V2_ENS_FAMILIA_NET` (`binance_taker`, `$10k`, `DESC+REP 51m`): Sharpe **`1.51`**, `t = 3.11`, `MDD = -3132.0 USD`.

## 1. Resultados Netos en Simulador K28 (`binance_taker`, `DESC+REP 51m`)

| Score AlgoCloud | Sh `DESC` | Sh `REP` | Sh `DESC+REP` (`t`) | `q_BH` | Turn/m | Corr `1D V2` (`M`) | Corr `4H` | Sh `75%V2+25%S` (Δ vs V2) | Pasa? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`AC_S1_ATR_NORM_MOM20`** | `0.99` | `1.64` | **`1.09` (`2.24`)** | `0.0266` | `2.65x` | `0.84` (`0.801`) | `0.449` | `1.44` (`-0.070`) | `NO` |
| **`AC_S2_PRICE_POS20`** | `0.95` | `1.67` | **`1.08` (`2.22`)** | `0.0266` | `3.07x` | `0.736` (`0.722`) | `0.602` | `1.48` (`-0.030`) | `NO` |
| **`AC_S3_AROON_OSC25`** | `1.09` | `1.78` | **`1.22` (`2.52`)** | `0.0266` | `3.01x` | `0.711` (`0.638`) | `0.33` | `1.54` (`+0.030`) | `SI` |
| **`AC_S4_MFI14`** | `1.11` | `0.39` | **`0.97` (`2.0`)** | `0.0343` | `3.0x` | `0.79` (`0.808`) | `0.477` | `1.42` (`-0.090`) | `NO` |
| **`AC_S5_NEG_NATR20`** | `-0.39` | `1.17` | **`0.04` (`0.09`)** | `0.5576` | `1.23x` | `-0.195` (`-0.21`) | `0.078` | `1.54` (`+0.030`) | `NO` |
| **`AC_S6_NEG_RSI2`** | `-1.11` | `-0.41` | **`-0.98` (`-2.02`)** | `0.9785` | `4.39x` | `-0.442` (`-0.549`) | `-0.779` | `1.39` (`-0.120`) | `NO` |

**Aporte al referente:** evalúa de un solo tiro los `6` arquetipos ortogonales extraídos de los `22` bloques `SCORES` de `AlgoCloud` sobre el universo PIT Cripto `1D` en el simulador realista K28 (`veredicto=CONFIRMA`).
