# Resultado `HOLDOUT` A5 congelado — `WMR_1600UK EOM` (`GBPUSD` + `EURUSD`)

Estado: `RESULTADO_HOLDOUT` (lectura única `A5 == "HOLDOUT"`, `2018-01-01 .. 2026-09-30`, `time_utc_ns < 2026-09-30T22:00:00Z`; **cero `HOLDOUT_SELLADO >= 2026-10-01`**).
Autorización explícita: Nico (`2026-12-31`: «abri el holdout de la prioridad 3»).
Pre-registro: [PREREGISTRO_HOLDOUT.md](PREREGISTRO_HOLDOUT.md) · `REP` previo: [RESULTADO_REP.md](RESULTADO_REP.md) · Script reproducible: [colab_wmr1600_eom_holdout.py](colab_wmr1600_eom_holdout.py) · Artefacto crudo: [RESULTADO_HOLDOUT.json](RESULTADO_HOLDOUT.json).

---

## 1. Veredicto estricto pre-registrado: **`NO_CONCLUYENTE`** (`EN_SEGUIMIENTO`)

Bajo la regla congelada **antes** de abrir `HOLDOUT` (`EV_80 >= +10 %`, `t_ev80 >= 1,65`, brecha `EOM − NON_EOM >= +10 pp`):
- **Ambas primarias `HOLDOUT` dieron signo positivo y superaron `+10 %` en `EV_80` y `+10 pp` vs `NON_EOM`**, pero en `n = 27` días `EOM` no cruzaron `t_ev80 >= 1,65` (`t = +0,782` individual `GBPUSD`; `t = +1,117` canasta `GBPUSD + EURUSD`).
- Por lo tanto, la etiqueta estricta de `HOLDOUT` es **`NO_CONCLUYENTE`**.
- **En ejecución lineal spot FX** (sin penalidad binaria del `80 %`), el resultado es mucho más nítido: la canasta `HOLDOUT` rindió **`+3,33 bp` netos reales (`t = +2,68`)** (`+2,88 bp` tras `\$5/lote` RT; `+2,34 bp` con costo conservador de `1,6/1,2 bp`).

---

## 2. Tabla completa `HOLDOUT` A5 (`2018-01-01 .. 2026-09-30`, `584` días/par cargados)

| Celda (`HOLDOUT` A5) | `n` (días) | `WR` | `EV_80` | `t_ev80` (`t_cl`) | `p (1 cola)` | `EV_90` | Spot `raw` (bp) | Spot `+\$5/L` (bp) | Spot `cons` (bp) | Spread in/out (bp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`GBPUSD EOM 16:01→16:31` (prim.)** | `27 (27)` | **`62,96 %`** | **`+13,33 %`** | `+0,782` (`+0,782`) | `0,2171` | `+19,63 %` | **`+2,824`** (`t=+1,60`) | **`+2,374`** | **`+1,803`** | `0,519 / 0,640` |
| `EURUSD EOM 16:01→16:31` | `27 (27)` | **`62,96 %`** | **`+13,33 %`** | `+0,782` (`+0,782`) | `0,2171` | `+19,63 %` | **`+3,826`** (`t=+2,15`) | **`+3,376`** | **`+2,877`** | `0,226 / 0,276` |
| **`BASKET EOM 16:01→16:31` (prim. fam.)** | `54 (27)` | **`62,96 %`** | **`+13,33 %`** | `+1,117` (`+0,947`) | `0,1321` | `+19,63 %` | **`+3,325`** (`t=+2,68`) | **`+2,875`** | **`+2,340`** | `0,373 / 0,458` |
| *Control:* `GBPUSD NON_EOM 16:01→16:31` | `530 (530)` | `51,89 %` | `-6,04 %` | `-1,549` (`-1,549`) | `0,9393` | `-0,85 %` | `-0,878` | `-1,328` | `-1,829` | `0,615 / 0,682` |
| *Control:* `EURUSD NON_EOM 16:01→16:31` | `530 (530)` | `47,74 %` | `-13,70 %` | `-3,510` (`-3,510`) | `0,9998` | `-8,92 %` | `-0,545` | `-0,995` | `-1,466` | `0,269 / 0,289` |
| *Control:* `BASKET NON_EOM 16:01→16:31` | `1 060 (530)` | `49,81 %` | `-9,87 %` | `-3,576` (`-2,880`) | `0,9998` | `-4,89 %` | `-0,711` | `-1,161` | `-1,647` | `0,442 / 0,486` |
| *Control:* `GBPUSD T-1 EOM 16:01→16:31` | `27 (27)` | `62,96 %` | `+13,33 %` | `+0,782` (`+0,782`) | `0,2171` | `+19,63 %` | **`-0,521`** | `-0,971` | `-1,532` | `0,554 / 0,623` |
| *Control:* `EURUSD T-1 EOM 16:01→16:31` | `27 (27)` | `55,56 %` | `0,00 %` | `0,000` (`0,000`) | `0,5000` | `+5,56 %` | `+0,240` | `-0,210` | `-0,703` | `0,250 / 0,263` |
| *Control:* `BASKET T-1 EOM 16:01→16:31` | `54 (27)` | `59,26 %` | `+6,67 %` | `+0,549` (`+0,462`) | `0,2916` | `+12,59 %` | **`-0,140`** | `-0,590` | `-1,117` | `0,402 / 0,443` |
| *Info (`lat=5s`):* `GBPUSD EOM 16:00:05` | `27 (27)` | `59,26 %` | `+10,37 %` | `+0,615` (`+0,615`) | `0,2692` | `+16,30 %` | `+2,179` | `+1,729` | `+1,173` | `0,537 / 0,651` |
| *Info (`lat=5s`):* `EURUSD EOM 16:00:05` | `27 (27)` | `62,96 %` | `+13,33 %` | `+0,782` (`+0,782`) | `0,2171` | `+19,63 %` | `+3,824` | `+3,374` | `+2,869` | `0,247 / 0,242` |
| *Info (`lat=5s`):* `BASKET EOM 16:00:05` | `54 (27)` | `61,11 %` | `+11,85 %` | `+0,998` (`+0,853`) | `0,1591` | `+17,96 %` | `+3,002` (`t=+2,13`) | `+2,552` | `+2,021` | `0,392 / 0,446` |

Escalones de costo spot FX: `raw` = `bid/ask` real Dukascopy; `+\$5/L` = `raw − 0,45 bp` (comisión RT `\$5/lote` tipo FundedNext); `cons` = `mid` menos [forex_props_costos.json](../../../config/costos/forex_props_costos.json) estimado (`1,6 bp` `GBPUSD`, `1,2 bp` `EURUSD`).

---

## 3. Combinado fuera de muestra `REP + HOLDOUT` (`45` días `EOM`, `90` trades canasta)

Calculado a partir de las listas crudas de [RESULTADO_REP.json](RESULTADO_REP.json) (`18` días) y [RESULTADO_HOLDOUT.json](RESULTADO_HOLDOUT.json) (`27` días), ambos **nunca vistos durante `DESC`**:

| Celda (`REP + HOLDOUT`, `2018–2026-09`) | `n` (días) | `G/P/E` | `WR` | `EV_80` | `t_ev80` (`t_cl`) | `p` (`p_cl`) | `EV_90` | Spot `raw` (`t` / `t_cl`) | Spot `+\$5/L` (`t` / `t_cl`) | Spot `cons` (`t` / `t_cl`) |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`GBPUSD EOM 16:01→16:31`** | `45 (45)` | `30/15/0` | **`66,67 %`** | **`+20,00 %`** | `+1,563` (`+1,563`) | `0,0590` (`0,0590`) | `+26,67 %` | **`+3,020`** (`+2,17` / `+2,17`) | **`+2,570`** (`+1,84`) | **`+2,012`** (`+1,45`) |
| `EURUSD EOM 16:01→16:31` | `45 (45)` | `28/17/0` | **`62,22 %`** | **`+12,00 %`** | `+0,912` (`+0,912`) | `0,1809` (`0,1809`) | `+18,22 %` | **`+3,066`** (`+2,28` / `+2,28`) | **`+2,616`** (`+1,95`) | **`+2,124`** (`+1,58`) |
| **`BASKET EOM 16:01→16:31`** | **`90 (45)`** | **`58/32/0`** | **`64,44 %`** | **`+16,00 %`** | **`+1,752`** (`+1,516`) | **`0,0399`** (`0,0648`) | **`+22,44 %`** | **`+3,043`** (`+3,16` / **`+2,52`**) | **`+2,593`** (`+2,69` / **`+2,15`**) | **`+2,068`** (`+2,15` / **`+1,72`**) |
| *Info (`lat=5s`):* `BASKET EOM 16:00:05` | `90 (45)` | `58/31/1` | `64,44 %` | `+17,11 %` | `+1,892` (`+1,755`) | `0,0292` (`0,0396`) | `+23,56 %` | `+3,043` (`+2,97` / `+2,35`) | `+2,593` (`+2,53` / `+2,00`) | `+2,075` (`+2,03` / `+1,61`) |
| *Control:* `BASKET T-1 EOM 16:01→16:31` | `90 (45)` | `47/43/0` | `52,22 %` | `-6,00 %` | `-0,630` (`-0,495`) | `0,7355` (`0,6897`) | `-0,78 %` | `-0,934` (`-0,99`) | `-1,384` (`-1,47`) | `-1,895` (`-2,01`) |
| *Control:* `BASKET NON_EOM 16:01→16:31` | `1 762 (881)` | `884/872/6` | `50,17 %` | `-9,36 %` | — | — | `-4,34 %` | `-0,648` | `-1,098` | `-1,588` |

**Consistencia anual combinada `BASKET EOM_LAT60` (`8` de `9` años positivos en spot neto):**
- `2018`: `5/10` (`+0,30 bp`) · `2019`: `6/10` (`+4,65 bp`) · `2020`: `8/10` (`+2,96 bp`) · `2021`: `8/10` (`+10,66 bp`) · `2022`: `5/10` (`+1,60 bp`) · `2023`: `3/10` (`-2,47 bp`) · `2024`: `8/10` (`+3,08 bp`) · `2025`: `6/10` (`+2,81 bp`) · `2026`: `9/10` (`+3,80 bp`).

---

## 4. Advertencia crítica de régimen (Stage 2 `flujos_settlement_institucionales_20261231`)

En `20` años de futuros CME `6B`/`6E` (`DESC` A5), el tramo **`2006–2017` pre-Dukascopy** fue plano/negativo en bruto (`6B -1,77 bp`, `6E -0,01 bp`), mientras que **`2018–2026`** fue positivo (`6B +0,68 bp`, `6E +1,57 bp`). Por lo tanto:
1. **`WMR_1600UK EOM` es un efecto de régimen post-2018**, consistente en `DESC` (`2018–2026`), `REP` (`18` días) y `HOLDOUT` (`27` días) dentro de ese régimen, pero **sin respaldo pre-2018**.
2. **No es un motor principal de prop** (sólo `~12` operaciones/año/par = `24` en la canasta). Donde sí tiene sentido operativo real es como **pata complementaria mensual en spot FX prop** (costo efectivo `~0,7–1,0 bp`, sin depender de que el broker de binarias mantenga payout `>= 80 %` en fin de mes).
3. El sello **`HOLDOUT_SELLADO` (`>= 2026-10-01`) permanece intacto**; seguir cualquier validación hacia adelante únicamente en `forward` / demo / monitoreo mensual.
