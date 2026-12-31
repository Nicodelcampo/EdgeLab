# Respuesta: ticks de Forex y oro al contado (2026-12-30)

Estado: RESPUESTA PARCIAL (inventario completo + Paso 2a/2b/2c ejecutado sobre lo ya subido + estrategias JForex listas para Tanda 1; pendiente decisión/descarga local por espacio en disco).
Rama: `gemini/ticks-forex-y-binarias-20261230`.

## 1. Inventario verificado en Kaggle (privado, corte `< 2026-10-01`)

| Símbolo | Dataset Kaggle (`nicolasbuttaro/...`) | Archivo(s) | Cobertura verificada | Tamaño | Faltante para Tanda 1 (`2018-01..2026-09`) |
|---|---|---|---|---:|---|
| **`USDJPY`** | `edgelab-dukascopy-usdjpy-2016-2022` + `edgelab-dukascopy-6j-usdjpy` | `USDJPY_ticks_2016..2022.parquet` + `USDJPY_ticks.parquet` | **`2016-01 .. 2026-09`** (`1.610` días `DESC`) | `3,56 GB` | **NADA** (completo) |
| **`XAUUSD`** | `edgelab-dukascopy-xauusd-ticks-m1` | `XAUUSD_ticks.parquet` | **`2022-07 .. 2026-09`** (`51` meses, **`0` faltantes**, `258,5 M` ticks) | `2,68 GB` | `2018-01-01 .. 2022-06-30` |
| **`EURUSD`** | `edgelab-dukascopy-6e-eurusd` | `EURUSD_ticks.parquet` | **`2023-01 .. 2026-09`** (`543` días `DESC`) | `0,88 GB` | `2018-01-01 .. 2022-12-31` |
| **`GBPUSD`** | `edgelab-dukascopy-6b-gbpusd` | `GBPUSD_ticks.parquet` | **`2023-01 .. 2026-09`** (`544` días `DESC`) | `0,94 GB` | `2018-01-01 .. 2022-12-31` |

- **Nota de calidad:** en `XAUUSD` (`calidad.json`) **no faltan meses** dentro de `2022-07 .. 2026-09` (`51/51` meses continuos).
- **Otros pares (Tanda 2 y 3):** `AUDUSD, USDCAD, USDCHF, NZDUSD, EURJPY, GBPJPY, XAGUSD, EURGBP, AUDJPY, EURCHF` no tienen ticks en Kaggle todavía (sólo M1 en `edgelab-dukascopy-m1-20261222`).

## 2. Alerta de disco (Regla 4 del pedido)
- Esta máquina **no tiene unidad `E:\`** — sólo **`C:\`** (`236,94 GB` totales).
- Antes de la limpieza aprobada por Nico, `C:` tenía `14,60–18,20 GB` libres (debajo del mínimo de `50 GB`). Tras borrar los grupos A y B aprobados + cachés de Chrome (protegiendo `HOLDOUT_SELLADO`, `worktree_cloud`, `JForex4\Strategies`, `NinjaTrader.sqlite` y perfil de Chrome; se salteó `OneDrive\...\db\minute` para evitar hidratación de nube), `C:` quedó en **`40,06 GB` libres**. Ver `RESPUESTA_ANTIGRAVITY_2026-12-30.md`.
- **Implicación operativa:** `GBPUSD_PRUEBA` ya terminó OK (`32 s`, `700.557` ticks) y fue validado end-to-end con `tools/ticks_forex.py` (ver sección 3b). Las 3 descargas de Tanda 1 siguen activas en paralelo al control `+60 min` (`EURUSD 318 bins / 0,79 GB` hasta `2019-01-06`; `GBPUSD 368 bins / 0,97 GB`; `XAUUSD 329 bins / 1,11 GB` hasta `2019-01-20`; `C:` `33,54 GB` libres, proyección `~13–14,5 GB` crudos / `~3,5–4 h` restantes). Al terminar cada símbolo, armar `s1_*.parquet` + `ticks_*.parquet` + `MANIFIESTO.json`, subir privado a `edgelab-forex-s1-20261230` / `edgelab-forex-ticks-20261230` y borrar `.bin` tras confirmar `ready`.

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
