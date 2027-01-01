# Diagnóstico E0 `DESC` A5 — Opciones reales propias de `IWM` (`IWM_options.parquet`) en `RTY` intradía (`M2K`)

Estado: VIGENTE (**sólo `DESC` A5 `< 2026-09-30T22:00:00Z`**; cero `REP`, cero `HOLDOUT`, cero `HOLDOUT_SELLADO`).
Frecuencia: `0,5–7,6` ops/mes según sensor (`M2K` `\$5/pt`, costo `1× = \$2,88 RT`, `2× = \$5,76 RT`; `prop_futuros_intradia`).
Lectura en dos preguntas:
- **Pregunta 1 (¿los sensores propios de la cadena real `IWM_options.parquet` producen ventaja intradía neta `2×` que supere el umbral de `LUGAR.csv` y el control incondicional en `RTY`?):** **NO en conjunto (`1/20` cruza el umbral automático de E0, pero es `n = 28` y con signo opuesto a la hipótesis).** `IWM_SKEW25`, `IWM_SKEW25_ONLY`, `IWM_SPY_IV_RATIO`, `IWM_TERM_INV` y `CAIDA05_GEX` no alcanzan el mínimo de `LUGAR.csv` ni `t_ex >= 1,65`.
  - **Única señal observacional con consistencia interna (`K = 20`, no gasta `REP` todavía):** **`IWM_PCR30_P80_RTH`** (`09:32–15:55 NY`): `n = 268` (`4,54/mes`), `WR = 58,21 %`, `PF = 1,270`, `gr = +\$14,13` *(por debajo del `\$17,60` de `LUGAR.csv`)*, `net1x = +\$11,25`, `net2x = +\$8,37`, `ctrl = -\$4,08`, **`EX = +\$18,21`, `t_ex = +2,085`**, `ex5 = +\$2,74`, **`ea/la = +\$4,10 / +\$16,39`**, **`ev/od = +\$14,16 / +\$8,86`**, solape muy bajo (`15,3 %` `PANICO`, `14,2 %` `IBS10`, `17,9 %` `SPY_SKEW25`). Sin embargo, en `NOC` pierde (`-\$3,63`, `t_ex = -0,961`), y con `K = 20` celdas un `t = +2,085` tiene riesgo no menor de falso positivo.
  - **`IBS10_GEX_POS_SES` (`n = 28`, `0,47/mes`):** pasa el filtro numérico automático (`gr = +\$37,73`, `t_ex = +1,741`, `ea/la = +50,16 / +23,37`), pero **tiene signo OPUESTO** a `F-IBS10-GEX-LOCAL-NEGATIVO` (`SPY → ES/NQ`), su contraste `GEX_NEG vs GEX_POS` no es significativo (`t = -1,40` en `SES`, `t = -0,13` en `RTH`) y `0,47 ops/mes` no sirve para prop.
- **Pregunta 2 (¿conviene gastar `REP` hoy o replicar `IWM_GEX_LOCAL_NEG`?):** **NO.** El `GEX_NEG` propio de `IWM` no replica el hallazgo de `SPY → ES/NQ`. Si se quiere seguir la única pista viva observacional (**`IWM_PCR30_P80_RTH`**), el paso correcto antes de pensar en `REP` es probar en **`DESC`** meseta (`p75/p80/p85`) y transferencia `SPY_PCR30 → ES` / `QQQ_PCR30 → NQ`.

Colab CPU estándar (`edgelab-e0-iwm-rty`): `74,6 s`, streaming row-group por row-group (`< 500 MB` RAM), `0` sesiones activas al finalizar.
Alineación causal: `1 261` sesiones `DESC` (`2017-07-11 .. 2025-11-28`, `59` meses), foto `D-1 16:00 NY` estrictamente anterior a `18:05 NY`.
Datos reales confirmados: tanto `IWM_options.parquet` (`4 257` d, `2008-02-15..2025-12-15`, `60,76 %` `GEX < 0`) como `SPY_options.parquet` (`4 296` d, `2008-01-08..2025-12-12`, `42,14 %` `GEX < 0`) traen `volume`, `open_interest` y `gamma` nativos (`gex_method = parquet_gamma`). Correlación `IWM vs SPY`: `skew25_p252 = 0,572`, `gex_local = 0,605`.
Artefactos: [IDEAS.md](IDEAS.md), [colab_e0_iwm_rty_desc.py](colab_e0_iwm_rty_desc.py), [E0_RESULTADOS.json](E0_RESULTADOS.json).

---

## 1. Controles incondicionales `RTY` (`M2K`, `DESC` A5 `2017-07..2025-11`)
- `NOC` (`18:05–09:25 NY`): **`+\$5,26`** bruto
- `RTH` (`09:32–15:55 NY`): **`-\$4,01`** bruto
- `SES` (`18:05–15:55 NY`): **`+\$0,07`** bruto

---

## 2. Tabla completa E0 (`K = 20` celdas, `M2K` `1× = \$2,88` / `2× = \$5,76`)

### Bloque 1 — Sensores propios `IWM` standalone

| Celda | Ventana | `n` (`ops/m`) | `WR` | `PF` | Bruto | `net1x` (`2×`) | `ctrl` | **`EX`** | **`t_ex`** | `ex5` | `ea / la` | `ev / od` | Solape `P/I/S` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `IWM_SKEW25_P80_NOC` | `NOC` | `278` (`4,7`) | `52,5 %` | `0,84` | `-\$1,66` | `-\$4,54` (`-\$7,42`) | `+\$5,27` | `-\$6,93` | `-1,34` | `-\$8,11` | `-3,5 / -5,5` | `-0,5 / -7,3` | `12/10/57 %` |
| `IWM_SKEW25_P80_RTH` | `RTH` | `278` (`4,7`) | `50,7 %` | `0,93` | `-\$0,42` | `-\$3,30` (`-\$6,18`) | `-\$4,08` | `+\$3,66` | `+0,46` | `-\$10,74` | `-14,2 / +7,4` | `+16,1 / -16,8` | `12/10/57 %` |
| `IWM_SKEW25_ONLY_NOC` | `NOC` | `120` (`2,0`) | `54,2 %` | `0,96` | `+\$1,58` | `-\$1,30` (`-\$4,18`) | `+\$5,27` | `-\$3,69` | `-0,43` | `-\$9,63` | `-4,6 / +2,2` | `-1,6 / -1,1` | `17/12/0 %` |
| `IWM_SKEW25_ONLY_RTH` | `RTH` | `120` (`2,0`) | `54,2 %` | `0,95` | `+\$0,32` | `-\$2,56` (`-\$5,44`) | `-\$4,08` | `+\$4,40` | `+0,36` | `-\$13,54` | `-9,7 / +5,0` | `+24,4 / -22,5` | `17/12/0 %` |
| `IWM_PCR30_P80_NOC` | `NOC` | `268` (`4,5`) | `55,2 %` | `0,90` | `-\$0,75` | `-\$3,63` (`-\$6,51`) | `+\$5,27` | `-\$6,02` | `-0,96` | `-\$9,62` | `-0,5 / -5,9` | `+0,8 / -7,3` | `15/14/18 %` |
| **`IWM_PCR30_P80_RTH`** | **`RTH`** | **`268` (`4,5`)** | **`58,2 %`** | **`1,27`** | **`+\$14,13`** | **`+\$11,25` (`+\$8,37`)** | `-\$4,08` | **`+\$18,21`** | **`+2,09`** | **`+\$2,74`** | **`+4,1 / +16,4`** | **`+14,2 / +8,9`** | **`15/14/18 %`** |
| `IWM_SPY_IV_RATIO_P80_NOC` | `NOC` | `334` (`5,7`) | `52,7 %` | `1,12` | `+\$6,08` | `+\$3,20` (`+\$0,32`) | `+\$5,27` | `+\$0,81` | `+0,17` | `-\$0,64` | `+6,9 / -0,5` | `+4,6 / +1,9` | `1/9/27 %` |
| `IWM_SPY_IV_RATIO_P80_RTH` | `RTH` | `334` (`5,7`) | `48,5 %` | `0,89` | `-\$1,51` | `-\$4,39` (`-\$7,27`) | `-\$4,08` | `+\$2,57` | `+0,39` | `-\$9,28` | `-9,2 / +0,4` | `-1,2 / -7,3` | `1/9/27 %` |
| `IWM_TERM_INV_NOC` | `NOC` | `447` (`7,6`) | `57,1 %` | `1,31` | `+\$11,80` | `+\$8,92` (`+\$6,04`) | `+\$5,27` | `+\$6,52` | `+1,26` | `+\$4,39` | `+9,9 / +7,6` | `+2,8 / +13,8` | `15/16/18 %` |
| `IWM_TERM_INV_RTH` | `RTH` | `447` (`7,6`) | `49,2 %` | `0,84` | `-\$6,21` | `-\$9,09` (`-\$11,97`) | `-\$4,08` | `-\$2,14` | `-0,30` | `-\$14,73` | `-9,4 / -8,7` | `-4,4 / -12,8` | `15/16/18 %` |

### Bloque 2 — Régimen `IWM` GEX local ±2 % condicionando reversión en `RTY`

| Celda | Ventana | `n` (`ops/m`) | `WR` | `PF` | Bruto | `net1x` (`2×`) | `ctrl` | **`EX`** | **`t_ex`** | `ex5` | `ea / la` | `ev / od` | Solape `P/I/S` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `IBS10_ALL_RTH` | `RTH` | `127` (`2,2`) | `48,8 %` | `1,10` | `+\$7,21` | `+\$4,33` (`+\$1,45`) | `-\$4,08` | `+\$11,29` | `+1,00` | `-\$10,06` | `+4,3 / +4,4` | `+2,5 / +5,5` | `18/100/23 %` |
| `IBS10_GEX_NEG_RTH` | `RTH` | `99` (`1,7`) | `47,5 %` | `1,08` | `+\$6,67` | `+\$3,79` (`+\$0,91`) | `-\$4,08` | `+\$10,74` | `+0,79` | `-\$14,93` | `+0,8 / +6,6` | `-3,4 / +7,7` | `23/100/21 %` |
| `IBS10_GEX_POS_RTH` | `RTH` | `28` (`0,5`) | `53,6 %` | `1,25` | `+\$9,14` | `+\$6,26` (`+\$3,38`) | `-\$4,08` | `+\$13,22` | `+0,92` | `-\$12,10` | `+18,3 / -2,8` | `+17,2 / -4,7` | `0/100/29 %` |
| `IBS10_ALL_SES` | `SES` | `127` (`2,2`) | `52,0 %` | `1,14` | `+\$9,75` | `+\$6,87` (`+\$3,99`) | `+\$0,00` | `+\$9,75` | `+0,77` | `-\$6,32` | `+12,3 / +2,0` | `-1,4 / +12,0` | `18/100/23 %` |
| `IBS10_GEX_NEG_SES` | `SES` | `99` (`1,7`) | `48,5 %` | `0,98` | `+\$1,84` | `-\$1,04` (`-\$3,92`) | `+\$0,00` | `+\$1,84` | `+0,13` | `-\$18,59` | `+2,9 / -4,7` | `-18,2 / +8,3` | `23/100/21 %` |
| `IBS10_GEX_POS_SES` *(n chico)* | `SES` | `28` (`0,5`) | `64,3 %` | `2,04` | `+\$37,73` | `+\$34,85` (`+\$31,97`) | `+\$0,00` | `+\$37,73` | `+1,74` | `+\$2,58` | `+50,2 / +23,4` | `+40,7 / +29,1` | `0/100/29 %` |
| `CAIDA05_GEX_NEG_RTH` | `RTH` | `219` (`3,7`) | `52,5 %` | `1,01` | `+\$3,27` | `+\$0,39` (`-\$2,49`) | `-\$4,08` | `+\$7,35` | `+0,72` | `-\$11,02` | `+10,6 / -9,8` | `+1,8 / -0,7` | `21/38/24 %` |
| `CAIDA05_GEX_POS_RTH` | `RTH` | `82` (`1,4`) | `52,4 %` | `0,83` | `-\$2,82` | `-\$5,70` (`-\$8,58`) | `-\$4,08` | `+\$1,26` | `+0,14` | `-\$13,81` | `+5,0 / -23,2` | `-19,5 / +3,6` | `1/26/18 %` |
| `CAIDA05_GEX_NEG_SES` | `SES` | `219` (`3,7`) | `50,2 %` | `0,94` | `-\$0,86` | `-\$3,74` (`-\$6,62`) | `+\$0,00` | `-\$0,87` | `-0,07` | `-\$15,19` | `+8,6 / -16,0` | `-4,2 / -3,4` | `21/38/24 %` |
| `CAIDA05_GEX_POS_SES` | `SES` | `82` (`1,4`) | `54,9 %` | `1,14` | `+\$7,26` | `+\$4,38` (`+\$1,50`) | `+\$0,00` | `+\$7,26` | `+0,73` | `-\$6,07` | `+10,6 / -5,8` | `+0,2 / +7,2` | `1/26/18 %` |

**Contrastes Welch `GEX_NEG vs GEX_POS`:** `IBS10 RTH`: `diff = -\$2,48 (t = -0,13)` · `IBS10 SES`: `diff = -\$35,89 (t = -1,40)` · `CAIDA05 RTH`: `diff = +\$6,09 (t = +0,47)` · `CAIDA05 SES`: `diff = -\$8,13 (t = -0,56)`.

---

## 3. Conclusiones y siguiente paso
1. **Descartar (`NO_REPETIR`):** `IWM_SKEW25`, `IWM_SKEW25_ONLY`, `IWM_SPY_IV_RATIO`, `CAIDA05_GEX` y la hipótesis de que `IWM_GEX_LOCAL_NEG` replica `F-IBS10-GEX-LOCAL-NEGATIVO` en `RTY`.
2. **Única pista observacional barata de verificar antes de `REP`:** **`IWM_PCR30_P80_RTH`** (`09:32–15:55 NY`, `n=268`, `net2x +\$8,37`, `EX +\$18,21`, `t_ex +2,09`, `ea/la` y `ev/od` ambos positivos, mínimo solape con `PANICO`/`IBS10`/`SPY_SKEW25`). Validar **sin gastar `REP`** su meseta (`p75/p80/p85`) y transferencia a `SPY_PCR30 → ES` y `QQQ_PCR30 → NQ` en `DESC`.
