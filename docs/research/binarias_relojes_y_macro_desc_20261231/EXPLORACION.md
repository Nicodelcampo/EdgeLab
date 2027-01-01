# Exploración DESC: `binarias_relojes_y_macro_desc_20261231`

Estado: `EXPLORACION` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Pre-registro: [IDEAS.md](IDEAS.md) (`Encaje: cuenta=intradia_prop; ops_mes=12.0; ops_rep=300; potencia_rep=0.80; bruto_sd=0.20`) · Script Colab: [colab_binarias_relojes_macro_desc.py](colab_binarias_relojes_macro_desc.py) (`1.349,8 s`, `0` sesiones residuales) · Datos crudos: [RESULTADOS.json](RESULTADOS.json).

---

## 1. Veredicto principal: **`0/96` sobrevivientes `max_null` (`NO_REPETIR`)**

- **Control global `max_null` (`10.000` perms `sign-flip` por día sobre `EV_80`, `K = 96`, `D = 1.377`):** `q95 = 3,35`, `q99 = 3,85`, **`0/96` sobrevivientes**.
- **Universo:** `12` símbolos Dukascopy `M1` real `bid/ask` (`2016–2026-09`, `DESC` A5) + calendario exacto `config/noticias/calendario_usd_tier1.csv` (`08:30 NY = 853`, `10:00 NY = 422`, `FOMC_DEC_DESC = 48`, `FOMC_PC_DESC = 42`).
- **Conclusión consolidada de binarias en ventana de alto payout y FX real no-OTC:** tras cerrar esta tanda, **`M2_WMR_DAILY_PREFIX` (`16:01 → 16:06 UK`)** (`F-WMR-DAILY-PREFIX-HOLDOUT`, `CONFIRMA_HOLDOUT`, `EV_80 +6,29 %`, `EV_90 +12,17 %`) queda como la **única** estrategia de binarias de alta frecuencia confirmada en `DESC → REP → HOLDOUT`. No se justifican más barridos `M1` sobre relojes institucionales o eventos macro.

---

## 2. Resumen por familia (`RESULTADOS.json`, `180` celdas totales incl. controles/placebos)

### `M1_US_MACRO_POST_SPIKE` (`08:30` / `10:00 NY`, timestamps exactos)

| Celda | `n` (`días`) | `WR` | `EV_80` | `EV_80_pen025` | `EV_90` | `t_cl_ev80` | `ea / la` | `raw_bps` |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| `M1_0830_L2_FADE_H15_MAJ4` | `1.000 (369)` | `57,80 %` | `+4,14 %` | `+1,34 %` | `+9,92 %` | `+1,01` | `+8,73 / -0,27` | `+0,86` |
| `M1_0830_L2_FADE_H15_JPY4` | `895 (365)` | `56,31 %` | `+1,36 %` | `-0,25 %` | `+6,99 %` | `+0,93` | `+4,19 / -1,42` | `-0,55` |
| `M1_0830_L2_FADE_H15_ALL10` | `2.336 (422)` | `56,64 %` | `+2,11 %` | `-0,06 %` | `+7,78 %` | `+0,55` | `+5,46 / -1,05` | `+0,36` |
| `M1_0830_L2_FADE_H15_XAUUSD` | `234 (234)` | `56,84 %` | `+2,31 %` | `+0,77 %` | `+7,99 %` | `+0,40` | `+9,50 / -5,26` | `+0,73` |
| `M1_1000_L2_CONT_H15_XAUUSD` | `108 (108)` | `56,48 %` | `+1,67 %` | `-1,67 %` | `+7,31 %` | `+0,19` | `+2,41 / +0,80` | `-0,05` |
| `M1_1000_L2_FADE_H5_MAJ4` | `421 (167)` | `56,29 %` | `+1,57 %` | `-1,66 %` | `+7,20 %` | `-0,28` | `-3,39 / +6,90` | `-0,11` |
| *Placebo:* `PLC_M1_NOEV_1000_L2_FADE_H5_JPY4` | `1.175 (629)` | `56,43 %` | `+1,82 %` | `-2,26 %` | `+7,46 %` | `-0,04` | `+3,83 / -0,93` | `+0,06` |
| *Placebo:* `PLC_M1_NOEV_0830_L5_FADE_H5_XAUUSD` | `168 (168)` | `55,36 %` | `+0,24 %` | `-0,36 %` | `+5,77 %` | `+0,04` | `-4,81 / +8,44` | `-1,99` |

*(Ninguna `M1_0830` se sostiene en `2022–2026` (`la` negativo en las cuatro mejores celdas) y con `-0,25 bp` apenas queda cerca de `0 %`.)*

### `M2_ECB_1415CET_PREFIX` (`14:16 CET`, `EUR4`/`EUR6`) — **descartada**

| Celda | `n` (`días`) | `WR` | `EV_80` | `EV_80_pen025` | `EV_90` | `t_cl_ev80` | `ea / la` | `raw_bps` |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| `M2_ECB_FADE_H15_EUR6` | `2.340 (1.037)` | `51,50 %` | `-6,75 %` | `-10,23 %` | `-1,60 %` | `-3,08` | `-1,34 / -13,63` | `-0,42` |
| `M2_ECB_FADE_H5_EUR6` | `2.340 (1.037)` | `52,26 %` | `-5,20 %` | `-11,69 %` | `+0,03 %` | `-3,60` | `-3,33 / -7,57` | `-0,45` |
| `M2_ECB_FADE_H5_EUR4` | `1.557 (928)` | `51,25 %` | `-6,91 %` | `-13,87 %` | `-1,79 %` | `-3,70` | `-4,98 / -9,38` | `-0,61` |
| `M2_ECB_CONT_H5_EUR4` | `1.557 (928)` | `47,91 %` | `-12,92 %` | `-20,35 %` | `-8,13 %` | `-3,87` | `-14,86 / -10,44` | `-0,80` |
| *Control:* `CTRL_M2_ECB_WEAK_FADE_H15_EUR4` | `4.569 (1.502)` | `50,97 %` | `-7,70 %` | `-12,97 %` | `-2,60 %` | `-5,18` | `-4,95 / -11,24` | `-0,69` |
| *Placebo:* `PLC_M2_1215_FADE_H5_EUR6` | `2.331 (1.037)` | `53,11 %` | `-3,54 %` | `-11,81 %` | `+1,77 %` | `-1,56` | `-4,15 / -2,77` | `-0,48` |

*(A diferencia del fix WMR `16:00 UK`, el fix del BCE `14:15 CET` **no** genera reversión explotable en binarias: todas las celdas pierden más que el placebo `12:15 CET`.)*

### `M3_FOMC_POST_STATEMENT` (`t0+5m` comunicado y `t0+35m` conferencia) — **sin potencia (`41–47` días)**

| Celda | `n` (`días`) | `WR` | `EV_80` | `EV_80_pen025` | `EV_90` | `t_cl_ev80` | `ea / la` | `raw_bps` |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| `M3_FOMC_PC_FADE_H5_XAUUSD` | `41 (41)` | `65,85 %` | `+18,54 %` | `+18,54 %` | `+25,12 %` | `+1,37` | `+37,14 / -1,00` | `+8,41` |
| `M3_FOMC_DEC_CONT_H15_XAUUSD` | `47 (47)` | `61,70 %` | `+11,06 %` | `+11,06 %` | `+17,23 %` | `+0,86` | `+46,67 / -37,00` | `-0,04` |
| `M3_FOMC_PC_FADE_H5_ALL10` | `409 (41)` | `58,92 %` | `+6,31 %` | `+4,74 %` | `+12,20 %` | `+0,74` | `+6,41 / +6,20` | `+2,26` |
| `M3_FOMC_PC_FADE_H15_XAUUSD` | `41 (41)` | `60,98 %` | `+9,76 %` | `+9,76 %` | `+15,85 %` | `+0,70` | `+28,57 / -10,00` | `+13,53` |
| `M3_FOMC_DEC_CONT_H5_XAUUSD` | `47 (47)` | `59,57 %` | `+7,23 %` | `+7,23 %` | `+13,19 %` | `+0,56` | `+20,00 / -10,00` | `+1,74` |

*(Ruido de muestra pequeña: apenas `~5` reuniones útiles por año, y en `XAUUSD` se vuelve negativo en `2022–2026`. No alcanza ni cerca el umbral `q95 = 3,35`.)*

### `M4_LBMA_GOLD_FIX_PREFIX` (`10:31` / `15:01 UK` en `XAUUSD`) — **descartada**

| Celda | `n` (`días`) | `WR` | `EV_80` | `EV_80_pen025` | `EV_90` | `t_cl_ev80` | `ea / la` | `raw_bps` |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| `M4_LBMA_1030_FADE_H15_XAUUSD` | `400 (400)` | `57,00 %` | `+2,60 %` | `-1,00 %` | `+8,30 %` | `+0,58` | `-0,18 / +6,00` | `-0,78` |
| `M4_LBMA_1500_FADE_H5_XAUUSD` | `413 (413)` | `52,54 %` | `-5,18 %` | `-7,60 %` | `+0,07 %` | `-1,17` | `+0,09 / -12,00` | `-2,11` |
| `M4_LBMA_1500_FADE_H15_XAUUSD` | `413 (413)` | `52,06 %` | `-6,30 %` | `-7,17 %` | `-1,09 %` | `-1,42` | `-7,30 / -5,00` | `-1,90` |
| `M4_LBMA_1030_FADE_H5_XAUUSD` | `400 (400)` | `51,25 %` | `-7,75 %` | `-13,60 %` | `-2,62 %` | `-1,72` | `-3,45 / -13,00` | `-1,79` |
| `M4_LBMA_1030_CONT_H15_XAUUSD` | `400 (400)` | `43,00 %` | `-22,60 %` | `-25,30 %` | `-18,30 %` | `-5,07` | `-19,82 / -26,00` | `-3,13` |
| *Placebo:* `PLC_M4_1230_FADE_H5_XAUUSD` | `399 (399)` | `53,38 %` | `-3,91 %` | `-7,07 %` | `+1,43 %` | `-0,87` | `+2,27 / -11,51` | `-2,05` |
| *Control:* `CTRL_M4_LBMA_1030_WEAK_FADE_H15_XAUUSD` | `1.132 (1.132)` | `51,50 %` | `-7,12 %` | `-11,75 %` | `-1,97 %` | `-2,66` | `-6,34 / -8,13` | `-1,74` |

---

## 3. Qué queda abierto en binarias

- **Única estrategia viva en FX real y alto payout (`80–92 %`):** **`M2_WMR_DAILY_PREFIX` (`16:01 → 16:06 UK`)**, ya confirmada en `HOLDOUT` A5 (`F-WMR-DAILY-PREFIX-HOLDOUT`). Pendiente de auditoría manual en vivo (`10–20` sesiones, sin bots ni autoclickers, foco `EURUSD`/`USDJPY`/`EURGBP`).
- **Única hipótesis aún sin probar (opcional):** lag triangular en ticks reales sincronizados (`EURUSD × USDJPY` vs `EURJPY`, `GBPUSD × USDJPY` vs `GBPJPY`, `AUDUSD × USDJPY` vs `AUDJPY`), recién cuando termine la descarga de `AUDJPY` (aunque su operabilidad manual es mucho menor que el fix diario WMR).
