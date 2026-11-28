# CRIPTO-CM4-PRE-2017-2020: Prueba Pre-Muestra Spot de `CM4_Flow_Efficiency_14d` (`2017-08 → 2020-12`, resultado)

Estado: RESULTADO — campaña EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`1` prueba congelada, cero re-optimización, `HOLDOUT A5` `18m` sellado).

- Muestra primaria Spot Binance (`>= 8` pares PiT elegibles, `vol60 >= 25%`, K60 sin excluir meses): **`2018-05-01 → 2020-12-31`** (`32` meses vírgenes, cero solape con `2021–2026`).

| Regla (`CM4_Flow_Efficiency_14d`) | Rot/m | `10 bps Sh` | `20 bps Sh / t` | `20 bps USD/m` | `40 bps Sh` | `corr BTC` | `corr OFI1` | `corr XSMOM` | Veredicto |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `CM4_Flow_Efficiency_14d` | `2.36x` | `1.62` | **`1.49 / 2.44`** (`p=0.0073`) | `+363.2` | `1.24` | `0.132` | `-0.041` | `0.842` | **`CONFIRMA_PRE`** |

Diagnóstico de grilla: cero grilla paramétrica (`1` fórmula congelada `eff_14 * log1p(count_14 / count_60)` importada de `CRIPTO_MICROESTRUCTURA_PIT`).
Episodios: reporte año a año (`20 bps`) = `{'2018': 2418.2, '2019': 2207.1, '2020': 6998.5}`; `maxDD = -2969.0`; `% meses+ = 0.59`.

Aporte al referente: valida fuera de `2021–2026` (`N=32m` Spot virgen) si `CM4_Flow_Efficiency_14d` transfiere con veredicto `CONFIRMA_PRE` sin tocar `HOLDOUT A5` (`18m`).
