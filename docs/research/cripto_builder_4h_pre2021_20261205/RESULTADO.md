# CRIPTO_BUILDER_4H_PRE2021: Pre-Muestra `4H` (`2018–2020`) + Control *Short-Squeeze* (resultado, 2026-12-05)

Estado: RESULTADO — EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`1` prueba congelada en `TRIAL_REGISTRY_GLOBAL.jsonl`, veredicto **`CONFIRMA`**). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` intactos.**

- Spot `4H` `2018–2020`: `89` pares × `6222` barras (`2018-05-01 → 2020-12-31`, corrida `106.3s`).
- Pesos congelados desde `DESC 2021–2026`: `{'H4_CM4_42b_S12': 0.4789, 'H4_XSMOM_CNT_42b_S12': 0.5211}`.

## 1. Control Causal *Short-Squeeze* en `4H` `2021–2026 DESC+REP` (`$10k`)

| Variante `4H` | Perfil | Rot/m | `DESC Sh` | `REP Sh` | `DR Sh / t` | `MaxSqueeze` | `MDD intra` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`H4_ENS_SIN_CONTROL`** | `binance_taker` | `6.74x` | `1.42` | `0.82` | **`1.3 / 2.68`** | `$-3821.3` | `$-4880.1` |
| **`H4_ENS_SIN_CONTROL`** | `binance_bnb_postonly` | `6.74x` | `1.52` | `0.9` | **`1.4 / 2.88`** | `$-3821.3` | `$-4880.1` |
| **`H4_ENS_SIN_CONTROL`** | `lighter_postonly` | `6.74x` | `1.55` | `0.93` | **`1.42 / 2.94`** | `$-3821.3` | `$-4880.1` |
| **`H4_ENS_SQUEEZE_CTRL`** | `binance_taker` | `6.69x` | `1.26` | `0.9` | **`1.19 / 2.46`** | `$-1856.6` | `$-3205.3` |
| **`H4_ENS_SQUEEZE_CTRL`** | `binance_bnb_postonly` | `6.69x` | `1.38` | `0.98` | **`1.31 / 2.69`** | `$-1856.6` | `$-3046.4` |
| **`H4_ENS_SQUEEZE_CTRL`** | `lighter_postonly` | `6.69x` | `1.42` | `1.01` | **`1.34 / 2.76`** | `$-1856.6` | `$-3025.2` |

## 2. Validación Externa Spot `4H` `2018-05 → 2020-12` (`20 bps RT`, cero re-optimización)

| Regla `4H` | Rot/m | `L/S 32m Sh / t (p)` | `40 bps Sh` | `L_only exceso 32m` | `Post-Margen 17m` | `MaxSqueeze` | `top5 D` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`H4_ENS_FAMILIA_NET`** | `6.06x` | **`2.81 / 4.59 (0.0)`** | `2.15` | `2.2 / 3.59` | `3.89 / 4.63` | `$-1059.5` | `0.225` |
| **`H4_ENS_SQUEEZE_CTRL`** | `5.97x` | **`2.96 / 4.83 (0.0)`** | `2.22` | `2.2 / 3.59` | `3.84 / 4.57` | `$-1059.5` | `0.199` |
| **`H4_CM4_42b_S12`** | `6.13x` | **`2.81 / 4.6 (0.0)`** | `2.13` | `2.36 / 3.85` | `3.9 / 4.65` | `$-940.2` | `0.234` |
| **`H4_XSMOM_CNT_42b_S12`** | `6.05x` | **`2.76 / 4.51 (0.0)`** | `2.13` | `2.03 / 3.32` | `3.86 / 4.59` | `$-1169.2` | `0.218` |

Diagnóstico de grilla: cero grilla (`1` regla congelada `4H` evaluada en Spot `2018–2020`).
Episodios: auditoría completa `32m`, pata compradora `32m` y sub-tramo con margen `17m`; `HOLDOUT A5` (`18m`) intacto.

**Aporte al referente:** decide con datos externos si `4H` merece entrar junto a `1D` al `HOLDOUT A5` y mide la reducción efectiva del riesgo de *short-squeeze*.
