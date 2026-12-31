# Binarias desde 5 segundos en ticks spot (5 decimales) y ejecución al segundo — `EURUSD`, `GBPUSD`, `USDJPY`, `XAUUSD` (2026-12-30)

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; `REP` y `HOLDOUT` intactos).
Frecuencia: señales micro continuas `200–10.000+` ops/mes; **`M7_TOKYO_FIX` Gotobi (`USDJPY 00:55:00 UTC`) `~3,4` días/mes en `DESC` (`~5` Gotobi/mes calendario)**, `n = 444` en `10,75` años.
Lectura en dos preguntas:
- **Pregunta 1 (¿gana neto con pago 90 % y costos/latencia reales?):** **NO** para las familias continuas (`M1..M6, M8`) en `EURUSD`, `GBPUSD` y `XAUUSD` ni bajo penalización `0,25 × spread` en `USDJPY` (`-3,39 %` a `-57,90 %`). **SÍ** únicamente en el evento institucional **`M7_TOKYO_FIX USDJPY SHORT_GOTOBI 00:55:00 UTC`**: en `h = 300 s` (`5 min`, `lat = 1 s`), `WR = 65,45 %`, **`EV_refund = +24,14 % (t = +5,66)`**, **`EV_lose_tie = +23,24 %`**, **`EV_pen025 = +21,53 %`**, positivo en `2016–2022` (`+23,16 %`) y `2023–2026` (`+26,07 %`), con payout de equilibrio `52,8 %` frente a `90 %`.
- **Pregunta 2 (¿de dónde sale?):** el experimento controlado **`GOTOBI` vs `NON_GOTOBI`** en el mismo segundo exacto `00:55:00 UTC` separa el mecanismo de forma limpia (`h = 300 s`, `lat = 1 s`): **Gotobi `65,45 %` (`EV +24,14 %`, spot neto `+1,12 pb`, `t = +5,53`)** vs **no-Gotobi `50,61 %` (`EV -3,81 %`, spot neto `-0,08 pb`, `t = -0,79`)**. En cambio, la ventaja aparente de `M5_LEAD_LAG` a `0 s` (`+4,52 %`, `t = +22,5`) **desaparece entera a `1 s`** (`-0,28 %`, `t = -1,55`).

Variantes miradas: `1.442` celdas totales (`514` en `lat = 1 s`) sobre `3.281` días `DESC` (`EURUSD` `543`, `GBPUSD` `544`, `USDJPY` `1.610`, `XAUUSD` `584`). Corrida en Colab CPU `--high-mem` (`453,7 s`, `0,03` CU).

---

## 1. Paso 2c — Tasa real de empates en 5 decimales (vs `57–77 %` en futuros CME)

`M1_REV_5DEC ALL_LIQ w30s lat=1s` (pago `90 %`, equilibrio `52,63 %`, regla `refund`):

| Activo | `5 s` (empate / WR / EV) | `10 s` | `15 s` | `30 s` | `60 s` | `300 s` |
|---|---|---|---|---|---|---|
| `EURUSD` | `19,41 %` / `50,79 %` / `-2,83 %` | `10,71 %` / `51,00 %` / `-2,77 %` | `7,60 %` / `51,00 %` / `-2,87 %` | `4,23 %` / `51,02 %` / `-2,93 %` | `2,80 %` / `50,90 %` / `-3,21 %` | `1,13 %` / `50,83 %` / `-3,37 %` |
| `GBPUSD` | `17,19 %` / `50,92 %` / `-2,69 %` | `9,10 %` / `51,05 %` / `-2,73 %` | `6,30 %` / `51,05 %` / `-2,82 %` | `3,39 %` / `51,06 %` / `-2,88 %` | `2,27 %` / `51,05 %` / `-2,94 %` | `0,93 %` / `50,73 %` / `-3,58 %` |
| `USDJPY` | `16,91 %` / `52,37 %` / `-0,41 %` | `9,27 %` / `52,93 %` / `+0,51 %` | `6,52 %` / `53,11 %` / `+0,85 %` | `3,64 %` / `53,34 %` / `+1,29 %` | `2,35 %` / `53,13 %` / `+0,92 %` | `1,00 %` / `51,90 %` / `-1,38 %` |
| `XAUUSD` | `4,52 %` / `50,59 %` / `-3,71 %` | `1,98 %` / `51,02 %` / `-3,01 %` | `1,31 %` / `51,25 %` / `-2,60 %` | `0,74 %` / `51,53 %` / `-2,08 %` | `0,43 %` / `51,42 %` / `-2,28 %` | `0,14 %` / `51,62 %` / `-1,92 %` |

Al eliminar el paso discreto de CME, los empates bajan de `57–77 %` a `17–19 %` en `5 s` (`2–4 %` en `30–60 s`), y **`EURUSD`, `GBPUSD` y `XAUUSD` caen directo debajo de `52,63 %`**.

## 2. Resumen de las 8 familias micro (`lat = 1 s`, K85 por operación)

De `514` celdas en `lat = 1 s`, **`16`** pasan `t_refund >= 2,5` y signo positivo en meses pares/impares y años tempranos/tardíos; **`6`** sobreviven penalización `0,25 × spread` (las **6** son `M7_TOKYO_FIX USDJPY SHORT_GOTOBI`); **`5`** sobreviven además `tie = loss`.

| Familia | Mejor celda (`lat = 1 s`) | `n` | WR (sin emp.) | Empate | `EV_ref` (`t`) | `EV_lose_tie` | `EV_pen025` | `early / late` | Veredicto |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| `M1_REV_5DEC` | `USDJPY w300s ALL_LIQ h=60s` | 208.285 | `53,81 %` | `2,3 %` | `+2,19 %` (`+9,69`) | `-0,07 %` | **`-6,92 %`** | `+3,15 / +0,23` | **Muere con `0,25×spr` y `tie=loss`**; sólo `USDJPY` |
| `M2_QUOTE_IMB` | `USDJPY WITH_065 ALL_LIQ h=5s` | 361.508 | `53,51 %` | `34,3 %` | `+1,09 %` (`+7,67`) | **`-33,23 %`** | **`-57,90 %`** | `+1,30 / +0,51` | **Muere con `0,25×spr` y `tie=loss`** |
| `M3_SPREAD_SHOCK` | `EURUSD FADE ALL_LIQ h=30s` | 1.983 | `52,47 %` | `1,0 %` | `-0,30 %` (`-0,14`) | `-1,31 %` | `-5,62 %` | `-2,32 / +1,23` | **`NO_REPETIR`** |
| `M4_TICK_BURST` | `USDJPY FADE ALL_LIQ h=30s` | 204.503 | `52,89 %` | `5,3 %` | `+0,47 %` (`+2,02`) | `-4,80 %` | `-17,25 %` | `+0,81 / -0,70` | **`NO_REPETIR`** |
| `M5_LEAD_LAG` | `EU->GBPUSD w3s ALL_LIQ h=5s` | 330.926 | `52,43 %` | `25,2 %` | `-0,28 %` (`-1,55`) | `-25,45 %` | `-62,53 %` | `+0,23 / -1,29` | **`NO_REPETIR`** (en `0 s`: `+4,52 %`, `t=+22,5`; muere entero en `1 s`) |
| `M6_ROUND_NUM` | `USDJPY REJECT_FIG ALL_LIQ h=300s` | 4.695 | `54,91 %` | `0,5 %` | `+4,31 %` (`+3,08`) | `+3,80 %` | `+1,62 %` | `+7,08 / -0,16` | **Sólo 2016–2022** (2023–2026 negativo) |
| **`M7_TOKYO_FIX`** | **`USDJPY SHORT_GOTOBI 0055UTC h=300s`** | **444** | **`65,45 %`** | **`0,9 %`** | **`+24,14 %` (`+5,66`)** | **`+23,24 %`** | **`+21,53 %`** | **`+23,16 / +26,07`** | **`PISTA_VIVA` única que pasa TODOS los filtros** |
| `M7_TOKYO_PREFIX` | `USDJPY LONG_NON_GOTOBI PRE5M h=300s` | 1.162 | `54,92 %` | `0,3 %` | `+4,34 %` (`+1,57`) | `+3,99 %` | `+2,19 %` | `+1,08 / +10,71` | Sin potencia (`t=1,57`) |
| `M7_LONDON_FIX` | `XAUUSD FADE_PRE5M 1600UK h=300s` | 582 | `54,56 %` | `0,2 %` | `+3,66 %` (`+0,93`) | `+3,49 %` | `-2,39 %` | `+5,36 / +1,12` | **`NO_REPETIR`** |
| `M7_NY10_OPTCUT` | `GBPUSD FADE_PRE5M 1000NY h=15s` | 540 | `54,44 %` | `2,0 %` | `+3,37 %` (`+0,84`) | `+1,33 %` | `-9,93 %` | `+9,41 / -4,53` | **`NO_REPETIR`** |
| `M7_ECB_FIX` | `GBPUSD FADE_PRE5M 1415CET h=60s` | 539 | `53,27 %` | `0,7 %` | `+1,21 %` (`+0,30`) | `+0,46 %` | `-9,41 %` | `+5,83 / -4,91` | **`NO_REPETIR`** |
| `M7_MACRO_0830` | `GBPUSD FADE_5S 0830NY h=300s` | 168 | `61,31 %` | `0,0 %` | `+16,49 %` (`+2,31`) | `+16,49 %` | `+13,10 %` | `+13,64 / +21,48` | Pista secundaria (`t<2,5`; casas recortan payout en noticias) |
| `M8_CONFLUENCE` | `USDJPY EXT30_BURST_IMB LON_NY h=60s` | 9.389 | `54,93 %` | `2,1 %` | `+4,27 %` (`+4,20`) | `+2,17 %` | **`-3,39 %`** | `+4,44 / +3,85` | **Muere con `0,25×spr`**; sólo `USDJPY` |

## 3. Paso 2b — `YEN_PAGO` (`USDJPY 00:55:00 UTC`, `10,75` años `DESC`) al segundo

| Día | Horizonte | `lat` | `n` | Bruto (pb) | `t` bruto | Spread RT (pb) | Neto (pb) | `t` neto | WR (sin emp.) | `2016–22 / 2023–26` (pb) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`GOTOBI`** | `60 s` | `1 s` | 444 | `+0,70` | `+5,86` | `0,41` | `+0,29` | `+2,38` | `58,01 %` | `+0,17 / +0,52` |
| **`GOTOBI`** | **`300 s`** | **`1 s`** | **444** | **`+1,53`** | **`+7,57`** | **`0,41`** | **`+1,12`** | **`+5,53`** | **`65,45 %`** | **`+0,92 / +1,52`** |
| **`GOTOBI`** | `300 s` | `5 s` | 444 | `+1,12` | `+5,93` | `0,41` | `+0,71` | `+3,75` | `61,99 %` | `+0,40 / +1,31` |
| **`GOTOBI`** | `300 s` | `60 s` | 443 | `+1,05` | `+5,10` | `0,41` | `+0,64` | `+3,11` | `61,45 %` | `+0,56 / +0,79` |
| **`GOTOBI`** | `900 s` | `1 s` | 443 | `+2,19` | `+5,92` | `0,40` | `+1,78` | `+4,87` | `62,36 %` | `+1,59 / +2,17` |
| **`GOTOBI`** | `3600 s` | `1 s` | 440 | `+2,86` | `+4,86` | `0,41` | `+2,45` | `+4,17` | `60,46 %` | `+2,43 / +2,49` |
| **`GOTOBI`** | `→ 07:00 UTC` | `1 s` | 440 | `+3,75` | `+2,66` | `0,38` | `+3,37` | `+2,39` | `56,04 %` | `+4,71 / +0,75` |
| `NON_GOTOBI` | `300 s` | `1 s` | 1.161 | `+0,28` | `+2,71` | `0,37` | `-0,08` | `-0,79` | `50,61 %` | `0,00 / -0,25` |
| `NON_GOTOBI` | `3600 s` | `1 s` | 1.161 | `+1,03` | `+2,61` | `0,37` | `+0,66` | `+1,68` | `53,45 %` | `+0,93 / +0,13` |
| `NON_GOTOBI` | `→ 07:00 UTC` | `1 s` | 1.161 | `+0,18` | `+0,26` | `0,35` | `-0,17` | `-0,25` | `48,62 %` | `-0,32 / +0,11` |

- **Hallazgo de ejecución clave:** entrar **`60 s` tarde** en `YEN_PAGO` Gotobi (`h=300 s`) reduce el retorno neto de `+1,12 pb` a `+0,64 pb` (`-43 %`), y en `h=300 s` binario el WR baja de `67,49 %` (`0 s`) → `65,45 %` (`1 s`) → `61,99 %` (`5 s`) → `61,45 %` (`60 s`).

## 3b. Paso 2b — `GOLD_REOPEN_SEC` (`XAUUSD 18:05 NY → 02:00 NY`, `2022-07..2026-07` `DESC`)

Corregido el cruce de medianoche UTC (`18:05 NY = 22:05/23:05 UTC`) e incluidos los domingos (`114` domingos + `465` lun–jue = `579` sesiones con referencia válida sobre `583` `DESC`; `214` disparos en `0,2 %`, `128` en `0,3 %`, Colab CPU `194,0 s`, `0,02 CU`):

| Umbral | Horizonte | `lat` | `n` | Bruto (pb) | Spread RT (pb) | Neto (pb) | `t` neto | WR binaria | `EV_ref` (`t`) | `pares / impares` (pb) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `0,2 %` | `60 s` | `1 s` | 212 | `-0,10` | `2,61` | **`-2,71`** | `-4,49` | `55,66 %` | `+5,76 %` (`+0,89`) | `-3,23 / -2,31` |
| `0,2 %` | `300 s` | `1 s` | 213 | `+0,13` | `2,57` | **`-2,44`** | `-2,53` | `57,75 %` | `+9,72 %` (`+1,51`) | `-4,22 / -1,01` |
| `0,2 %` | `900 s` | `1 s` | 214 | `+0,07` | `2,52` | `-2,45` | `-1,48` | `58,41 %` | `+10,98 %` (`+1,71`) | `-5,07 / -0,32` |
| `0,2 %` | `3600 s` | `1 s` | 214 | `+3,06` | `2,42` | `+0,64` | `+0,28` | `57,01 %` | `+8,32 %` (`+1,29`) | `-2,66 / +3,32` |
| `0,2 %` | `3600 s` | `60 s` | 212 | `+3,64` | `2,33` | `+1,30` | `+0,56` | `59,43 %` | `+12,93 %` (`+2,01`) | `-1,75 / +3,74` |
| `0,2 %` | `→ 02:00 NY` | `1 s` | 214 | `+6,07` | `2,26` | `+3,80` | `+0,70` | `54,21 %` | `+2,99 %` (`+0,46`) | **`-9,57 / +14,68`** |
| `0,3 %` | `300 s` | `1 s` | 128 | `-0,54` | `2,82` | **`-3,36`** | `-2,74` | `53,13 %` | `+0,94 %` (`+0,11`) | `-4,92 / -1,93` |
| `0,3 %` | `900 s` | `1 s` | 128 | `-1,74` | `2,73` | `-4,46` | `-1,93` | `53,91 %` | `+2,42 %` (`+0,29`) | `-7,14 / -2,02` |
| `0,3 %` | `3600 s` | `1 s` | 128 | `+0,82` | `2,59` | `-1,78` | `-0,47` | `58,59 %` | `+11,33 %` (`+1,36`) | `-4,54 / +0,74` |
| `0,3 %` | `→ 02:00 NY` | `1 s` | 128 | `+10,28` | `2,42` | `+7,86` | `+0,96` | `54,69 %` | `+3,91 %` (`+0,47`) | **`-6,62 / +21,04`** |

- **Lectura limpia:** en horizontes cortos (`60–900 s`), el spread de reapertura (`2,4–2,8 pb`) come todo el movimiento. Hasta `02:00 NY`, la señal lineal es muy ruidosa (`t = +0,70` / `+0,96`) y se **da vuelta entre meses pares e impares** (`-9,57 / +14,68 pb` en `0,2 %`; `-6,62 / +21,04 pb` en `0,3 %`), consistente con que `METALES_03` haya perdido afuera (`-0,013`). En binarias `90 %` ninguna celda alcanza `t >= 2,5` (la más alta es `0,2 % h=3600 s lat=60 s`: `t = +2,01`); se podrá remedir en `8,75` años `DESC` cuando termine `XAUUSD_1822`.

## 4. Paso 2a — Perfil horario empírico (spread medio y ticks/min, hora NY)

Resumen de ventanas (tabla completa de las 24 horas en `RESULTADOS.json`):

| Ventana (hora NY) | `EURUSD` (pips / tpm) | `GBPUSD` (pips / tpm) | `USDJPY` (pips / tpm) | `XAUUSD` (pips / pb / tpm) |
|---|---|---|---|---|
| **Londres–NY (`07–11 NY`, óptimo)** | **`0,305–0,320` / `69–143`** | **`0,758–0,783` / `73–143`** | **`0,396–0,418` / `76–143`** | **`4,61–4,73` / `1,67–1,71` / `155–338`** |
| **Londres puro (`03–06 NY`)** | `0,309–0,322` / `63–92` | `0,756–0,772` / `67–92` | `0,405–0,415` / `71–108` | `4,57–4,66` / `1,66–1,68` / `136–170` |
| **Tokio activo (`20–21 NY` ≈ `09:55 JST`)** | `0,361–0,380` / `52` | `0,900–0,939` / `63–65` | **`0,484–0,498` / `84–95`** | `5,02–5,07` / `1,80–1,81` / `146–175` |
| **Rollover prohibido (`16–18 NY`)** | `0,440–2,488` / `14–31` | `1,020–5,434` / `16–39` | `0,688–2,984` / `33–38` | `4,91–11,91` / `1,80–4,33` / `0–62` |

## 5. Qué queda cerrado y qué sigue
- **Cerrado (`NO_REPETIR`):** binarias micro continuas (`5–300 s`) sobre `EURUSD, GBPUSD, XAUUSD` y lead-lag `EU->GBP/JPY` con `lat >= 1 s`; en `USDJPY` las continuas (`M1, M2, M4, M6, M8`) no sobreviven a `0,25 × spread` de sombra adversa.
- **Hallazgo real (`PISTA_VIVA`, ya conocido en `YEN_PAGO` pero refinado al segundo):** **`USDJPY SHORT_GOTOBI` a las `00:55:00 UTC` (`09:55 JST`)** con expiración de `5 a 60 min` (`h=300s`: `65,45 %`, `t=+5,66`). No gastar `REP`/`HOLDOUT` de `YEN_PAGO` (ya leídos); para binarias reales, validar únicamente **en vivo con cotización, payout real y regla de empates del broker elegido** a `00:55:00 UTC` en días Gotobi (y comparar contra ejecutar spot/futuro `USDJPY/6J` sin riesgo de contraparte B-book).
- **Actualización (`2026-12-31`, `8,75` años `DESC` `2018-01..2026-09`, `1.187` sesiones):** usando el nuevo dataset privado `edgelab-forex-s1-20261230` (`XAUUSD/s1_201801..202207.parquet`) + `edgelab-dukascopy-xauusd-ticks-m1` (`2022-07..2026-09`) en Colab (`102,5 s`, `0` sesiones activas, `GOLD_REOPEN_8Y_RESULTADOS.json`), **`GOLD_REOPEN_SEC` queda CERRADO (`NO_REPETIR`)**:
  - `60s / 300s / 900s`: todos negativos netos por spread (`-2,33 a -3,51 pb`, `t = -1,18 a -16,64`).
  - `TO_0200NY` (`thr >= 0,2 %`, `n=183`): `WR 56,83 %`, `+5,53 pb (t=+1,17)`, `EV90 +7,98 % (t=+1,14)`, **cambia de signo en ambos splits**: `ea/la = +20,58 / -2,00 pb` (`2018–2021` vs `2022–2026`), `ev/od = -5,48 / +13,34 pb`.
  - `TO_0200NY` (`thr >= 0,3 %`, `n=102`): `WR 57,84 %`, `+5,90 pb (t=+0,85)`, `EV90 +9,90 % (t=+1,06)`, `ea/la = +20,68 / -0,25 pb`, `ev/od = -9,02 / +16,78 pb`.
