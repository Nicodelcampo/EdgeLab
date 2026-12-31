# Cartera global congelada `SCHERMAN_S3 + S1` (sin cherry-picking) — `DESC` `2016–2026-09`

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: cartera swing multi-activo (`72,2–76,4 %` de días con alguna pierna activa; `swing_prop` / capital propio).
Lectura en dos preguntas:
- **Pregunta 1 (¿incluir los `10` índices globales sin cherry-picking —incluyendo `CHEIDXCHF`— mejora a `EQ5_REF` de Ronda D?):** **SÍ, de forma contundente.** **`GLOBAL_50S3_50S1_C3`** (`50 %` los `10` índices `S3` incl. `CHE` + `50 %` `S1` `YM+VXD, NQ+VXN, XAU+GVZ`) sube el Sharpe de `+1,099` (`EQ5_REF`) a **`+1,377`**, baja volatilidad `4,57 % → 3,36 %`, recorta MaxDD `-6,40 % → -5,19 %`, logra **`10/11` años positivos**, **peor año `-0,29 %`** y **`ea/la Sharpe +1,28 / +1,48`**. Con `XAG+GVZ` incluido (`GLOBAL_50S3_50S1_C4`): **`+5,20 %/año`, `Sharpe +1,291`, `MaxDD -4,05 %`, `Calmar 1,29`, `ea/la +0,96 / +1,53`**.
- **Pregunta 2 (¿la pata fuera de EE. UU. y los metales realmente diversifican sin depender de `VT20`?):** **SÍ.** `S3_NON_US_ALL6` (`AUS/CHE/ESP/EUS/FRA/JPN`, incl. `CHE`) gana sola **`+3,55 %/año`, `Sharpe +0,818`, `9/11` años positivos (`ea/la +1,42 / +0,66`)** con correlación **`0,069`** contra `S1_EQ` y **`0,278`** contra `S3_US`. `S1_METALS` (`XAU+GVZ, XAG+GVZ`) tiene correlación **`0,006` contra `S1_EQ`, `0,041` contra `S3_US`, `0,052` contra `IBS_ES` y `0,017` contra `PANICO_ES`**. En esta cartera ya diversificada (`vol 3,4–4,0 %`), `VT20` baja levemente Sharpe (`+1,291 → +1,166`) y sube MaxDD (`-4,05 % → -6,49 %`): **no hace falta `VT20` encima**.

Variantes miradas: `12` comparaciones fijas (`0` parámetros re-optimizados, `lat = 1` apertura siguiente, `1.548` días `DESC` comunes `2016-01-04..2026-09-30`). Colab CPU estándar: `53,2 s`, `0` sesiones activas.

---

## 1. Desempeño comparado (`DESC` `2016-01-04..2026-09-30`, `1.548` días)

| Cartera / Benchmark | Activo % | Ret/año | Vol/año | **Sharpe** | **MaxDD** | **Calmar** | Años `+` | Peor año | `ea / la Sharpe` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `BENCH_IBS_ES` | `33,3 %` | `+0,23 %` | `8,41 %` | `+0,028` | `-17,83 %` | `0,01` | `6/11` | `-6,22 %` | `-0,40 / +0,31` |
| `BENCH_PANICO_ES` | `7,2 %` | `+2,44 %` | `8,01 %` | `+0,305` | `-14,69 %` | `0,17` | `3/11` | `-4,40 %` | `-0,17 / +0,66` |
| `EQ5_REF_RONDA_D` | `54,9 %` | `+5,02 %` | `4,57 %` | `+1,099` | `-6,40 %` | `0,79` | `10/11` | `-0,72 %` | `+0,80 / +1,32` |
| `S3_GLOBAL_ALL10` *(incl. `CHE`)* | `52,0 %` | `+3,17 %` | `3,82 %` | `+0,829` | `-5,46 %` | `0,58` | `8/11` | `-0,97 %` | `+1,03 / +0,76` |
| `S3_GLOBAL_EX_CHE` *(sensib.)* | `51,0 %` | `+3,50 %` | `3,90 %` | `+0,898` | `-4,47 %` | `0,78` | `8/11` | `-0,68 %` | `+0,91 / +0,92` |
| **`S3_NON_US_ALL6`** *(incl. `CHE`)* | `40,2 %` | **`+3,55 %`** | `4,34 %` | **`+0,818`** | `-7,94 %` | `0,45` | `9/11` | `-0,80 %` | `+1,42 / +0,66` |
| `S1_CORE4_INCL_XAG` | `54,8 %` | `+7,24 %` | `6,41 %` | `+1,129` | `-6,99 %` | `1,03` | `10/11` | `-1,85 %` | `+0,53 / +1,51` |
| `S1_CORE3_YM_NQ_XAU` | `44,8 %` | `+6,09 %` | `4,73 %` | `+1,288` | `-7,60 %` | `0,80` | `8/11` | `-0,59 %` | `+0,92 / +1,56` |
| **`GLOBAL_50S3_50S1_C4`** | `76,4 %` | **`+5,20 %`** | `4,03 %` | **`+1,291`** | **`-4,05 %`** | **`1,29`** | **`10/11`** | `-1,20 %` | **`+0,96 / +1,53`** |
| **`GLOBAL_50S3_50S1_C3`** | `72,2 %` | **`+4,63 %`** | **`3,36 %`** | **`+1,377`** | `-5,19 %` | `0,89` | **`10/11`** | **`-0,29 %`** | **`+1,28 / +1,48`** |
| `GLOBAL_50S3_50S1_VT20` | `76,4 %` | `+6,18 %` | `5,29 %` | `+1,166` | `-6,49 %` | `0,95` | `10/11` | `-3,63 %` | `+0,86 / +1,39` |
| `GLOBAL_70_IBS_30` | `82,5 %` | `+3,71 %` | `4,20 %` | `+0,885` | `-4,81 %` | `0,77` | `10/11` | `-2,65 %` | `+0,32 / +1,24` |

## 2. Correlación diaria entre bloques (`DESC` `2016–2026-09`)

| | `S3_US` | `S3_NON_US` | `S1_EQ` | `S1_METALS` | `IBS_ES` | `PANICO_ES` |
|---|---:|---:|---:|---:|---:|---:|
| `S3_US` | `1,000` | `0,278` | `0,296` | **`0,041`** | `0,274` | `0,100` |
| `S3_NON_US` | `0,278` | `1,000` | **`0,069`** | `0,116` | `0,199` | `0,310` |
| `S1_EQ` | `0,296` | **`0,069`** | `1,000` | **`0,006`** | `0,150` | `0,172` |
| **`S1_METALS`** | **`0,041`** | `0,116` | **`0,006`** | `1,000` | **`0,052`** | **`0,017`** |
| `IBS_ES` | `0,274` | `0,199` | `0,150` | `0,052` | `1,000` | `0,503` |

## 3. Conclusión y siguiente paso
- **`PISTA_VIVA` principal de la sesión nocturna:** **`GLOBAL_50S3_50S1_C3`** (`Sharpe +1,377, peor año -0,29 %`) y **`GLOBAL_50S3_50S1_C4`** (`Sharpe +1,291, MaxDD -4,05 %, Calmar 1,29`) — **cero cherry-picking** y **cero parámetros re-optimizados**.
- **Pendiente autorización explícita de Nico** antes de gastar una única lectura de **`REP`** (dejando `HOLDOUT` sellado intacto).
