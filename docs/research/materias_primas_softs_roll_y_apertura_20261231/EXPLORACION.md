# Exploración `DESC` — Materias primas y softs (Dukascopy M1 `bid/ask` real)

Estado: `EXPLORACION` (`DESC` A5, `2016-01-01 .. 2026-09-30`, `< 2026-09-30T22:00:00Z`; salidas `!= HOLDOUT`; **cero `REP`, cero `HOLDOUT`**).
Pre-registro: [IDEAS.md](IDEAS.md) (commit `73e00e43e`).
Script reproducible: [colab_softs_commodities_desc.py](colab_softs_commodities_desc.py) · Artefacto crudo: [RESULTADOS.json](RESULTADOS.json).

## 1. Resumen ejecutivo: **`0` sobrevivientes (`NO_REPETIR` en CFDs Dukascopy)**
Se evaluaron en Colab CPU (`170 s`, `8` activos con `bid/ask` real de `nicolasbuttaro/edgelab-dukascopy-m1-20261222`) los dos mecanismos pre-registrados en **pool por clase**, con costo real `1×` y `2×` spread + swap conservador (`1,5 bp/día calendario`). **Ninguna celda (`0`) cruzó las compuertas.**

- **Hallazgo estructural de costos (`Dukascopy CFD bid/ask` real en `DESC`):** los spreads reales de cierre en estos 8 CFDs son **`11–27 bp` medianos** (`COCOA 19,69`, `COFFEE 21,01`, `COTTON 24,46`, `SUGAR 15,93`, `XPT 27,13`, `XPD 24,70` con `p90 = 66,32`, `COPPER 11,89`, `BRENT 11,42 bp`). Ese peaje destruye cualquier ventaja diaria de `1–2 d` o `5 d` en CFDs.
- **`M1_SOFTS_INVENTORY_IBS`:** existe reversión **bruta** real en `SOFTS_4` frente al control `IBS_MID_CTRL_1D` (`+11,01 bp` `1d`, `+14,31 bp` `2d`, `+17,09 bp` en `SHORT` vs `-4,98 bp` bruto en el control), **pero** el spread CFD de `~20 bp` la aniquila por completo (`net_1x = -11,40 bp`, `net_1x_noswap = -9,25 bp`, `net_2x = -31,67 bp`, `0/4` símbolos positivos). **No operar en CFDs (`NO_REPETIR`).** Sólo tendría sentido re-testearla si algún día se dispone de **futuros ICE/CME** (`~1–3 bp` RT).
- **`M2_GSCI_ROLL_WINDOW`:** **sin señal ni en bruto** frente al placebo (`bdom 15–19`): `ROLL_5D_HOLD_LONG` (`ALL_8`) rindió `+31,23 bp` bruto (`+0,35 bp` neto `1×`) vs `PLACEBO_5D_HOLD_LONG` `+32,61 bp` bruto (`+2,16 bp` neto `1×`); `ROLL_DAILY_LONG` dio `+6,77 bp` bruto vs `+6,77 bp` en placebo.

## 2. Cobertura y spreads reales (`DESC`, `America/New_York` rollover `17:00`)

| Símbolo | Grupo | Días `DESC` | Rango `DESC` | Barras/día (med) | Spread cierre med (`p90`) bp | Spread apertura med (`p90`) bp |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| `COCOA` | `SOFTS_4` | `1268` | `2017-11 .. 2026-07` | `478` | `19,69` (`24,06`) | `19,51` (`23,88`) |
| `COFFEE` | `SOFTS_4` | `1258` | `2018-01 .. 2026-07` | `533` | `21,01` (`34,62`) | `20,98` (`34,67`) |
| `COTTON` | `SOFTS_4` | `1277` | `2017-11 .. 2026-07` | `831` | `24,46` (`31,02`) | `24,85` (`44,01`) |
| `SUGAR` | `SOFTS_4` | `1288` | `2017-11 .. 2026-07` | `494` | `15,93` (`19,93`) | `15,83` (`21,17`) |
| `XPT` | `METALES_3` | `713` | `2021-11 .. 2026-07` | `1370` | `27,13` (`30,98`) | `28,10` (`47,27`) |
| `XPD` | `METALES_3` | `757` | `2021-08 .. 2026-07` | `1141` | `24,70` (`66,32`) | `66,41` (`150,64`) |
| `COPPER` | `METALES_3` | `1597` | `2016-01 .. 2026-07` | `1317` | `11,89` (`17,06`) | `12,49` (`20,81`) |
| `BRENT` | `ENERGIA_1` | `1597` | `2016-01 .. 2026-07` | `1243` | `11,42` (`17,65`) | `8,79` (`16,37`) |

## 3. Resultados pooled principales (`DESC`, neto `bp`)

### `M1_SOFTS_INVENTORY_IBS`
| Grupo | Regla | `n` | `WR` | Bruto | Spread RT | Swap | Neto `1×` (sin swap) | Neto `1×` | Neto `2×` | `t_1×` | `ea / la` | `% sím+` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| `SOFTS_4` | `IBS_EXTREME_BOTH_C2C_1D` | `978` | `48,0 %` | `+11,01` | `20,27` | `2,15` | `-9,25` | `-11,40` | `-31,67` | `-1,75` | `-8,35 / -14,01` | `0 %` |
| `SOFTS_4` | `IBS_EXTREME_BOTH_C2C_2D` | `966` | `49,1 %` | `+14,31` | `20,20` | `4,33` | `-5,89` | `-10,22` | `-30,42` | `-1,13` | `-3,56 / -15,93` | `0 %` |
| `SOFTS_4` | `IBS_EXTREME_SHORT_C2C_1D` | `480` | `50,4 %` | `+17,09` | `19,58` | `2,22` | `-2,49` | `-4,71` | `-24,29` | `-0,54` | `-0,14 / -8,27` | `50 %` |
| `SOFTS_4` | `IBS_EXTREME_LONG_C2C_1D` | `498` | `45,6 %` | `+5,16` | `20,93` | `2,08` | `-15,77` | `-17,85` | `-38,78` | `-1,83` | `-15,51 / -20,05` | `0 %` |
| `SOFTS_4` | `IBS_EXTREME_BOTH_O2C_1D` | `1001` | `46,9 %` | `+4,16` | `20,54` | `0,00` | `-16,38` | `-16,38` | `-36,92` | `-2,68` | `-12,25 / -19,94` | `0 %` |
| `SOFTS_4` | *Ctrl:* `IBS_MID_CTRL_1D` | `1698` | `42,5 %` | `-4,98` | `21,24` | `2,14` | `-26,22` | `-28,36` | `-49,60` | `-6,20` | `-36,19 / -21,32` | `0 %` |
| `METALES_3` | `IBS_EXTREME_BOTH_C2C_1D` | `488` | `48,2 %` | `+4,00` | `20,89` | `2,19` | `-16,89` | `-19,09` | `-39,98` | `-2,17` | `-33,04 / -13,07` | `0 %` |
| `ALL_8` | `IBS_EXTREME_BOTH_C2C_1D` | `1772` | `48,3 %` | `+7,01` | `18,98` | `2,16` | `-11,97` | `-14,14` | `-33,12` | `-2,73` | `-10,51 / -16,88` | `0 %` |

### `M2_GSCI_ROLL_WINDOW` (`bdom 5–9` vs placebo `bdom 15–19`)
| Grupo | Regla | `n` | `WR` | Bruto | Spread RT | Swap | Neto `1×` | Neto `2×` | `t_1×` | `ea / la` | `% sím+` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| `ALL_8` | `ROLL_5D_HOLD_LONG` | `459` | `49,5 %` | `+31,23` | `20,32` | `10,57` | `+0,35` | `-19,97` | `+0,02` | `-43,02 / +34,74` | `50 %` |
| `ALL_8` | *Placebo:* `PLACEBO_5D_HOLD_LONG` | `458` | `48,7 %` | `+32,61` | `19,94` | `10,51` | `+2,16` | `-17,79` | `+0,11` | `+17,60 / -10,03` | `50 %` |
| `ALL_8` | `ROLL_DAILY_LONG` | `2290` | `46,6 %` | `+6,77` | `19,73` | `2,12` | `-15,08` | `-34,81` | `-3,21` | `-25,27 / -7,03` | `12,5 %` |
| `ALL_8` | *Placebo:* `PLACEBO_DAILY_LONG` | `2220` | `46,2 %` | `+6,77` | `19,73` | `2,17` | `-15,13` | `-34,85` | `-3,78` | `-13,36 / -16,53` | `0 %` |
| `ALL_8` | `ROLL_FADE_PREVDAY` | `2287` | `47,3 %` | `+7,15` | `19,52` | `2,11` | `-14,48` | `-33,99` | `-3,08` | `-16,27 / -13,06` | `12,5 %` |
| `ALL_8` | *Placebo:* `PLACEBO_FADE_PREVDAY` | `2218` | `44,1 %` | `-1,37` | `19,93` | `2,16` | `-23,46` | `-43,39` | `-5,63` | `-25,00 / -22,24` | `12,5 %` |
| `BRENT` | `ROLL_5D_HOLD_LONG` | `74` | `58,1 %` | `+37,13` | `12,18` | `10,50` | `+14,45` | `+2,27` | `+0,21` | `-91,42 / +153,40` | `100 %` |
| `BRENT` | *Placebo:* `PLACEBO_5D_HOLD_LONG` | `74` | `50,0 %` | `+38,13` | `12,73` | `10,50` | `+14,90` | `+2,17` | `+0,28` | `+56,34 / -39,49` | `100 %` |

## 4. Cierre y recomendación
- **No gastar `REP` ni `HOLDOUT`** en ninguna de las dos familias sobre estos CFDs Dukascopy.
- Nota reutilizable para el referente: los CFDs de materias primas/softs de Dukascopy tienen spreads reales demasiado anchos (`11–27 bp` med, hasta `66–151 bp` p90 en `XPD`) para estrategias de `1–5` días; si se retoma `M1_SOFTS_INVENTORY_IBS`, debe hacerse únicamente sobre futuros ICE/CME con costos de `1–3 bp`.
