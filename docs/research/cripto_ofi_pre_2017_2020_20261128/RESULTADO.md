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

## Auditoría de la pata compradora y del margen (2026-11-29, `AUDITORIA_LONG_ONLY_Y_MARGEN.json`)
Corrida en la nube con el código de Antigravity. Spot 2018-05 → 2020-12, 89 pares, 20 pb.

| Regla | Sólo compradora, exceso sobre el universo (32 m) | Compra y venta desde 2019-08, con margen (17 m) | Compra y venta, todo (32 m) |
|---|---|---|---|
| OFI1 | 0,89 (t 1,45) | −0,35 (t −0,42) | 1,16 (t 1,89) |
| OFI canasta | 0,76 (t 1,25) | −0,40 (t −0,47) | 0,93 (t 1,52) |
| **CM4** | **1,79 (t 2,93)** | **1,61 (t 1,91)** | 1,50 (t 2,44) |

- **CM4 resiste:** la pata compradora sola da t 2,93, y desde que existe el margen la versión de compra y venta sigue en t 1,91.
- **OFI se debilita:**
  - la pata compradora sola queda en t 1,25–1,45;
  - desde que hubo margen, la compra y venta da negativo, aunque con 17 meses no tiene potencia (efecto mínimo detectable ≈ 2,1).
  - Su «confirmación» de 50 meses queda en NO_CONCLUYENTE para la parte operable.
