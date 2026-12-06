# CRIPTO_BUILDER_V2_PRE2021: Validación Pre-Muestra Spot (`2018–2020`) + Calibración `15m` (resultado, 2026-12-05)

Estado: RESULTADO — EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`1` prueba congelada en `TRIAL_REGISTRY_GLOBAL.jsonl`, veredicto **`CONFIRMA`**). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` intactos.**

- Muestra Spot pre-2021: `89` pares (`2018-05-01 → 2020-12-31`, `32m` vírgenes; margen desde `2019-08`, `17m`), corrida en `105.6s`.
- Pesos congelados desde `DESC 2021–2026`: `{'F2_CM4_EFF_CNT14_S5': 0.501, 'F3_XSMOM_CNT14_S10': 0.499}`.

## 1. Validación Externa Binance Spot `2018-05 → 2020-12` (`20 bps RT`, cero re-optimización)

| Regla | Rot/m | `L/S 32m Sh / t (p)` | `40 bps Sh` | `L_only exceso 32m Sh / t` | `Post-Margen 17m Sh / t` | `top5 D` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`V2_ENS_FAMILIA_NET`** | `1.92x` | **`1.37 / 2.24 (0.0126)`** | `1.16` | `1.7 / 2.77` | `1.44 / 1.71` | `0.303` |
| **`F2_CM4_EFF_CNT14_S5`** | `2.36x` | **`1.49 / 2.44 (0.0073)`** | `1.24` | `1.79 / 2.93` | `1.61 / 1.91` | `0.301` |
| **`F3_XSMOM_CNT14_S10`** | `1.59x` | **`1.19 / 1.94 (0.0259)`** | `1.03` | `1.51 / 2.47` | `1.23 / 1.46` | `0.326` |

## 2. Calibración Empírica Intradía `15m` (`15` perpetuos, `7965` días-símbolo `DESC+REP` 2024–2025)

| Ventana ejecución | `% Fill Maker (atraviesa)` | `Sel. Adversa 1h raw / cons (bps)` | `Chase Fallback raw / cons (bps)` | `Binance BNB RT (bps)` | `Hyperliquid RT (bps)` | `Lighter RT (bps)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`15m`** | `86.4%` | `-0.05 / 0.0` | `38.85 / 38.85` | `14.56` | `14.83` | `11.08` |
| **`30m`** | `90.6%` | `0.47 / 0.47` | `56.79 / 56.79` | `15.27` | `15.46` | `11.94` |
| **`60m`** | `93.6%` | `0.51 / 0.51` | `80.36 / 80.36` | `14.77` | `14.89` | `11.54` |
| **`4h`** | `97.2%` | `0.73 / 0.73` | `181.26 / 181.26` | `14.94` | `14.99` | `11.84` |

## 3. Re-evaluación `2021–2026 DESC+REP` con Simulador K28 Calibrado `60m`

| Estrategia (`$10k`) | `binance_taker` (Sh / bps) | `binance_bnb_po_60m` (Sh / %fill / bps) | `hyperliquid_po_60m` (Sh / %fill / bps) | `lighter_po_60m` (Sh / %fill / bps) |
| :--- | :---: | :---: | :---: | :---: |
| **`V2_ENS_FAMILIA_NET`** | `1.51` / `13.55` | `1.39` / `92.2%` / `27.27` | `1.39` / `92.2%` / `27.45` | `1.4` / `92.2%` / `26.05` |
| **`V2_WF_FAMILIA_NET`** | `1.25` / `13.42` | `1.16` / `92.4%` / `26.14` | `1.16` / `92.4%` / `26.32` | `1.17` / `92.4%` / `24.77` |
| **`F2_CM4_EFF_CNT14_S5`** | `1.45` / `13.59` | `1.3` / `92.2%` / `27.44` | `1.3` / `92.2%` / `27.63` | `1.31` / `92.2%` / `26.27` |

Diagnóstico de grilla: cero grilla (`1` regla congelada `V2_ENS_FAMILIA_NET` evaluada fuera de época en Spot `2018–2020`).
Episodios: auditoría completa `32m`, exceso de pata larga `32m` y sub-período operable con margen `17m` (`2019-08+`); `HOLDOUT A5` (`18m`) intacto.

**Aporte al referente:** somete a `V2_ENS_FAMILIA_NET` a su prueba externa más dura antes de abrir `HOLDOUT A5` y reemplaza supuestos diarios de ejecución `Post-Only` por mediciones reales de barras `15m`.
