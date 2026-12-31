# Control incondicional Ronda C y cartera swing decorrelacionada — `DESC` `2006–2026-09`

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: cartera swing multi-pierna (`35,7 %` días activos en `4` futuros `2006–2026-09`; `53,3 %` en `5` piernas `2016–2026-09`; `swing_prop` / capital propio).
Lectura en dos preguntas:
- **Pregunta 1 (¿sobreviven las candidatas de Ronda C al control incondicional sin señal?):** **Sólo UNA sobrevive (`VIX9D_BACK_LONG_XAU h=1d`).** `VIX3M_CONTANGO_LONG NQ` era **deriva secular pura** (`-8,2` y `-24,9 pb` contra días `NQ` sin señal). `VXN_MINUS_VIX_REL NQ-ES` se debilita a `excess +20,9 pb (t = +1,58)` con `late -2,24 pb` — **insuficiente para gastar `REP`**. En cambio, **`VIX9D_BACK_LONG_XAU h=1d`** gana **`+29,2 pb` vs `+0,2 pb` incondicional** (**`excess +29,0 pb, t = +2,09, ea/la +20,2 / +41,7 pb`**).
- **Pregunta 2 (¿las 5 piernas `SCHERMAN_S3 + SCHERMAN_S1` ya congeladas arman una cartera decorrelacionada frente a `IBS_ES` / `PANICO_ES`?):** **SÍ, con claridad.** En `2016–2026-09` (`ALL16_EQ5_FIXED`, `1.595` días `DESC`, `lat = 1` sin re-optimizar): **`+4,28 %/año`, `vol 4,48 %`, `Sharpe +0,955`**, **`MaxDD -7,04 %`**, **`early/late +0,744 / +1,112`** (frente a `IBS_ES +0,126` y `PANICO_ES +0,353` en el mismo tramo). En `2006–2026-09` (`FUT06_EQ4_FIXED`, `3.082` días `DESC`): **`+4,72 %/año`, `Sharpe +0,904`, `MaxDD -8,28 %`, `ea/la +0,997 / +0,819`**; con `VT20`: **`Sharpe +0,931`, `MaxDD -5,04 %` (`-39 %`)**.

Variantes miradas: `7` controles incondicionales + `2` cortes de cartera (`FIXED` vs `VT20`, `4` y `5` piernas) con `0` parámetros re-optimizados. Colab CPU estándar: `31,0 s`, `0` sesiones activas.

---

## 1. Controles incondicionales de Ronda C (Welch vs días `DESC` sin señal, no solapados)

| Señal | `h` | `n_sig` | `sig_bps` | `ctrl_bps` | **`excess_bps`** | **`t_excess`** | `ea / la excess` | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---|---|
| `VIX3M_CONTANGO_LONG NQ` | `5d` | `208` | `+33,8` | `+42,0` | **`-8,2`** | `-0,40` | `-8,3 / -7,2` | **DESCARTADA** (deriva `NQ`) |
| `VIX3M_CONTANGO_LONG NQ` | `10d` | `132` | `+58,2` | `+83,1` | **`-24,9`** | `-0,61` | `-11,8 / -42,6` | **DESCARTADA** (deriva `NQ`) |
| `VXN_MINUS_VIX_REL NQ-ES` | `5d` | `86` | `+32,9` | `+12,0` | `+20,9` | `+1,58` | `+35,1 / -2,2` | **DEGRADADA** (no gastar `REP`) |
| `VXN_MINUS_VIX_REL NQ-ES` | `10d` | `65` | `+35,6` | `+29,1` | `+6,6` | `+0,32` | `+7,2 / +4,9` | **DEGRADADA** |
| **`VIX9D_BACK_LONG_XAU`** | `1d` | `199` | **`+29,2`** | **`+0,2`** | **`+29,0`** | **`+2,09`** | **`+20,2 / +41,7`** | **`EN_SEGUIMIENTO`** (refugio real) |
| `VIX9D_BACK_LONG_XAU` | `3d` | `98` | `+46,5` | `+1,4` | `+45,1` | `+1,53` | `+58,1 / +28,1` | Positiva, menor `t` |
| `VIX9D_BACK_LONG_XAU` | `5d` | `72` | `+52,9` | `+20,7` | `+32,2` | `+0,85` | `+53,2 / +5,1` | Sin potencia |

---

## 2. Carteras swing (`DESC`, `lat = 1` apertura siguiente)

### A. Futuros `2006–2026-09` (`3.082` días `DESC`)

| Serie / Cartera | Activo % | Ret/año | Vol/año | **Sharpe** | **MaxDD** | `ea / la Sharpe` |
|---|---:|---:|---:|---:|---:|---|
| `S3_ES` | `16,3 %` | `+4,67 %` | `6,84 %` | `+0,682` | `-15,39 %` | `+0,73 / +0,64` |
| `S3_NQ` | `15,3 %` | `+5,57 %` | `8,05 %` | `+0,692` | `-10,56 %` | `+1,31 / +0,30` |
| `S1_YM_VXD` | `13,5 %` | `+6,04 %` | `7,42 %` | **`+0,814`** | `-9,58 %` | `+0,78 / +0,87` |
| `S1_NQ_VXN` | `12,6 %` | `+2,61 %` | `8,89 %` | `+0,293` | `-25,74 %` | `+0,06 / +0,54` |
| `IBS_ES` *(ref.)* | `33,0 %` | `+7,40 %` | `9,75 %` | `+0,759` | `-18,31 %` | `+1,29 / +0,13` |
| **`EQ4_FIXED`** | `35,7 %` | **`+4,72 %`** | `5,22 %` | **`+0,904`** | **`-8,28 %`** | **`+1,00 / +0,82`** |
| **`EQ4_VT20`** | `35,7 %` | `+3,22 %` | `3,46 %` | **`+0,931`** | **`-5,04 %`** | **`+1,19 / +0,71`** |
| **`50% EQ4 + 50% IBS`** | `52,4 %` | **`+6,06 %`** | `6,26 %` | **`+0,968`** | **`-6,76 %`** | `+1,39 / +0,49` |

### B. `5` piernas `2016–2026-09` (`1.595` días `DESC`, incluye `XAUUSD + GVZ`)

| Serie / Cartera | Activo % | Ret/año | Vol/año | **Sharpe** | **MaxDD** | `ea / la Sharpe` |
|---|---:|---:|---:|---:|---:|---|
| `S1_XAU_GVZ` | `29,4 %` | `+4,07 %` | `6,71 %` | `+0,606` | `-9,17 %` | `+0,20 / +0,88` |
| `IBS_ES` *(ref.)* | `33,3 %` | `+1,06 %` | `8,41 %` | `+0,126` | `-16,08 %` | `-0,28 / +0,41` |
| `PANICO_ES` *(ref.)* | `7,3 %` | `+2,83 %` | `8,01 %` | `+0,353` | `-13,28 %` | `-0,10 / +0,70` |
| **`EQ5_FIXED`** | `53,3 %` | **`+4,28 %`** | `4,48 %` | **`+0,955`** | **`-7,04 %`** | **`+0,74 / +1,11`** |
| `EQ5_VT20` | `53,3 %` | `+2,67 %` | `3,15 %` | `+0,848` | **`-5,00 %`** | `+0,72 / +0,95` |

*(Nota sobre `VT20`: en futuros `2006–2026`, `VT20` mejora Sharpe `+0,904 → +0,931` y recorta MaxDD `-39 %`; al incluir `XAU+GVZ` en `2016–2026`, sigue recortando MaxDD `-29 %`, pero baja Sharpe de `+0,955 → +0,848` porque escala a la baja durante picos de volatilidad en oro/YM, en línea con `F-VOL-TARGET-20D-INDICES-S3`.)*

## 3. Matriz de correlación diaria (`DESC` `2016–2026-09`)

| | `S3_ES` | `S3_NQ` | `S1_YM_VXD` | `S1_NQ_VXN` | `S1_XAU_GVZ` | `IBS_ES` | `PANICO_ES` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `S3_ES` | `1,000` | `0,598` | `0,196` | `0,219` | **`0,009`** | `0,233` | `0,101` |
| `S3_NQ` | `0,598` | `1,000` | `0,177` | `0,217` | **`0,038`** | `0,254` | `0,122` |
| `S1_YM_VXD` | `0,196` | `0,177` | `1,000` | `0,287` | **`0,009`** | **`0,089`** | `0,185` |
| `S1_NQ_VXN` | `0,219` | `0,217` | `0,287` | `1,000` | **`0,028`** | `0,139` | `0,093` |
| **`S1_XAU_GVZ`** | **`0,009`** | **`0,038`** | **`0,009`** | **`0,028`** | `1,000` | **`0,052`** | **`0,019`** |
| `IBS_ES` | `0,233` | `0,254` | `0,089` | `0,139` | `0,052` | `1,000` | **`0,516`** |

## 4. Decisión para una sola lectura futura (`REP`)
Si Nico decide gastar `REP` (sin tocar `HOLDOUT`), la **mejor canasta congelada candidata** no es ninguna señal de `Ronda C` sino **`EQ5_FIXED` (`S3_ES + S3_NQ + S1_YM_VXD + S1_NQ_VXN + S1_XAU_GVZ`, o `EQ4_FIXED` en futuros + `S1_XAU_GVZ`)**, por su casi nula correlación con `IBS_ES`/`PANICO_ES` y estabilidad `2006–2026`. **Pendiente autorización explícita de Nico antes de leer `REP`.**
