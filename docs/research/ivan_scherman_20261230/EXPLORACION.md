# Iván Scherman — 3 estrategias públicas cuantitativas (WCTC 2023) en EdgeLab (`DESC` 2006–2026)

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: `~2,5–7,1` ops/año por activo (`~20–30` ops/año combinando índices + oro); tenencia media `2,5–4,5` días (cuenta `swing_prop` / capital propio, **no** intradía).
Lectura en dos preguntas:
- **Pregunta 1 (¿gana neto entrando a la apertura siguiente `lat = 1`?):** **SÍ** en **`S3_3DOWN_SMA200_SMA5` (`SMA200_RISING`)** sobre `ES` (`+40,0 bp`, `t=+2,58`, `WR 74,0 %`), `NQ` (`+46,5 bp`, `t=+2,60`, `WR 67,0 %`) y spot roll-free `USA500_SPOT` (`+37,8 bp`, `t=+2,32`, `WR 71,7 %`); y **SÍ** en **`S1_DIV_VIX_BB30` (`L5`)**, **positiva en 10 de 10 series** (destacando **`XAUUSD + GVZ`**: `+63,3 bp`, `t=+2,78`, `WR 73,2 %`, `PF 2,16`, `ex5=+41 bp`, `DD -7,8 %`; `YM + VXD`: `+110,8 bp`, `t=+2,35`; `NQ + VXN`: `+86,4 bp`, `t=+2,02`). **NO** en **`S2_VIX_BB20_RECHAZO`**: a pesar del WR alto (`65–74 %`), tiene cola izquierda severa y pierde/empata en `lat = 1` (`ES -0,2 bp`, `NQ -10,7 bp`, `YM -24,9 bp`). **Aviso crítico sobre `ES+VIX` en `S1`:** en `2006–2026` no replica el `75,3 % / PF 3,16` del artículo de 1957 (`L10` da `58,0 %`, `PF 1,51`, `t=+0,98`, `ex5=-37 bp`).
- **Pregunta 2 (¿es edge distinto o el mismo dip de `IBS_US2`?):** las fechas de disparo muestran **`corr_ibs ≈ 0,00 a +0,03`**, **`corr_panico ≈ -0,04 a +0,06`** y **`corr_noche ≈ -0,01 a +0,05`**; además **`S1` en oro (`XAUUSD+GVZ`)** aporta una clase de activo distinta de renta variable. El mecanismo real es **agotamiento de caída en tendencia alcista (`S3`)** y **no-confirmación de pánico en volatilidad implícita (`S1`)**.

Variantes miradas: `200` filas (`10` series × `3` estrategias × variantes × `lat = 0/1`, `costos base 2–6 pb RT`, `2006–2026-09` futuros NT8 y `2016–2026-09` Dukascopy spot continuo sin rolls). Colab CPU `--high-mem`: `38,7 s` de cómputo (`0,02 CU`, `0` sesiones activas).

---

## 1. `S3_3DOWN_SMA200_SMA5` (`SMA200_RISING`, Rankia — `lat = 1`)

*Entrada:* `SMA200[t] > SMA200[t-1]`, 3 cierres bajistas consecutivos, `C[t] < SMA5[t]`. *Salida:* primer cierre `> SMA5[t]`.

| Activo | `n` (`/año`) | WR | PF | Neto (pb) | `t` neto | `ex-top5` | MaxDD | Hold | `b1WR / b5WR` | `early / late` (pb) | `pares / impares` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| **`ES_FUT`** | **123** (`6,2`) | **`74,0 %`** | **`1,98`** | **`+40,0`** | **`+2,58`** | **`+27`** | `-10,6 %` | `2,7 d` | **`61,0 % / 59,4 %`** | **`+39 / +41`** | **`+41 / +39`** |
| **`NQ_FUT`** | **118** (`5,9`) | **`67,0 %`** | **`1,91`** | **`+46,5`** | **`+2,60`** | **`+31`** | **`-7,9 %`** | `2,5 d` | `52,5 % / 64,4 %` | **`+65 / +27`** | **`+40 / +52`** |
| **`USA500_SPOT`** | **60** (`5,5`) | **`71,7 %`** | **`2,18`** | **`+37,8`** | **`+2,32`** | **`+20`** | `-8,5 %` | `2,4 d` | **`60,0 % / 50,0 %`** | **`+18 / +55`** | **`+20 / +50`** |
| `YM_FUT` | 118 (`5,9`) | `71,2 %` | `1,39` | `+17,4` | `+1,14` | `+6` | `-12,1 %` | `2,7 d` | `53,4 % / 53,4 %` | `+13 / +21` | `—` |
| `USA30_SPOT` | 63 (`5,7`) | `71,4 %` | `1,53` | `+19,1` | `+1,21` | `+3` | `-5,8 %` | `2,7 d` | `61,9 % / 57,1 %` | `+28 / +7` | `—` |
| `USATECH_SPOT` | 59 (`5,4`) | `62,7 %` | `1,50` | `+28,8` | `+1,21` | `+3` | `-7,7 %` | `2,5 d` | `54,2 % / 55,9 %` | `+25 / +34` | `—` |
| `XAUUSD_SPOT` | 45 (`4,5`) | `75,6 %` | `1,28` | `+18,7` | `+0,52` | `-20` | `-14,3 %` | `3,8 d` | `53,3 % / 60,0 %` | `+80 / -31` | `—` |
| `RTY_FUT` | 35 (`3,9`) | `57,1 %` | `1,51` | `+32,5` | `+0,84` | `-19` | `-8,5 %` | `3,0 d` | `51,4 % / 68,6 %` | `— / +32` | `—` |
| `USSC2000_SPOT` | 31 (`4,4`) | `54,8 %` | `0,93` | `-6,8` | `-0,14` | `-72` | `-17,5 %` | `3,6 d` | `45,2 % / 64,5 %` | `+72 / -57` | `—` |
| `WTI_SPOT` | 37 (`3,4`) | `62,2 %` | `1,08` | `+10,4` | `+0,16` | `-67` | `-18,5 %` | `3,4 d` | `46,0 % / 59,5 %` | `-27 / +113` | `—` |

- **Paridad `lat = 0` vs `lat = 1` en `ES_FUT`:** `lat = 0`: `WR 76,8 %`, `PF 2,25`, `+47,4 bp (t=+3,16)`, `mult 1,77` → `lat = 1`: `WR 74,0 %`, `PF 1,98`, `+40,0 bp (t=+2,58)`, `mult 1,60`.
- **Con stop de protección (`SL 3×ATR20`):** `ES_FUT` conserva casi todo (`n=127`, `WR 74,8 %`, `PF 1,85`, `+38,6 bp`, `t=+2,50`).
- **Aporte `both_desc` (entrada y salida en mes `DESC`):** `ES_FUT` `112` ops (`+44 bp`), `NQ_FUT` `109` ops (`+58 bp`), `USA500_SPOT` `54` ops (`+36 bp`).

---

## 2. `S1_DIV_VIX_BB30` (`L5`, Business Insider — `lat = 1`, replicado en 6 pares activo–volatilidad CBOE)

*Entrada:* cierre `<= min_L(C)`, volatilidad CBOE `< max_L(VOL)`, precio dentro de `BB30` inferior y debajo de `SMA30`. *Salida:* `C > SMA30` o stop `C < SMA30 − 2·SD30`.

| Activo (+ vol CBOE) | `n` (`/año`) | WR | PF | Neto (pb) | `t` neto | `ex-top5` | MaxDD | Hold | `b1WR / b5WR` | `early / late` (pb) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| **`XAUUSD_SPOT` (`GVZ`)** | **71** (`7,1`) | **`73,2 %`** | **`2,16`** | **`+63,3`** | **`+2,78`** | **`+41`** | `-7,8 %` | `4,4 d` | **`59,2 % / 62,0 %`** | **`+51 / +74`** |
| **`YM_FUT` (`VXD`)** | **78** (`3,9`) | `62,8 %` | **`2,32`** | **`+110,8`** | **`+2,35`** | **`+37`** | **`-6,2 %`** | `3,7 d` | `46,2 % / 57,7 %` | **`+106 / +115`** |
| **`NQ_FUT` (`VXN`)** | **56** (`2,8`) | `66,1 %` | **`1,89`** | **`+86,4`** | **`+2,02`** | **`+35`** | `-15,4 %` | `4,4 d` | `53,6 % / 62,5 %` | **`+48 / +127`** |
| `USATECH_SPOT` (`VXN`) | 30 (`3,0`) | `66,7 %` | `2,09` | `+111,4` | `+1,74` | `+13` | `-13,9 %` | `3,6 d` | `56,7 % / 56,7 %` | `+104 / +115` |
| `USA30_SPOT` (`VXD`) | 37 (`3,7`) | `64,9 %` | `2,70` | `+124,4` | `+1,70` | `+11` | `-4,9 %` | `3,7 d` | `46,0 % / 62,2 %` | `+174 / +86` |
| `ES_FUT` (`VIX`) | 61 (`3,0`) | `62,3 %` | `1,66` | `+70,7` | `+1,33` | `-9` | `-13,3 %` | `4,0 d` | `57,4 % / 59,0 %` | `+52 / +90` |
| `USSC2000_SPOT` (`RVX`) | 37 (`5,3`) | `64,9 %` | `1,74` | `+89,5` | `+1,25` | `-21` | `-14,6 %` | `4,3 d` | `54,0 % / 62,2 %` | `+279 / +29` |
| `RTY_FUT` (`RVX`) | 42 (`4,7`) | `64,3 %` | `1,64` | `+78,2` | `+1,20` | `-18` | `-11,8 %` | `4,0 d` | `57,1 % / 59,5 %` | `— / +78` |
| `USA500_SPOT` (`VIX`) | 28 (`2,5`) | `53,6 %` | `1,43` | `+52,1` | `+0,60` | `-86` | `-10,4 %` | `4,0 d` | `57,1 % / 53,6 %` | `+146 / -29` |
| `WTI_SPOT` (`OVX`) | 55 (`5,5`) | `69,1 %` | `1,01` | `+4,1` | `+0,04` | `-94` | **`-54,2 %`** | `5,8 d` | `60,0 % / 61,8 %` | `-152 / +125` |

- **Variante canónica `L10`:** en `ES_FUT` baja a `n=50`, `WR 58,0 %`, `PF 1,51`, `+62,6 bp (t=+0,98)`, `ex5=-37 bp`, `even/odd -37 / +155 bp` (no replica el `75,3 %` de 1957 en `2006–2026`). En `XAUUSD + GVZ` (`L10`: `n=53`, `WR 67,9 %`, `PF 1,69`, `+47,4 bp`, `ex5=+15 bp`, `DD -5,7 %`) y `YM + VXD` (`L10`: `n=67`, `PF 2,31`, `+114,3 bp`, `t=+2,15`, `ex5=+29 bp`; `L20`: `PF 3,42`, `+189,1 bp`, `t=+2,44`, `ex5=+56 bp`) la lógica de divergencia se mantiene robusta.

---

## 3. `S2_VIX_BB20_RECHAZO` (`RET_LT_0`, YouTube — `NO_REPETIR`)

A pesar de un WR aparente de `65–74 %`, la cola izquierda en `lat = 1` borra la ventaja:
- `ES_FUT`: `lat=0` `+25,1 bp (PF 1,28)` → **`lat=1` `-0,2 bp (PF 1,00, DD -33,0 %)`**.
- `NQ_FUT`: `-10,7 bp (PF 0,91, DD -32,5 %)` | `YM_FUT`: `-24,9 bp (PF 0,78, DD -39,3 %)`.
- `USA30_SPOT`: `-44,9 bp (PF 0,63)` | `USSC2000_SPOT`: `-33,3 bp (PF 0,79)` | `WTI_SPOT`: `-41,5 bp (PF 0,89, DD -55,2 %)`.
- Única excepción débil: `XAUUSD_SPOT RET_LE_M3PCT` (`n=35`, `WR 48,6 %`, `PF 2,38`, `+97,8 bp`, `t=+1,85`).

---

## 4. ¿Sirven para binarias?
- **No** a plazo fijo corto si la salida natural es por indicador (`SMA5`/`SMA30`, duración variable `2–5` días).
- Sin embargo, **`b1WR / b5WR` en `S3 ES_FUT` (`61,0 % / 59,4 %`), `S3 NQ_FUT b5WR` (`64,4 %`) y `S1 XAUUSD+GVZ L5` (`59,2 % / 62,0 %`)** son coherentes en `1 D` y `5 D` — mucho más sanas en **lineal/swing (`PF 1,9–2,3`, `DD 6–10 %`, `swing_prop` / capital propio)** que capadas a `+75–82 %` en un broker B-book.

## 5. Qué sigue (camino a validación `REP`, sin tocar `HOLDOUT`)
1. Congelar exactamente **`S3_3DOWN_SMA200_SMA5` (`SMA200_RISING`, `ES + NQ`)** y **`S1_DIV_VIX_BB30` (`L5`, `XAUUSD+GVZ` + `YM+VXD`)** como candidatas **`PISTA_VIVA`** para una sola lectura futura en `REP` (sin re-optimizar `L`, medias ni stops).
2. Cerrar **`S2_VIX_BB20_RECHAZO`** como **`NO_REPETIR`** (cola izquierda severa en `lat = 1`).
3. Nota de frecuencia: cada activo da `3–7` ops/año; combinadas (`S3 ES+NQ` + `S1 XAU+YM+NQ`) suman `~29` ops/año (`~2,4` ops/mes) — sirven como pata **swing descorrelacionada (`corr_ibs ≈ 0,01`)**, no alcanzan solas el mínimo `>= 4 ops/mes` de prop intradía.
