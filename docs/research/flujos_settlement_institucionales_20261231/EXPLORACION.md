# Exploración `DESC` — Relojes institucionales de settlement/fixing en `20` años de `M1` CME (GPU `max_null`)

Estado: `EXPLORACION` (`DESC` A5, `2006-01-01 .. 2026-09-30`, `< 2026-09-30T22:00:00Z`, sin `K76`; **cero `REP`, cero `HOLDOUT`**).
Pre-registro: [IDEAS.md](IDEAS.md).
Script reproducible (estrictamente causal): [colab_flujos_settlement_gpu_desc.py](colab_flujos_settlement_gpu_desc.py) · Artefacto crudo: [RESULTADOS.json](RESULTADOS.json).

## 1. Resumen ejecutivo: **`0 / 66` sobrevivientes (`NO_REPETIR`)**
Se evaluaron en Colab GPU **`Tesla T4`** los 4 relojes institucionales pre-registrados (`D = 3 049` sesiones `DESC`, `K = 66` celdas) con fricción canónica `1×` y `2×`, contra **`max_null` exacto de `100 000` permutaciones sign-flip (`0,06 s` en `T4`; `mean = 2,438`, `q95 = 3,202`, `q99 = 3,622`; paridad CPU-GPU `3,205` vs `3,190`)**.

- **Auditoría causal aplicada:** en la primera pasada detectamos y corregimos un lookahead de `25 min` en las señales `PRE_*` (`ret_am` miraba `14:25`/`13:25`/`14:55` para entradas a las `14:00`/`13:00`/`14:30`). Esa pasada falsa había dado `CL_PRE_1400_1430_CONT_ALL t = +4,16`. **Una vez corregidas las señales a `13:59`, `12:59` y `14:29` estrictamente previas a la entrada, la señal desapareció por completo (`0 / 66` sobrevivientes).**

## 2. Mejores celdas causales (`RESULTADOS.json`, todas muy por debajo de `q95 = 3,202`)

| Celda | `n` | Neto `1×` (`ATR`) | Neto `2×` (`ATR`) | Neto `1×` (`bp`) | `t_net1` | `p_maxnull` | `pre2018 / post2018` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `GC_POST_1331_1645_FADE_EOM` | `47` | `+0,0628` | `+0,0252` | `+5,46` | `+1,49` | `0,9974` | `+0,0086 / +0,1298` |
| `GC_POST_1331_1555_FADE_EOM` | `47` | `+0,0638` | `+0,0262` | `+3,88` | `+1,49` | `0,9975` | `+0,0056 / +0,1358` |
| `GC_PRE_1300_1330_CONT_EOM` | `49` | `-0,0036` | `-0,0429` | `-0,62` | `-0,15` | `1,0000` | `+0,0305 / -0,0392` |
| `CL_PRE_1400_1430_FADE_FRI` | `168` | `-0,0063` | `-0,0312` | `-4,63` | `-0,39` | `1,0000` | `+0,0053 / -0,0157` |
| `6E_WMR1601_1631_FADE15_EOM_ALL` | `135` | `-0,0115` | `-0,0447` | `-0,41` | `-0,60` | `1,0000` | `-0,0365 / +0,0207` |
| `6E_WMR1601_1631_SHORT_EOM_ALL_DESC` | `141` | `-0,0201` | `-0,0531` | `-1,07` | `-1,08` | `1,0000` | `-0,0309 / -0,0051` |
| `6B_WMR1601_1631_FADE15_EOM_ALL` | `130` | `-0,0372` | `-0,0875` | `-2,04` | `-1,90` | `1,0000` | `-0,0752 / +0,0256` |

*(Los flujos `ZN/ZB 15:00 NY`, `CL 14:30 NY` y `GC 13:30 NY` no-EOM resultaron todos negativos netos tras fricción canónica.)*

## 3. Hallazgo clave para Prioridad 3: `S4_CME_FX_WMR1600UK_20Y` (`2006–2017` independiente vs `2018–2026`)
| Par / Tramo (`SHORT_EOM 16:01→16:31 UK`) | `n` | `WR` neto | Bruto (`bp`) | Neto `1×` CME (`bp`) | `t_net1` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `6B` · `2006–2017` *(pre-Dukascopy, indep.)* | `82` | `37,8 %` | `-1,77` | `-4,21` | `-3,30` |
| `6B` · `2018–2026` *(moderno)* | `52` | `50,0 %` | **`+0,68`** | `-2,32` | `-0,98` |
| `6E` · `2006–2017` *(pre-Dukascopy, indep.)* | `82` | `41,5 %` | `-0,01` | `-1,64` | `-1,21` |
| `6E` · `2018–2026` *(moderno)* | `59` | `50,9 %` | **`+1,57`** | `-0,28` | `-0,19` |

- **Lectura honesta:** `WMR_1600UK EOM` **no** era un edge estructural de 20 años; aparece recién desde `2018` (tras la reforma WM/Reuters de 5 minutos en 2015), y por mayor costo (`1,7–2,7 bp`) en futuros CME queda plano/negativo neto mientras que en spot Dukascopy (`0,3–0,6 bp` spread) sí conserva positivo. Mantiene [PENDIENTE_HOLDOUT.md](../binarias_solape_y_fixes_20261231/PENDIENTE_HOLDOUT.md) con cautela explícita de régimen.

## 4. Cierre
- **`NO_REPETIR`** `CL 14:30`, `GC 13:30` (sin `EOM`) ni `ZN/ZB 15:00` en futuros CME con sólo precio. No se gasta `REP` ni `HOLDOUT`.
