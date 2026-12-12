# Cobertura de Dukascopy contra lo que ya está en Kaggle (2026-12-11, item 11 del plan)

**Estado:** sondeo indirecto. Desde la nube de Claude el datafeed de Dukascopy (`datafeed.dukascopy.com`, `www.dukascopy.com`)
está bloqueado por la red de la sesión, como ya pasó el 2026-11-27. Las fechas de inicio de abajo salen de los metadatos públicos de
instrumentos de `dukascopy-node` (archivo JSON de terceros en GitHub, 1.499 instrumentos, leído el 2026-12-11), **no** de pedir archivos
al datafeed. Para confirmarlas hay que correr `tools/dukascopy_sondeo_cobertura.py` en la PC de Nico (ver al final).

Lo que hay en Kaggle sale del inventario del mismo día (`INVENTARIO_KAGGLE.md`, 57 datasets; los sellados no se abrieron).
Todo pedido de datos se corta en 2026-09-30 (frontera del holdout, HOLDOUT-A3).

## 1. Instrumentos del item 11

| Instrumento | M1 en Dukascopy desde (metadatos) | En Kaggle | Hueco M1 que se podría bajar |
|---|---|---|---|
| DEUIDXEUR (DAX) | 2013-09-30 | `edgelab-dukascopy-deuidxeur` ticks + M1 2016 → 2026-09; `edgelab-sqx-m1` CSV M1 (desde ~2014-07 según `FACTORES_CON_VENTAJA.md`) | 2013-09-30 → 2014-06 (unos 9 meses) |
| JPNIDXJPY (Nikkei) | 2011-09-18 | `edgelab-sqx-m1` CSV M1 (desde ~2014-07); H1 en `edgelab-sqx-barras` | 2011-09-18 → 2014-06 (unos 2 años y 9 meses) |
| GBRIDXGBP (FTSE) | 2011-09-18 | `edgelab-sqx-m1` CSV M1 (desde ~2014-07); H1 en `edgelab-sqx-barras` | 2011-09-18 → 2014-06 |
| EUSIDXEUR (EuroStoxx 50) | 2014-06-01 | `edgelab-sqx-m1` CSV M1 (desde ~2014-07) | prácticamente nada |
| FRAIDXEUR (CAC 40) | 2011-09-18 | no está | todo: 2011-09-18 → 2026-09-30 |
| HKGIDXHKD (Hang Seng) | 2013-06-03 | no está | todo: 2013-06-03 → 2026-09-30 |
| AUSIDXAUD (ASX 200) | 2014-06-01 | no está | todo: 2014-06-01 → 2026-09-30 |
| USDJPY | 2003-05-04 | `edgelab-dukascopy-6j-usdjpy` y `edgelab-dukascopy-usdjpy-2016-2022` (ticks + M1); `edgelab-sqx-m1` | 2003 → 2015 si se quisiera más historia |
| EURJPY, GBPJPY, CHFJPY | 2003-08-03 | sólo D1 (si están entre los 27 símbolos de `edgelab-sqx-barras`) | todo en M1 |
| AUDJPY | 2003-11-30 | ídem | todo en M1 |
| CADJPY | 2004-10-25 | ídem | todo en M1 |
| NZDJPY | 2006-01-02 | ídem | todo en M1 |
| SGDJPY, HKDJPY | 2007-03-13 | no | todo en M1 (poco líquidos) |
| ZARJPY, MXNJPY | 2007-06-04 | no | todo en M1 (poco líquidos) |
| NOKJPY, SEKJPY | 2024-05-15 | no | historia corta, no sirven para desarrollo |

Otros índices de referencia, ya cubiertos en Kaggle (`edgelab-dukascopy-*`): USATECHIDXUSD y USA500IDXUSD desde 2011-09-18,
USA30IDXUSD desde 2013-09-30, USSC2000IDXUSD desde 2018-08-08. Dukascopy también lista índices de Suiza, China, España, Italia,
Países Bajos, Polonia, Singapur y Sudáfrica, el índice dólar y cruces de JPY con CNH, CZK, DKK, PLN, RON, SAR, THB, TRY, ILS, AED,
oro y plata.

## 2. Qué conviene bajar primero (si se decide bajar)
1. **Francia, Hong Kong y Australia M1 completos**: son los únicos índices del item 11 que no están en ningún formato. Sirven para
   repetir la prueba de T/R/Z en índices extranjeros que el 2026-11-27 dio EN_CONTRA con HistData (t −4,57) con una fuente más limpia.
2. **Cruces de JPY principales (EURJPY, GBPJPY, AUDJPY, CADJPY, CHFJPY, NZDJPY) en M1**: hoy sólo hay USDJPY en M1.
3. **Extender DAX a 2013-09 y Nikkei/FTSE a 2011-09**: suma años de desarrollo a series que ya existen.

En DAX, Francia, FTSE y Nikkei los metadatos dan ticks recién desde 2013-01-01: las velas M1 anteriores existen pero no se pueden
reconstruir desde ticks. Las fechas de metadatos marcan desde cuándo existe el instrumento, no la calidad: el sondeo cuenta minutos con volumen por trimestre
para ver si los primeros años son ralos.

## 3. Cómo confirmar en la PC de Nico
```
python tools/dukascopy_sondeo_cobertura.py
```
Pide pocos archivos diarios por instrumento (búsqueda binaria del primer día con velas y un miércoles por trimestre), no baja series y no
pide nada desde 2026-10-01. Escribe `docs/research/dukascopy_cobertura_20261211/sondeo_<fecha>.csv`. Para bajar las series después, el
descargador es `tools/dukascopy_velas_m1.py`; hay que agregar el divisor de precio de cada instrumento nuevo a `PUNTO`. Los metadatos no traen ese divisor:
los índices y USDJPY del repo usan 1.000; para cada instrumento nuevo hay que confirmarlo comparando un día con una cotización conocida.
