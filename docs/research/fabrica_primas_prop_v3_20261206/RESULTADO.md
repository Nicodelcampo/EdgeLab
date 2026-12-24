# FABRICA_PRIMAS_PROP_V3: Tanda 3 de Primas Ortogonales sin Sesgo Equity (resultado, 2026-12-06)

Estado: RESULTADO — Etapa EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, veredicto **`NO_CONFIRMA`**, corrida `83.1s`). **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**

> **AFECTADO por K73 (2026-12-21)**: las columnas FOMC de us_market_events_calendar_2006_2026.parquet traen reuniones no programadas (5 en is_fomc_day, 18 en is_fomc_statement_day), falta 2012-08-01 en is_fomc_day y 8 anuncios de 2011–2012 salieron a las 12:30, antes de la salida de 13:55; se conocía desde el 2026-11-28 y sólo se había corregido en tools/pre_fomc_limpio_20261127.py. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. Resuelto: 2026-12-21: fuente única edgelab/calendario_fomc.py; sdk.datos.cargar_calendario_eventos corrige las columnas; tests/test_calendario_fomc.py impide leer la columna cruda. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

> **AFECTADO por K71 (2026-12-09)**: fabrica_primas_prop.cargar_cme_d1_limpio armaba D1 de CME sin ajuste de roll (vía m1_largo.cargar, invisible para la búsqueda del nombre de archivo); sensibilidad chica en DESC+REP (canasta 1,136 → 1,123). Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. Resuelto: 2026-12-09: cargador ajusta por razón; primas_holdout_a6 mide la versión ajustada. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

## 1. Tamizado Ortogonal Tanda 3 (`2011–2026-09`)

Criterio causal en `DESC`: `Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25` y `|corr_normal_DESC| <= 0,30` contra `Carril2_Sell16`.

| Familia V3 | Banda | `DESC Sh` | `DESC Sh 2x` | `REP Sh` | `DR Sh` (`t`) | `% meses +` | `p_placebo` | `corr DESC` / `DR` / `cola 5%` | Pasa |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `FAM_CURVA_TASAS_STEEPENER` | `C4_DESCARTE` | `-0.628` | `-0.922` | `-0.615` | **`-0.625`** (`-2.14`) | `38.3%` | `0.9608` | `0.003` / `-0.0189` / **`0.0115`** | NO |
| `FAM_COMMOD_XSEC_MOM` | `C4_DESCARTE` | `-0.028` | `-0.062` | `-1.047` | **`-0.246`** (`-0.84`) | `44.0%` | `0.6471` | `-0.0267` / `-0.037` / **`-0.0335`** | NO |
| `FAM_METALES_RATIO_MACRO` | `C4_DESCARTE` | `-0.164` | `-0.24` | `-0.305` | **`-0.195`** (`-0.67`) | `39.0%` | `0.6275` | `-0.0244` / `-0.0398` / **`-0.0722`** | NO |
| `FAM_EVENTOS_FOMC_DRIFT` | `C1_ALTA` | `0.475` | `0.313` | `0.328` | **`0.446`** (`1.51`) | `37.6%` | `0.0588` | `0.1539` / `0.1402` / **`0.0169`** | **SI** |
| `FAM_SECTORES_XSEC_MOM` | `C4_DESCARTE` | `-0.345` | `-0.364` | `-0.076` | **`-0.287`** (`-0.97`) | `48.9%` | `0.8431` | `0.1165` / `0.1047` / **`0.014`** | NO |

## 2. Prueba 1: `CANASTA_V3_NUEVAS_DR` (`2011–2026-09 DESC+REP`)

- **Sobreviven el tamiz ortogonal `DESC`:** `1/5` (FAM_EVENTOS_FOMC_DRIFT).
- **Canasta V3 `1x`:** Sharpe **`0.439` (`t = 1.51`, `q_BH = 0.06611`)** | `% meses + = 37.6%` | racha `10m` | `MDD@10% = -17.16%` | `p_placebo = 0.0784`.
- **Estrés `2x`:** Sharpe **`0.276`** | `corr_cola_izq_5% = 0.0214`.

## 3. Prueba 2: `CARTERA_MAESTRA_PROP_V3` (`2020–2026-09 DESC+REP`)

- **Diversificación efectiva (`N_eff`):** **`5.33`** (vs `4.56` de `MAESTRA_V2`) | Empírico puro: Sh **`1.843`** (`q_BH = 5e-05`).

| Cartera (`Base_10x` calibrada en vivo) | `Sh vivo` | `% meses +` | Racha | `FTMO 100K sd_750 EV/m` (`P(cob)` / `Q_DLL`) | Mejor `FTMO EV/m` | `Lucid 50K sd_400 EV/m` (`p_ganar`) | `Lucid 150K sd_600` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`A_Solo_Carril2`** | **`0.5`** | **`61.7%`** | `3m` | `$174/m` (`0.314` / `0.571`) | **`$266/m`** (`sd_1250`) | `$65/m` (`0.161`) | `$74/m` |
| **`D_Hibrida_70_30`** | **`0.766`** | **`61.7%`** | `4m` | `$312/m` (`0.480` / `0.312`) | **`$600/m`** (`sd_1250`) | `$149/m` (`0.246`) | `$115/m` |
| **`CARTERA_MAESTRA_V1`** | **`0.815`** | **`65.0%`** | `4m` | `$331/m` (`0.545` / `0.252`) | **`$505/m`** (`sd_1250`) | `$144/m` (`0.252`) | `$108/m` |
| **`CARTERA_MAESTRA_V2`** | **`0.812`** | **`61.7%`** | `4m` | `$309/m` (`0.514` / `0.320`) | **`$584/m`** (`sd_1250`) | `$162/m` (`0.276`) | `$111/m` |
| **`CARTERA_MAESTRA_V3`** | **`0.863`** | **`63.3%`** | `4m` | `$300/m` (`0.444` / `0.500`) | **`$565/m`** (`sd_1250`) | `$161/m` (`0.267`) | `$119/m` |

**Aporte al referente:** consolida la Tanda 3 sin sesgo direccional equity (`|corr_normal_DESC| <= 0,30`), elevando `N_eff` a `5.33` y evaluando el compromiso `Q_DLL` vs `EV/mes` frente a `CARTERA_MAESTRA_V2` (`veredicto=NO_CONFIRMA`).
