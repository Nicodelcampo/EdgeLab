# CRIPTO_BUILDER_V3: Cripto v3 (`1D + 4H + AroonOsc + -NATR20 + Signal Netting`) (resultado, 2026-12-06)

Estado: RESULTADO — EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`3` pruebas BH `q <= 0,10`, veredicto **`CONFIRMA`**, corrida `159.4s`). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS.**

## 1. Perps PIT `DESC+REP` (`51m`, `binance_taker`, `$10k`): `V3` vs Baseline `V2`

| Modelo | Sh `DESC` | Sh `REP` | Sh `DESC+REP` (`t`) | `q_BH` | `MDD USD` (`Intra`) | `Turn/m` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`V3_1D_AROON_NATR_NET`** | `1.45` | `2.75` | **`1.63` (`3.37`)** | `0.0012` | `-2451.0` (`-3076.2`) | `1.97x` |
| **`V3_1D_AROON_ONLY_NET`** | `1.47` | `2.24` | **`1.57` (`3.24`)** | `-` | `-3815.0` (`-4029.8`) | `2.23x` |
| **`V2_1D_BASE`** | `1.46` | `1.8` | **`1.51` (`3.11`)** | `-` | `-3132.0` (`-4112.1`) | `2.41x` |
| **`V3_4H_AROON_SQZ_NET`** | `0.98` | `0.67` | **`0.92` (`1.9`)** | `0.0284` | `-2866.0` (`-4396.7`) | `6.74x` |
| **`V2_4H_SQZ_BASE`** | `1.26` | `0.9` | **`1.19` (`2.46`)** | `-` | `-2775.0` (`-3205.3`) | `6.69x` |
| **`V3_COMBO_1D_4H`** | `1.44` | `1.73` | **`1.49` (`3.08`)** | `0.0015` | `-2121.0` (`-4396.7`) | `-` |
| **`V2_COMBO_1D_4H`** | `1.63` | `1.55` | **`1.62` (`3.34`)** | `-` | `-2384.0` (`-4112.1`) | `-` |

- **Ahorro `Signal Netting`:** `1D` `2.42x → 1.97x/m`; `4H` `7.43x → 6.74x/m`.

## 2. Perfiles de Ejecución (`Re-Peg 60m` / `40 bps`) y Capacidad `V3_COMBO_1D_4H` vs `V2_COMBO`

| Perfil (`$10k`) | `V3_COMBO` Sh DR (`t`) | `V2_COMBO` Sh DR (`t`) | `V3_1D` Costo `bps RT` | `V3_4H` Costo `bps RT` |
| :--- | :---: | :---: | :---: | :---: |
| `binance_taker` | **`1.49` (`3.08`)** | `1.62` (`3.34`) | `13.55` | `13.46` |
| `binance_bnb_po_60m` | **`1.0` (`2.07`)** | `1.2` (`2.48`) | `33.95` | `34.94` |
| `lighter_po_60m` | **`0.95` (`1.95`)** | `1.15` (`2.38`) | `36.35` | `37.46` |
| `stress_40bps` | **`0.98` (`2.03`)** | `1.19` (`2.45`) | `35.97` | `35.8` |

## 3. Muestra Externa Virgen Binance Spot `2018-05 → 2020-12` (`32m`, sin re-optimizar)

| Modelo (`Spot 2018–2020`) | `L/S 32m (20 bps)` (`t`) | `L/S 40 bps` | `L_only exceso` | `Post-Margen 17m` |
| :--- | :---: | :---: | :---: | :---: |
| **`V3_1D_PRE2021`** | **`1.45` (`2.37`)** | `1.25` | `1.7` | `1.39` |
| **`V3_4H_PRE2021`** | **`2.71` (`4.43`)** | `1.88` | `2.22` | `3.7` |
| **`V3_COMBO_1D_4H_PRE2021`** | **`2.32` (`3.79`)** | `1.76` | `2.26` | `2.59` |
| **`V2_COMBO_1D_4H_PRE2021`** | **`2.28` (`3.72`)** | `-` | `-` | `2.63` |

**Aporte al referente:** evalúa la evolución `CRIPTO_BUILDER_V3` (`CM4 + XSMOM + AroonOsc + -NATR20`) con `Signal Netting` en `1D+4H` tanto en perps `2021–2026` como en Spot virgen `2018–2020` (`veredicto=CONFIRMA`).
