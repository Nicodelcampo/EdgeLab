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

---

## 4. Verificación de meseta (`p75/p80/p85`) y transferencia fuera de activo (`PCR30` en `RTH`, `DESC` A5)

*(Advertencia metodológica: `SPY_PCR30` ya gastó lectura en la canasta de 15 en sesión entera; aquí se usa exclusivamente en `DESC` A5 como prueba de mecanismo cross-asset junto a `QQQ_PCR30 → NQ` e `IWM_PCR30 → RTY`.)*
Artefactos: [colab_e0_pcr30_meseta_desc.py](colab_e0_pcr30_meseta_desc.py), [E0_PCR30_MESETA.json](E0_PCR30_MESETA.json) (`53,6 s` Colab CPU, `0` sesiones activas).
Correlación diaria `pcr30_p252` (`DESC`): `IWM–SPY = 0,290`, `SPY–QQQ = 0,287`, `IWM–QQQ = 0,033`.

### 4.1 Por índice (`09:32–15:55 NY`, contraste `NOC p80`)

| Serie | `n` (`ops/m`) | `WR` | `PF` | Bruto | `net1×` (`2×`) | `ctrl` | **`EX`** | **`t_ex`** | `ex5` | `ea / la` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `IWM→RTY FULL RTH p75` | `321` (`5,4`) | `58,3 %` | `1,21` | `+\$11,94` | `+\$9,06` (`+\$6,18`) | `-\$3,95` | `+\$15,89` | `+1,99` | `+\$1,82` | `-1,60 / +16,99` |
| **`IWM→RTY FULL RTH p80`** | `269` (`4,6`) | `58,4 %` | `1,27` | `+\$14,33` | `+\$11,45` (`+\$8,57`) | `-\$3,95` | `+\$18,28` | `+2,10` | `+\$2,97` | `+4,64 / +16,39` |
| `IWM→RTY FULL RTH p85` | `210` (`3,6`) | `57,1 %` | `1,26` | `+\$13,46` | `+\$10,58` (`+\$7,70`) | `-\$3,95` | `+\$17,41` | `+1,83` | `+\$0,72` | `+5,38 / +14,26` |
| `IWM→RTY FULL NOC p80` | `269` (`4,6`) | `55,4 %` | `0,90` | `-\$0,58` | `-\$3,46` (`-\$6,34`) | `+\$5,29` | `-\$5,87` | `-0,94` | — | — |
| `SPY→ES FULL RTH p75` | `658` (`5,3`) | `52,3 %` | `1,08` | `+\$9,33` | `+\$3,55` (`-\$2,23`) | `+\$1,08` | `+\$8,25` | `+1,14` | `-\$4,28` | `+0,65 / +11,64` |
| `SPY→ES FULL RTH p80` | `529` (`4,3`) | `53,7 %` | `1,11` | `+\$10,81` | `+\$5,03` (`-\$0,75`) | `+\$1,08` | `+\$9,73` | `+1,15` | `-\$4,66` | `-0,34 / +19,96` |
| `SPY→ES FULL RTH p85` | `402` (`3,3`) | `52,2 %` | `1,08` | `+\$9,45` | `+\$3,67` (`-\$2,11`) | `+\$1,08` | `+\$8,37` | `+0,81` | `-\$9,14` | `-3,15 / +22,71` |
| `SPY→ES 17–25 RTH p80` | `248` (`4,2`) | `58,9 %` | `1,23` | `+\$21,22` | `+\$15,44` (`+\$9,66`) | `+\$0,60` | `+\$20,62` | `+1,19` | `-\$5,25` | `+9,58 / +19,96` |
| `SPY→ES 17–25 NOC p80` | `248` (`4,2`) | `52,0 %` | `0,84` | `-\$1,68` | `-\$7,46` (`-\$13,24`) | `+\$6,45` | `-\$8,13` | `-0,86` | — | — |
| `QQQ→NQ FULL RTH p75` | `502` (`5,1`) | `54,2 %` | `1,18` | `+\$14,43` | `+\$10,47` (`+\$6,51`) | `+\$2,73` | `+\$11,70` | `+0,89` | `-\$2,37` | `+10,77 / +9,55` |
| `QQQ→NQ FULL RTH p80` | `414` (`4,2`) | `54,8 %` | `1,20` | `+\$15,19` | `+\$11,23` (`+\$7,27`) | `+\$2,73` | `+\$12,46` | `+0,86` | `-\$3,40` | `+11,78 / +9,54` |
| `QQQ→NQ FULL RTH p85` | `303` (`3,1`) | `53,8 %` | `0,82` | `-\$7,00` | `-\$10,96` (`-\$14,92`) | `+\$2,73` | `-\$9,73` | `-0,78` | `-\$19,13` | `+8,07 / -75,50` |
| `QQQ→NQ 17–25 RTH p80` | `230` (`3,9`) | `55,6 %` | `1,20` | `+\$21,39` | `+\$17,43` (`+\$13,47`) | `+\$2,85` | `+\$18,54` | `+0,73` | `-\$9,03` | `+23,61 / +9,54` |
| `QQQ→NQ 17–25 RTH p85` | `165` (`2,8`) | `53,3 %` | `0,78` | `-\$17,43` | `-\$21,39` (`-\$25,35`) | `+\$2,85` | `-\$20,29` | `-0,92` | `-\$36,95` | `+17,49 / -75,50` |

### 4.2 Canasta conjunta `3` índices (`RTY+ES+NQ`, `2017–2025`, agrupada por fecha `ymd`)

| Umbral | `ops` (`días`) | `WR_d` | `PF_d` | Bruto | `net1×` (`2×`) | `ctrl` | **`EX`** | **`t_ex_d`** | `ea / la` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `p75` | `910` (`651`) | `54,8 %` | `1,09` | `+\$9,59` | `+\$5,43` (`+\$1,26`) | `-\$0,30` | `+\$9,90` | `+1,21` | `+9,03 / +2,03` |
| `p80` | `747` (`549`) | `55,6 %` | `1,09` | `+\$9,48` | `+\$5,34` (`+\$1,20`) | `-\$0,34` | `+\$9,82` | `+1,11` | `+10,89 / +0,16` |
| `p85` | `564` (`442`) | `54,3 %` | `1,00` | `+\$4,17` | `+\$0,03` (`-\$4,11`) | `-\$0,43` | `+\$4,60` | `+0,46` | `+7,82 / -6,89` |

### 4.3 Veredicto final Stage 2: **`NO_REPETIR` (NO gastar `REP`)**
- Aunque `IWM→RTY` solo dibuja una meseta local limpia (`p75/p80/p85`, `t_ex +1,83..+2,10`, `ex5 > 0`), **el mecanismo no transfiere con potencia a `ES` ni `NQ`**: todas las celdas `SPY→ES` y `QQQ→NQ` tienen `t_ex <= +1,19` y `ex5 < 0`; `SPY→ES FULL` pierde a costo `2×`; `QQQ→NQ p85` colapsa (`-\$75,50` post-2022).
- La canasta de `3` índices agrupada por día rinde **`+\$5,34` (`2× +\$1,20`, `PF 1,09`, `t_ex_d = +1,11`, `la_ge2022 = +\$0,16`)** en `p80` y cae a **`-\$4,11` (`2×`)** en `p85`. Además `IWM→RTY` (`+\$11,94..+\$14,33` bruto) queda por debajo del `\$17,60` exigido por `LUGAR.csv`.
- **Cierre:** se cierra la familia `PCR30` RTH como **`NO_REPETIR`** sin gastar `REP` ni `HOLDOUT`.
