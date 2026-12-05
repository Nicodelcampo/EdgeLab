# CRIPTO-MICROESTRUCTURA-PIT: 4 Mecanismos Estructurales (`2021–2026-09`, resultado)

Estado: RESULTADO — campaña EF2 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`5` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS (`NaN`).**

| Mecanismo (`20 bps + funding`, `51m DR`) | Rot/m | `DESC Sh / t` | `REP Sh / t` | `DR Sh / t` | `40 bps Sh` | `corr XSMOM` | `corr OFI1` | `top5 D` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `CM1_Crowding_Unwind` | `0.0x` | `0.0 / 0.0` | `0.0 / 0.0` | **`0.0 / 0.0`** | `0.0` | `nan` | `nan` | `9.99` |
| `CM2_Amihud_Illiq_Rev_5d` | `3.99x` | `-1.09 / -1.96` | `-0.76 / -0.76` | **`-1.01 / -2.08`** | `-1.23` | `-0.28` | `-0.247` | `9.99` |
| `CM3_ResidRev_5d_BTC` | `4.17x` | `-1.19 / -2.14` | `-0.41 / -0.41` | **`-1.05 / -2.16`** | `-1.29` | `-0.299` | `-0.155` | `9.99` |
| `CM4_Flow_Efficiency_14d` | `2.82x` | `1.4 / 2.52` | `1.32 / 1.32` | **`1.38 / 2.85`** | `1.18` | `0.423` | `0.439` | `0.39` |
| **`CM_Canasta_InvVol`** (CM4_Flow_Efficiency_14d) | — | `1.4 / 2.52` | `1.32 / 1.32` | **`1.38 / 2.85`** | `1.18` | `0.423` | `0.439` | — |

Diagnóstico de grilla: cero grilla paramétrica (`4` reglas fijas sobre OHLC/funding/basis/OFI + `1` canasta causal `DESC`).
Episodios: evaluado estrictamente en `DESC` (`39m`) + `REP` (`12m`); `HOLDOUT A5` (`18m`) sellado en `NaN`.

Aporte al referente: explora 4 señales estructurales no-OHLC sobre los 226 perpetuos PIT ya en disco con `HOLDOUT A5` sellado.
