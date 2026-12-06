# CRIPTO_BUILDER_FLUJO: Mini-Builder Causal de Flujo de Órdenes No-OHLC (resultado, 2026-12-05)

Estado: RESULTADO — EF2 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH en `TRIAL_REGISTRY_GLOBAL.jsonl`, veredicto **`EN_SEGUIMIENTO`**). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS (`NaN`).**

- Universo cargado: `226` perpetuos PIT + `226` con flujo `klines/1d` (`15.2s`).
- **`p_placebo_wf` (`20` semillas de inversión mensual):** `0.1905` (mediana placebo DR Sharpe `0.02`).
- **Pesos congelados `ENS_DESC_FLUJO` (entrenados solo en `DESC`):** `{'B7_SIGNED_VOL_x_EFF14_S5': 0.3099, 'B3_OFI_ACCEL_S10': 0.3618, 'B4_EFF_x_COUNT14_S5': 0.3283}`.

## 1. Pruebas primarias (`20 bps RT + funding`, BH `2` pruebas)

| Proceso (`20 bps + funding`) | Rot/m | `DESC Sh / t` | `REP Sh / t` | `DR Sh / t` | `p` / `q_BH` | `corr OFI1` | `corr CM4` | `corr XSMOM` | `top5 D` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`WF_BUILDER_FLUJO`** | `3.71x` | `0.48 / 0.72` | `1.1 / 1.0` | **`0.55 / 0.96`** | `0.1688 / 0.1688` | `0.349` | `0.814` | `0.203` | `1.653` |
| **`ENS_DESC_FLUJO`** | `2.72x` | `1.22 / 2.19` | `-0.19 / -0.19` | **`1.02 / 2.11`** | `0.0174 / 0.0348` | `0.312` | `0.825` | `0.093` | `0.506` |

## 2. Sensibilidad a costos / ejecución límite vs mercado (`DESC+REP` Sharpe / USD mes)

| Proceso | `0 bps` (límite teórico) | `5 bps` (Lighter / Post-Only) | `10 bps` (Binance BNB / HL maker) | `20 bps` (Taker base) | `40 bps` (Estrés) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`WF_BUILDER_FLUJO`** | `0.83 / $209.3` | `0.76 / $191.6` | `0.69 / $173.8` | `0.55 / $138.3` | `0.26 / $67.2` |
| **`ENS_DESC_FLUJO`** | `1.3 / $263.7` | `1.23 / $249.8` | `1.16 / $235.8` | `1.02 / $207.9` | `0.75 / $152.2` |

## 3. Catálogo de 18 candidatos del builder (diagnóstico a `20 bps` vs `5 bps`)

| Candidato | Rot/m | `DESC 20bps` | `REP 20bps` | `DR 20bps` | `DR 5bps` | `DR 0bps` | `corr OFI1` | `corr CM4` | `top5 D` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `B7_SIGNED_VOL_x_EFF14_S5` | `2.53x` | `1.03` | `2.41` | `1.23` | `1.35` | `1.39` | `0.608` | `0.75` | `0.519` |
| `B7_SIGNED_VOL_x_EFF14_S10` | `1.74x` | `0.98` | `2.57` | `1.22` | `1.31` | `1.34` | `0.693` | `0.654` | `0.61` |
| `B1_OFI_Z21_S5` | `1.62x` | `0.96` | `0.77` | `0.91` | `0.99` | `1.02` | `1.0` | `0.439` | `0.713` |
| `B8_OFI_ACCEL_x_EFF14_S5` | `3.73x` | `0.94` | `1.95` | `1.06` | `1.25` | `1.31` | `0.254` | `0.841` | `0.509` |
| `B2_OFI_PERSIST14_S10` | `1.44x` | `0.93` | `0.82` | `0.91` | `0.98` | `1.01` | `0.782` | `0.454` | `0.729` |
| `B8_OFI_ACCEL_x_EFF14_S10` | `2.23x` | `0.92` | `2.44` | `1.02` | `1.13` | `1.17` | `0.421` | `0.83` | `0.491` |
| `B9_OFI_x_IMPACT14_S10` | `1.74x` | `0.86` | `1.13` | `0.93` | `1.02` | `1.04` | `0.791` | `0.73` | `0.711` |
| `B1_OFI_Z21_S10` | `1.21x` | `0.81` | `0.96` | `0.85` | `0.92` | `0.94` | `0.976` | `0.366` | `0.938` |
| `B3_OFI_ACCEL_S10` | `2.4x` | `0.8` | `-0.3` | `0.64` | `0.79` | `0.84` | `0.157` | `0.693` | `0.545` |
| `B4_EFF_x_COUNT14_S5` | `3.25x` | `0.76` | `-3.64` | `0.23` | `0.39` | `0.45` | `-0.139` | `0.281` | `0.641` |
| `B2_OFI_PERSIST14_S5` | `1.95x` | `0.75` | `0.74` | `0.75` | `0.84` | `0.87` | `0.753` | `0.544` | `0.737` |
| `B4_EFF_x_COUNT14_S10` | `2.12x` | `0.7` | `-3.17` | `0.12` | `0.24` | `0.28` | `-0.051` | `0.257` | `0.677` |
| `B5_OFI_x_TICKET14_S5` | `1.72x` | `0.69` | `0.36` | `0.63` | `0.72` | `0.76` | `0.747` | `0.594` | `0.813` |
| `B9_OFI_x_IMPACT14_S5` | `2.46x` | `0.67` | `0.97` | `0.74` | `0.85` | `0.89` | `0.722` | `0.83` | `0.792` |
| `B5_OFI_x_TICKET14_S10` | `1.25x` | `0.56` | `0.81` | `0.62` | `0.7` | `0.72` | `0.806` | `0.517` | `1.032` |
| `B6_PERSIST_x_COUNT14_S10` | `1.89x` | `0.56` | `-3.22` | `0.19` | `0.31` | `0.35` | `-0.029` | `0.245` | `0.927` |
| `B3_OFI_ACCEL_S5` | `4.25x` | `0.4` | `-0.04` | `0.34` | `0.58` | `0.66` | `0.095` | `0.546` | `0.975` |
| `B6_PERSIST_x_COUNT14_S5` | `2.67x` | `0.34` | `-3.26` | `-0.01` | `0.13` | `0.18` | `-0.064` | `0.131` | `1.374` |

Diagnóstico de grilla: catálogo fijo de `18` combinaciones de bloques atómicos no-OHLC (`2` pruebas primarias con control de selección causal + `20` placebos).
Episodios: evaluado estrictamente en `DESC` (`39m`) + `REP` (`12m`); `HOLDOUT A5` (`18m`) sellado en `NaN`.

**Aporte al referente:** valida si un builder causal de microestructura de flujo supera `20 bps RT` y `5 bps RT` (ejecución maker) con ortogonalidad respecto a `OFI1` y `CM4` antes de comprometer el holdout.
