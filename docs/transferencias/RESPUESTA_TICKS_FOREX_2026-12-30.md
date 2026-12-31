# Respuesta: ticks de Forex y oro al contado (2026-12-30)

Estado: **TANDA 1 COMPLETA** (`2018-01 .. 2026-09` completos en `EURUSD`, `GBPUSD`, `XAUUSD` y `USDJPY`; `505.567.248` ticks empaquetados con **`0` errores** y subidos privados a Kaggle; limpieza local completada).
Rama: `gemini/ticks-forex-y-binarias-20261230`.

## 1. Inventario verificado en Kaggle (privado, corte `< 2026-10-01`)

| Símbolo | Dataset(s) Kaggle (`nicolasbuttaro/...`) | Archivo(s) | Cobertura verificada | Tamaño | Faltante para Tanda 1 (`2018-01..2026-09`) |
|---|---|---|---|---:|---|
| **`USDJPY`** | `edgelab-dukascopy-usdjpy-2016-2022` + `edgelab-dukascopy-6j-usdjpy` | `USDJPY_ticks_2016..2022.parquet` + `USDJPY_ticks.parquet` | **`2016-01 .. 2026-09`** (`1.610` días `DESC`) | `3,56 GB` | **NADA** (completo) |
| **`XAUUSD`** | `edgelab-forex-xauusd-ticks-1822-20261230` + `edgelab-forex-s1-20261230` (v3) + `edgelab-dukascopy-xauusd-ticks-m1` | `XAUUSD/s1_201801..202207.parquet` (`55 m`) + ticks `2018-01..2026-09` | **`2018-01 .. 2026-09`** (`210,3 M` ticks `18–22` + `258,5 M` `22–26`) | `2,41 GB` (`18–22`) + `2,68 GB` (`22–26`) | **NADA** (completo) |
| **`EURUSD`** | `edgelab-forex-eurusd-ticks-1822-20261230` + `edgelab-forex-s1-20261230` (v3) + `edgelab-dukascopy-6e-eurusd` | `EURUSD/s1_201801..202212.parquet` (`60 m`) + ticks `2018-01..2026-09` | **`2018-01 .. 2026-09`** (`141,7 M` ticks `18–22` + `23–26`) | `1,76 GB` (`18–22`) + `0,88 GB` (`23–26`) | **NADA** (completo) |
| **`GBPUSD`** | `edgelab-forex-ticks-20261230` + `edgelab-forex-s1-20261230` (v3) + `edgelab-dukascopy-6b-gbpusd` | `GBPUSD/s1_201801..202212.parquet` (`60 m`) + ticks `2018-01..2026-09` | **`2018-01 .. 2026-09`** (`153,6 M` ticks `18–22` + `23–26`) | `1,86 GB` (`18–22`) + `0,94 GB` (`23–26`) | **NADA** (completo) |

- **Manifiestos exactos Tanda 1 (`docs/transferencias/manifiestos_tanda1/`, `0` `desordenados`, `0` `puntas_invalidas` en los 3):**
  - `GBPUSD_1822_MANIFIESTO.json`: `153.557.880` ticks, `60` meses (`20180101..20221230`), `sin_datos=[20210101]`.
  - `XAUUSD_1822_MANIFIESTO.json`: `210.262.114` ticks, `55` meses (`20180102..20220701`; `202207` son `4.071` ticks del rollover CME del `2022-06-30`), `12` feriados (`Good Friday / Navidad / Año Nuevo`).
  - `EURUSD_1822_MANIFIESTO.json`: `141.747.254` ticks, `60` meses (`20180101..20221230`), `sin_datos=[20210101]`.
- **`nicolasbuttaro/edgelab-forex-s1-20261230` (v3, `178` archivos verificados):** `EURUSD` (`60` `s1` + manifiesto), `GBPUSD` (`60` `s1` + manifiesto) y `XAUUSD` (`55` `s1` + manifiesto).
- **Otros pares (Tanda 2 y 3):** `AUDUSD, USDCAD, USDCHF, NZDUSD, EURJPY, GBPJPY, XAGUSD, EURGBP, AUDJPY, EURCHF` no tienen ticks en Kaggle todavía (sólo M1 en `edgelab-dukascopy-m1-20261222`).

## 2. Estado de disco tras cierre de Tanda 1
- Esta máquina **no tiene unidad `E:\`** — sólo **`C:\`** (`236,94 GB` totales).
- Tras confirmar `ready` (y los `178` archivos en `s1` v3) en Kaggle, se borraron los `.bin` crudos de `GBPUSD`, `XAUUSD` y `EURUSD` (`EUR_BINS_LEFT=0`) más las 5 carpetas de staging (`forex_tanda1_stage`, `kaggle_stage_s1`, `kaggle_stage_ticks`, `kaggle_stage_xau_tmp`, `kaggle_stage_eur_tmp`): **`+12,39 GB` liberados en la limpieza final**, dejando **`C:` con `24,93 GB` libres**.
- *(Se conservaron intactos `HOLDOUT_SELLADO`, `GBPUSD/ticks_prueba_202403` [21 MB], `worktree_cloud`, `JForex4\Strategies` y `NinjaTrader.sqlite`.)*
- **Capacidad para Tanda 2 (`2023-01..2026-09`):** `EURJPY`, `GBPJPY` y `AUDUSD` (~`2,5–3,5 GB` crudos c/u) entran cómodamente en paralelo manteniendo `> 12 GB` libres, o de a `2` si se quiere mayor margen.

## 3. Estrategias JForex 4 preparadas (`C:\Users\nicoc\JForex4\Strategies\`)
Todas derivadas de la plantilla verificada `HD_HOLDOUT_TICKS_7.java` (`onlyM1=false`, `writeBin=true`, `writeCsv=false`, `outDir = C:\EdgeLab\dukascopy_desarrollo`, corte `<= 2026-09-30`, sintaxis balanceada y sin `getTimeOfFirstCandle`):

- **Prueba corta (primero):** `HD_FX_TICKS_GBPUSD_PRUEBA.java` (`GBPUSD`, `2024-03-04 .. 2024-03-15`).
- **Tanda 1 (huecos exactos `2018–2022`):** `HD_FX_TICKS_EURUSD_1822.java`, `HD_FX_TICKS_GBPUSD_1822.java`, `HD_FX_TICKS_XAUUSD_1822.java` (`2018-01-01..2022-06-30`).
- **Tandas 2 y 3 (ya preparadas para después):** `HD_FX_TICKS_AUDUSD.java`, `USDCHF`, `USDCAD`, `NZDUSD`, `EURJPY`, `GBPJPY`, `EURGBP` (`2023-01-01..2026-09-30`). *(Los duplicados obsoletos `EURUSD_1922` y `GBPUSD_1922` se eliminaron.)*

## 3b. Validación end-to-end `GBPUSD_PRUEBA` (`tools/ticks_forex.py`, 2024-03-04..2024-03-15)
Corrida limpia sobre los 11 `.bin` descargados por JForex (copia temporal borrada al terminar):
- **Calidad (`MANIFIESTO.json`):** `700.557` ticks, `11` sesiones (`20240304..20240315`), `sin_datos: []`, `desordenados: 0`, `puntas_invalidas: 0`, `bid_min: 1,26555`, `bid_max: 1,28934`.
- **Pesos y tiempos:** `.bin` **`21,38 MB`** (`32 s` de descarga) → `ticks_202403.parquet` **`7,90 MB`** (`8.088,04 KB`, `12,1 B/tick`, ratio `0,37×`), `s1_202403.parquet` **`4,89 MB`** (`5.006,05 KB`, ratio `0,23×`), `MANIFIESTO.json` `0,74 KB`. Armado local: `170,31 s` (bajo contención I/O de 3 descargas JForex paralelas).
- **SHA-256:** `ticks` `475f33ef3b8e8f1d4377a0607bb05fff65306f5c17d053323a9662af540f4ade` | `s1` `b0adb3c36b9f995d3d933c4b4a9e2ef1b82a4e2a61243b6c50d8870802a76e2e`.
- **Proyección Tanda 1 (huecos `2018–2022` de `EURUSD`, `GBPUSD`, `XAUUSD`):** `~13–14,5 GB` crudos en `.bin` (`~3,5–4 h` restantes al ritmo de `~2,87 GB` en `75 min`) → `~5,0 GB` en `ticks_*.parquet` + `~3,1 GB` en `s1_*.parquet`. Cabe holgado en los `33,54 GB` libres de `C:`.

## 4. Ya medido con los `8,7 GB` existentes (Paso 2a, 2b y 2c)
Ver `docs/research/binarias_ticks_spot_20261230/EXPLORACION.md` y `RESULTADOS.json`:
- **2a:** tabla completa de spread medio (pips y pb) y ticks/min por hora NY (`00..23`) para `EURUSD, GBPUSD, USDJPY, XAUUSD`.
- **2b:** `YEN_PAGO` (`USDJPY 00:55:00 UTC`, `10,75` años `DESC`) con demora `0, 1, 5, 60 s` (Gotobi `h=300 s, lat=1 s`: bruto `+1,53 pb`, neto `+1,12 pb`, `t=+5,53`; `60 s` tarde cae `-43 %`). `GOLD_REOPEN_SEC` (`18:05 NY → 02:00 NY`, `579` sesiones `DESC` `2022-07..2026-07`): spread `2,4–2,8 pb` come `60–900 s` (`-2,44` a `-4,46 pb`); en `TO_0200NY` `0,2 %/0,3 %` da `+3,80/+7,86 pb` (`t=+0,70/+0,96`), cambiando de signo entre meses pares/impares.
- **2c:** binarias `5..300 s` en `5` decimales (empates bajaron de `57–77 %` CME a `17–19 %` en `5 s` y `2–4 %` en `30–60 s`). Todas las continuas mueren en `EUR/GBP/XAU` o bajo `0,25 × spread` en `USDJPY`; sólo `M7_TOKYO_FIX SHORT_GOTOBI` pasa todos los filtros (`h=300 s`, `lat=1 s`: `65,45 %`, `EV_ref=+24,14 %`, `t=+5,66`).
