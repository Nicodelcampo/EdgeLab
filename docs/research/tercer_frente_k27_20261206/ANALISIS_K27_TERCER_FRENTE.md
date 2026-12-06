# TERCER_FRENTE_K27: Preparación K27 (`Macro_MVC` vs `MetaSimu`) y Síntesis Multi-Frente con `Cripto v3` (2026-12-06)

Estado: ANÁLISIS PREVIO K27 (`corrida 1.94s`) — Lectura exclusiva en `DESC+REP` (`0` aperturas nuevas de `HOLDOUT A5`; `HOLDOUT A5` de `Macro_MVC` `63m` y `Cripto v3` `18m` permanecen **SELLADOS**).

## 1. Compuerta de Potencia Previa K27 para el 3.º Frente (sin gastar aperturas inútiles)

| Candidato 3.º Frente | `Sharpe DR` | Ventana HO (`N` m) | Potencia `1,0x` | Potencia `0,7x` | Potencia `0,5x` | Veredicto K27 (`>= 0,80` a `0,5x`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`MVC_Canasta_InvVol`** | **`0.773`** | `63m` (`2006–2026`) | `0.55` | `0.343` | **`0.224`** (`n_req=498`) | `NO_ABRIR_E8 (ir directo a forward/e-proceso)` |
| **`MVC1_CTA_NonEq_MultiHorizon`** | **`0.426`** | `63m` (`2006–2026`) | `0.252` | `0.168` | **`0.124`** (`n_req=1638`) | `NO_ABRIR_E8 (ir directo a forward/e-proceso)` |
| **`MVC4_MoreiraMuir_VolManaged`** | **`0.766`** | `63m` (`2006–2026`) | `0.544` | `0.339` | **`0.222`** (`n_req=506`) | `NO_ABRIR_E8 (ir directo a forward/e-proceso)` |
| `MetaSimu ETFs V2/V3-T` | `~0,85` | `51m` | `0.545` | `-` | **`0.222`** (`n_req=408`) | `NO_ABRIR_E8` |

## 2. Salto Multi-Frente en `DESC+REP` (`51m`, `2021–2026`, `10%` Vol Objetivo Causal en `DESC`)

| Cartera (`51m`) | `Sharpe` | `t` | `Ret anual` | `MDD` | `Calmar` | `% meses +` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Cripto_v2`** | **`1.618`** | `3.34` | `15.25%` | `-6.99%` | `2.18` | `70.6%` |
| **`Cripto_v3`** | **`1.494`** | `3.08` | `13.99%` | `-7.63%` | `1.83` | `70.6%` |
| **`Carril2`** | **`0.569`** | `1.17` | `5.19%` | `-11.08%` | `0.47` | `62.7%` |
| **`Macro_MVC`** | **`0.393`** | `0.81` | `3.68%` | `-14.87%` | `0.25` | `47.1%` |
| **`Cartera_2F_V2_C2`** | **`1.556`** | `3.21` | `10.22%` | `-6.37%` | `1.6` | `66.7%` |
| **`Cartera_2F_V3_C2`** | **`1.438`** | `2.97` | `9.59%` | `-6.69%` | `1.43` | `64.7%` |
| **`Cartera_3F_V3_C2_MVC`** | **`1.5`** | `3.09` | `7.62%` | `-4.64%` | `1.64` | `68.6%` |
| **`Cartera_3F_40_40_20_V3`** | **`1.553`** | `3.2` | `8.41%` | `-4.12%` | `2.04` | `72.5%` |

- **Correlaciones mensuales `51m`:** `Cripto_v3` vs `Carril2` = **`0.04`** | `Cripto_v3` vs `Macro_MVC` = **`-0.151`** | `Carril2` vs `Macro_MVC` = `-0.038`.
- **Potencia K27 `18m` (`Cripto_v3` y carteras):** `Cripto_v3` `1,0x=0.573` / `0,5x=0.233`; `Cartera_3F_V3_C2_MVC` `1,0x=0.576` / `0,5x=0.234`.

**Aporte al referente:** cuantifica bajo la compuerta K27 si `Macro_MVC` (`63m` sellados) tiene potencia para una lectura única de holdout o debe pasar directo a forward secuencial (`e-proceso`), y compara el aporte conjunto de `Cripto v3` en la cartera multi-frente.
