# CRIPTO_BUILDER_FLUJO_V2: Builder v2 + Simulador Realista K28 (resultado, 2026-12-05)

Estado: RESULTADO — EF2 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH en `TRIAL_REGISTRY_GLOBAL.jsonl`, veredicto **`CONFIRMA`**). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS (`NaN`).**

- Universo cargado: `226` perpetuos PIT OHLVC + `226` con flujo (`27.2s`).
- **`p_placebo_wf` (`20` semillas WF por familias):** `0.0952` (mediana placebo DR Sharpe `0.0`).
- **Pesos congelados `V2_ENS_FAMILIA_NET` en `DESC`:** `{'F2_CM4_EFF_CNT14_S5': 0.501, 'F3_XSMOM_CNT14_S10': 0.499}`.

## 1. Pruebas primarias (`binance_taker`, BH `2` pruebas) + Ahorro de Signal Netting

| Proceso (`binance_taker`) | Rot net vs sin-net | `bps RT` | `DESC Sh/t` | `REP Sh/t` | `DR Sh/t` | `Sin-Net Sh` | `p` / `q_BH` | `MDD intra` / `MaxSqueeze` | `top5 D` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`V2_WF_FAMILIA_NET`** | `0.92x` vs `2.79x` | `13.42` | `1.11 / 1.66` | `2.01 / 1.83` | **`1.25 / 2.2`** | `1.3` | `0.0138 / 0.0138` | `$-3663.7` / `$-914.0` | `0.884` |
| **`V2_ENS_FAMILIA_NET`** | `2.41x` vs `2.48x` | `13.55` | `1.46 / 2.64` | `1.8 / 1.8` | **`1.51 / 3.11`** | `1.51` | `0.0009 / 0.0018` | `$-4112.1` / `$-1562.6` | `0.377` |

## 2. Simulación realista por Venue (`Post-Only` atraviesa + fallback TWAP vs `Taker`)

| Estrategia ($10k) | `binance_taker` (Sh / bps) | `binance_bnb_po` (Sh / %fill / bps) | `hyperliquid_po` (Sh / %fill / bps) | `lighter_po` (Sh / %fill / bps) | `stress_40bps` (Sh / bps) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`V2_WF_FAMILIA_NET`** | `1.25` / `13.42` | `1.3` / `98.7%` / `6.88` | `1.3` / `98.7%` / `6.93` | `1.31` / `98.7%` / `5.21` | `1.09` / `35.76` |
| **`V2_ENS_FAMILIA_NET`** | `1.51` / `13.55` | `1.56` / `98.5%` / `7.28` | `1.56` / `98.5%` / `7.33` | `1.57` / `98.5%` / `5.67` | `1.32` / `35.98` |
| **`F2_CM4_EFF_CNT14_S5`** | `1.45` / `13.59` | `1.51` / `98.5%` / `7.4` | `1.51` / `98.5%` / `7.45` | `1.52` / `98.5%` / `5.82` | `1.22` / `36.06` |
| **`F1_OFI_Z21_S5`** | `0.95` / `13.75` | `0.98` / `98.4%` / `7.38` | `0.98` / `98.4%` / `7.45` | `0.99` / `98.4%` / `5.8` | `0.83` / `36.33` |
| **`F3_XSMOM_21_S5`** | `1.07` / `13.66` | `1.11` / `98.4%` / `7.28` | `1.11` / `98.4%` / `7.34` | `1.12` / `98.4%` / `5.68` | `0.91` / `36.17` |

## 3. Curva de Capacidad en Capital (`Sharpe DR / bps RT` según tamaño de cuenta)

| Estrategia | `$10k` (Taker / BNB PO) | `$100k` (Taker / BNB PO) | `$500k` (Taker / BNB PO) | `$2M` (Taker / BNB PO) |
| :--- | :---: | :---: | :---: | :---: |
| **`V2_WF_FAMILIA_NET`** | `1.25` (13.42b) / `1.3` (6.88b) | `1.25` (13.8b) / `1.3` (7.08b) | `1.25` (14.47b) / `1.3` (7.45b) | `1.24` (15.67b) / `1.29` (8.09b) |
| **`V2_ENS_FAMILIA_NET`** | `1.51` (13.55b) / `1.56` (7.28b) | `1.51` (13.91b) / `1.56` (7.47b) | `1.5` (14.56b) / `1.56` (7.82b) | `1.49` (15.7b) / `1.55` (8.42b) |
| **`F2_CM4_EFF_CNT14_S5`** | `1.45` (13.59b) / `1.51` (7.4b) | `1.44` (14.05b) / `1.5` (7.64b) | `1.44` (14.87b) / `1.5` (8.08b) | `1.42` (16.29b) / `1.49` (8.82b) |
| **`F1_OFI_Z21_S5`** | `0.95` (13.75b) / `0.98` (7.38b) | `0.95` (14.27b) / `0.98` (7.65b) | `0.94` (15.2b) / `0.98` (8.15b) | `0.93` (16.86b) / `0.97` (9.01b) |
| **`F3_XSMOM_21_S5`** | `1.07` (13.66b) / `1.11` (7.28b) | `1.07` (14.11b) / `1.11` (7.51b) | `1.06` (14.92b) / `1.11` (7.94b) | `1.05` (16.38b) / `1.1` (8.7b) |

## 4. Catálogo limpio de 12 candidatos v2 (`binance_taker`, `$10k`)

| Familia | Candidato | Rot/m | `DESC Sh` | `REP Sh` | `DR Sh / t` | `MDD intra` | `corr CM4` | `top5 D` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `OFI_TAKER` | `F1_OFI_Z21_S5` | `1.62x` | `0.99` | `0.79` | `0.95 / 1.96` | `$-6263.9` | `0.438` | `0.687` |
| `OFI_TAKER` | `F1_OFI_PERSIST14_S10` | `1.44x` | `0.97` | `0.85` | `0.94 / 1.95` | `$-6086.8` | `0.453` | `0.704` |
| `OFI_TAKER` | `F1_OFI_WHALE14_S5` | `1.84x` | `0.24` | `-0.27` | `0.11 / 0.22` | `$-9604.2` | `0.34` | `2.458` |
| `OFI_TAKER` | `F1_OFI_SIGNEDVOL14_S10` | `1.34x` | `0.51` | `1.81` | `0.82 / 1.69` | `$-4912.3` | `0.286` | `1.342` |
| `EFF_ACTIVITY` | `F2_CM4_EFF_CNT14_S5` | `2.96x` | `1.46` | `1.41` | `1.45 / 2.99` | `$-4594.6` | `1.0` | `0.375` |
| `EFF_ACTIVITY` | `F2_EFF_SIGNEDVOL14_S5` | `2.53x` | `1.08` | `2.49` | `1.29 / 2.65` | `$-5997.0` | `0.75` | `0.497` |
| `EFF_ACTIVITY` | `F2_EFF_SIGNEDVOL14_S10` | `1.74x` | `1.01` | `2.62` | `1.26 / 2.6` | `$-6852.6` | `0.654` | `0.589` |
| `EFF_ACTIVITY` | `F2_EFF_OFIACCEL14_S5` | `3.73x` | `1.02` | `2.1` | `1.14 / 2.36` | `$-3974.9` | `0.841` | `0.472` |
| `XSMOM_FLOW` | `F3_XSMOM_21_S5` | `2.48x` | `0.88` | `2.04` | `1.07 / 2.2` | `$-7870.2` | `0.721` | `0.489` |
| `XSMOM_FLOW` | `F3_XSMOM_OFI21_S5` | `2.07x` | `1.14` | `0.99` | `1.11 / 2.3` | `$-6700.6` | `0.676` | `0.452` |
| `XSMOM_FLOW` | `F3_XSMOM_CNT14_S10` | `2.0x` | `1.38` | `2.14` | `1.47 / 3.04` | `$-4367.1` | `0.882` | `0.385` |
| `XSMOM_FLOW` | `F3_IMPACT_OFI14_S10` | `1.74x` | `0.9` | `1.17` | `0.97 / 2.0` | `$-6758.9` | `0.73` | `0.683` |

Diagnóstico de grilla: `12` candidatos limpios agrupados en `3` familias económicas (`OFI_TAKER`, `EFF_ACTIVITY`, `XSMOM_FLOW`), `2` pruebas primarias BH con Signal Netting en simulador K28 y `20` placebos.
Episodios: evaluado estrictamente en `DESC` (`39m`) + `REP` (`12m`); `HOLDOUT A5` (`18m`) sellado en `NaN`.

**Aporte al referente:** integra por primera vez un Simulador Cripto K28 realista (spread ADV20, impacto `sqrt`, fills `Post-Only` conservadores, riesgo `H/L`) con un Builder v2 libre de inversión de signo y con Signal Netting real.
