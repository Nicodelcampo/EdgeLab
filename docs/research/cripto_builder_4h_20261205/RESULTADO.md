# CRIPTO_BUILDER_FLUJO_4H: Builder Cripto 4H PIT + Re-Peg Dinámico 15m (resultado, 2026-12-05)

Estado: RESULTADO — EF2 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH en `TRIAL_REGISTRY_GLOBAL.jsonl`, veredicto **`CONFIRMA`**). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS (`NaN`).**

- Universo `4H` PIT: `221` perpetuos × `13146` barras (`61.8s`).
- **`p_placebo_wf` (`20` semillas WF 4H):** `0.0952` (mediana placebo DR Sharpe `-0.05`).
- **Pesos congelados `H4_ENS_FAMILIA_NET` en `DESC`:** `{'H4_CM4_42b_S12': 0.4789, 'H4_XSMOM_CNT_42b_S12': 0.5211}`.

## 1. Pruebas primarias `4H` (`binance_taker`, BH `2` pruebas) y diversificación vs `1D`

| Proceso (`4H`, `binance_taker`) | Rot/m | `bps RT` | `DESC Sh/t` | `REP Sh/t` | `DR Sh/t` | `q_BH` | `corr 1D V2_ENS` | `50% 1D + 50% 4H DR` | `top5 D` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`H4_WF_FAMILIA_NET`** | `3.75x` | `13.42` | `0.97 / 1.46` | `0.14 / 0.13` | **`0.79 / 1.39`** | `0.0825` | `0.655` | `1.36 / 2.38` | `0.648` |
| **`H4_ENS_FAMILIA_NET`** | `6.74x` | `13.49` | `1.42 / 2.56` | `0.82 / 0.82` | **`1.3 / 2.68`** | `0.0074` | `0.401` | `1.67 / 3.44` | `0.332` |

## 2. Sensibilidad por Venue en `4H` (`$10k`)

| Proceso `4H` | `binance_taker` (Sh / bps) | `binance_bnb_po` (Sh / bps) | `lighter_po` (Sh / bps) | `stress_40bps` (Sh / bps) |
| :--- | :---: | :---: | :---: | :---: |
| **`H4_WF_FAMILIA_NET`** | `0.79` / `13.42` | `0.91` / `8.71` | `0.95` / `7.29` | `0.22` / `35.74` |
| **`H4_ENS_FAMILIA_NET`** | `1.3` / `13.49` | `1.4` / `8.79` | `1.42` / `7.39` | `0.85` / `35.86` |

## 3. Catálogo de 8 candidatos `4H` (`binance_taker`, `$10k`)

| Familia | Candidato `4H` | Rot/m | `DESC Sh` | `REP Sh` | `DR Sh / t` | `MDD intra` | `corr 1D` | `top5 D` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `H4_EFF_ACTIVITY` | `H4_CM4_24b_S6` | `12.57x` | `1.15` | `1.2` | `1.14 / 2.35` | `$-6145.9` | `0.18` | `0.444` |
| `H4_EFF_ACTIVITY` | `H4_CM4_42b_S12` | `6.81x` | `1.38` | `0.87` | `1.28 / 2.63` | `$-4898.3` | `0.343` | `0.367` |
| `H4_EFF_ACTIVITY` | `H4_EFF_SIGNEDVOL_24b_S6` | `11.09x` | `0.84` | `1.2` | `0.93 / 1.91` | `$-5451.7` | `0.236` | `0.614` |
| `H4_EFF_ACTIVITY` | `H4_EFF_OFIACCEL_24b_S12` | `10.26x` | `0.85` | `-0.4` | `0.65 / 1.35` | `$-6491.3` | `0.2` | `0.764` |
| `H4_XSMOM_OFI` | `H4_XSMOM_CNT_24b_S6` | `12.48x` | `1.04` | `1.08` | `1.05 / 2.16` | `$-7646.4` | `0.391` | `0.441` |
| `H4_XSMOM_OFI` | `H4_XSMOM_CNT_42b_S12` | `6.73x` | `1.43` | `0.76` | `1.3 / 2.67` | `$-4966.6` | `0.454` | `0.303` |
| `H4_XSMOM_OFI` | `H4_OFI_Z_42b_S12` | `4.2x` | `0.2` | `2.05` | `0.45 / 0.93` | `$-6523.9` | `0.34` | `1.946` |
| `H4_XSMOM_OFI` | `H4_XSMOM_OFI_42b_S12` | `5.62x` | `0.72` | `1.46` | `0.85 / 1.75` | `$-4312.3` | `0.528` | `0.599` |

## 4. Auditoría Re-Peg Dinámico `15m` en ventana `60m` (`7965` días-símbolo `DESC+REP`)

| Tope `chase` | `% Fill Maker` | `% Corte Temprano` | `Drift Maker (bps)` | `Sel. Adversa 1h (bps)` | `Chase Fallback (bps)` | `Binance BNB RT (bps)` | `Hyperliquid RT (bps)` | `Lighter RT (bps)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`cap <= 10 bps`** | `88.2%` | `11.8%` | `-4.92` | `0.04` | `44.77` | `14.47` | `14.71` | `11.06` |
| **`cap <= 15 bps`** | `89.2%` | `10.8%` | `-4.78` | `0.11` | `48.45` | `14.25` | `14.46` | `10.87` |
| **`cap <= 25 bps`** | `91.7%` | `8.3%` | `-4.24` | `0.42` | `58.45` | `13.34` | `13.51` | `10.05` |

Diagnóstico de grilla: `8` candidatos `4H` agrupados en `2` familias (`H4_EFF_ACTIVITY`, `H4_XSMOM_OFI`), `2` pruebas primarias BH con `Signal Netting` y `20` placebos.
Episodios: evaluado estrictamente en `DESC` (`39m`) + `REP` (`12m`); `HOLDOUT A5` (`18m`) sellado en `NaN`.

**Aporte al referente:** mide si el flujo en marco `4H` supera su mayor rotación y aporta diversificación frente al ensamble `1D`, junto con la eficacia real del `Re-Peg Dinámico 15m` para acotar el *chase*.
