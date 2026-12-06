# CRIPTO_COMBO_HOLDOUT_A5: Confirmación Única `HOLDOUT A5` + `32m` Pre-2021 (`50m` limpios, resultado, 2026-12-05)

Estado: RESULTADO — EF4 lectura única registrada en `HOLDOUT_VENTANAS.jsonl` (`potencia K27 = 0,967`), veredicto **`CONFIRMA`**. **`TERMINAL >= 2026-10-01` SELLADO.**

- Cartera congelada: `50% 1D V2_ENS_FAMILIA_NET` (`{'F2_CM4_EFF_CNT14_S5': 0.501, 'F3_XSMOM_CNT14_S10': 0.499}`) + `50% 4H H4_ENS_SQUEEZE_CTRL` (`{'H4_CM4_42b_S12': 0.4789, 'H4_XSMOM_CNT_42b_S12': 0.5211}`).
- **Muestra externa combinada (`50m` limpios = `32m` Spot `2018–2020` + `18m` `HOLDOUT A5` `2021–2026`):** `z_Stouffer = 4.056`, **`p = 2.5e-05`** (`t_pre32 = 3.72`, `t_HO18 = 1.8`, retención `HO/DR = 90.7%`).

## 1. Desempeño del Combo `50/50` (`DESC+REP 51m`, `HOLDOUT A5 18m` y `Completo 69m`)

| Perfil de ejecución | `DESC+REP 51m Sh / t` | **`HOLDOUT A5 18m Sh / t (p)`** | `Completo 69m Sh / t` | `1D HO Sh` | `4H HO Sh` | `bps 1D / 4H` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`binance_taker`** | `1.62 / 3.34` | **`1.47 / 1.8 (0.0362)`** | `1.59 / 3.81` | `1.44` | `1.26` | `13.55 / 13.47` |
| **`binance_bnb_postonly`** | `1.72 / 3.54` | **`1.58 / 1.93 (0.0268)`** | `1.69 / 4.05` | `1.51` | `1.4` | `7.28 / 8.77` |
| **`lighter_postonly`** | `1.74 / 3.59` | **`1.61 / 1.97 (0.0245)`** | `1.72 / 4.12` | `1.52` | `1.44` | `5.67 / 7.37` |
| **`stress_40bps`** | `1.19 / 2.45` | **`1.0 / 1.22 (0.1105)`** | `1.15 / 2.75` | `1.21` | `0.61` | `35.98 / 35.82` |

## 2. Resumen de los `50` meses totalmente limpios (`2018–2020` Spot + `HOLDOUT A5` `2021–2026`)

| Tramo limpio | Meses | `USD / mes` (`$10k`) | `Sharpe` | `t` | `p 1-cola` | `% meses +` | `MDD ($)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Pre-2021 Spot `2018-05..2020-12`** | `32` | `$424.5` | `2.28` | `3.72` | `0.0001` | `78.0%` | `$-2112.0` |
| **`HOLDOUT A5` Perp PIT (`binance_taker`)** | `18` | `$333.7` | `1.47` | `1.8` | `0.0362` | `61.0%` | `$-1653.0` |
| **Combinado Stouffer (`50m`)** | `50` | — | — | `z=4.056` | **`2.5e-05`** | — | — |

Diagnóstico de grilla: cero grilla (`1` cartera congelada sin tocar parámetros).
Episodios: `HOLDOUT A5` (`18m` 2021–2026-09) leído una sola vez tras apertura oficial K27; `TERMINAL >= 2026-10-01` intacto.

**Aporte al referente:** somete a la cartera cripto `50% 1D + 50% 4H` a su confirmación definitiva EF4 (`50m` externos limpios, `potencia = 0,967`) manteniendo sellado el holdout terminal.
