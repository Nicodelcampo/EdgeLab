# CRIPTO-OFI-PRE-2017-2020: Confirmación Pre-Muestra Spot (`2017-08 → 2020-12`, resultado)

Estado: RESULTADO — campaña EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas primarias, cero re-optimización).

- Muestra primaria Spot Binance (`>= 8` pares PiT elegibles, `vol60 >= 25%`, K60 sin excluir meses): **`2018-05-01 → 2020-12-31`** (`32` meses vírgenes, cero solape con `2021–2026`).

| Regla (20 bps RT Spot) | `Pre Sh / t` | `Sub 2018–2020 Sh / t` | `40 bps Sh` | `corr XSMOM` | `z HO (18m)` | `z Stouffer (N=50)` | `p` 1-cola | Veredicto |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `OFI1_TakerFlow_21d_Stag5d` | `1.16 / 1.89` | `1.16 / 1.89` | `1.02` | `-0.034` | `1.249` | **`2.262`** | `0.01186` | **`CONFIRMA`** |
| `OFI_Canasta_InvVol` | `0.93 / 1.52` | `0.93 / 1.52` | `0.76` | `-0.028` | `1.388` | **`2.049`** | `0.02025` | **`CONFIRMA`** |

- Controles descriptivos `2017–2020` (`20 bps`): `OFI3_WhaleFlow_14d_Stag5d` `Sh=0.47 (t=0.76)`; `XSMOM_21d_Control` `Sh=0.98 (t=1.6)`.

Diagnóstico de grilla: cero grilla paramétrica (`2` series congeladas de `CRIPTO_ORDERFLOW_PIT` evaluadas en Binance Spot `2017–2020`).
Episodios: reporte año a año `OFI1` = `{'2018': 3933.2, '2019': 4355.5, '2020': -301.7}`; `OFI_Canasta` = `{'2018': 3051.6, '2019': 1989.3, '2020': 554.7}`.

Aporte al referente: multiplica `N` limpio de `CRIPTO_OFI` de `18m` a `50` meses combinando Spot `2017–2020` + `HOLDOUT A5` `18m` sin esperar forward.
