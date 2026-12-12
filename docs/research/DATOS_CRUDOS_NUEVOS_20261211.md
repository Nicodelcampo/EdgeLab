# Datos crudos nuevos para el generador: Francia, Hong Kong, Australia y cruces del yen (2026-12-11)

Estado: EN CURSO. Cuatro notebooks corriendo en Kaggle; faltan sus resultados y que Nico cree los datasets privados desde cada salida.

Frente 3 del plan de Nico (`docs/research/HANDOFF_PLAN_NICO_20261211.md`). Objetivo: más mercados por clase, para que el generador por
transferencia (PR 205: la transferencia sobrevive dentro de la clase, 5/12, y no entre clases, 0/6) tenga canastas de la misma clase más
grandes. Huecos del inventario de Kaggle: índices de Francia, Hong Kong y Australia; cruces del yen.

Todo corre en Kaggle (cuenta `nicolasbuttaro`), nada en la PC de Nico. Ningún notebook pide, lee ni escribe sesiones fuera de DESC/REP de A5.

## Qué se lanzó

| Notebook (privado) | Fuente | Mercados | Historia | Armador |
|---|---|---|---|---|
| `edgelab-m1-indice-fra` | datafeed de Dukascopy, BID | FRAIDXEUR (CAC 40 CFD) → Equity_EU | sesiones DESC/REP 2016-01 a 2026-08 | `tools/kaggle_datos_crudos_20261211.py fra` |
| `edgelab-m1-indice-hkg` | datafeed de Dukascopy, BID | HKGIDXHKD (Hang Seng CFD) → Equity_Asia | ídem | `... hkg` |
| `edgelab-m1-indice-aus` | datafeed de Dukascopy, BID | AUSIDXAUD (ASX 200 CFD) → Equity_Asia | ídem | `... aus` |
| `edgelab-m1-cruces-yen-hf` | `qleap/dukascopy-ticks-ohlcv` (Hugging Face, MIT) | EURJPY, GBPJPY, AUDJPY, CHFJPY → FX | 39 meses enteros 2020-05 a 2026-02 | `tools/kaggle_espejo_hf_20261211.py` |

Cada notebook deja en `/kaggle/working`: `m1/<SIMBOLO>_m1.parquet` (ts_utc = apertura del minuto en UTC, sesion, particion, o/h/l/c/v),
`PROCEDENCIA.json` (fuente, regla, SHA del código y de cada archivo), `CALIDAD.json`, `VALIDACION.json` y `RESUMEN.json` (sólo agregados).

Pendiente de Nico: la salida de un notebook se vuelve dataset con un clic ("New Dataset" desde el Output del notebook, privado). El puente
de Kaggle de los hilos no puede crear ni subir datasets. Nombres propuestos: `edgelab-dukascopy-fraidxeur`, `-hkgidxhkd`, `-ausidxaud`,
`edgelab-hf-cruces-yen`. Cuando existan, se suman a `tools/datos.py` (`DATASETS`) con su nota de procedencia.

## Avance (se actualiza en cada paso)

- 2026-12-11 23:03 UTC: lanzados `edgelab-m1-indice-fra` (v1), `-hkg` (v1) y `-aus` (v1) en la cuenta principal.
- 2026-12-11 23:36 UTC: lanzado `edgelab-m1-cruces-yen-hf` (v2; la v1 fue un `print` de prueba sin efecto). Validación del desfase
  y del lado contra el datafeed de Dukascopy en 2 días DESC/REP por mes, sin adjuntar datasets privados.
- 2026-12-12 00:40 UTC: CI del PR 214. Lo propio (falta de `Estado:`, catálogo de herramientas, índice de docs) arreglado en f5877349;
  las otras 17 fallas son de la base 586492ce (fallan igual sin este PR).
- 2026-12-12 01:10 UTC: las 4 corridas siguen en marcha. Ninguna se puede retomar si se corta (escriben al final), por eso no se frenan.
  El sondeo viejo `edgelab-m1-sondeo-dukascopy` sigue ocupando un lugar. Las corridas nuevas o repeticiones van a la segunda o tercera
  cuenta, sin adjuntar datasets de la cuenta principal.
- 2026-12-12 01:20 UTC: Nico cortó `edgelab-m1-indice-hkg` y `edgelab-m1-indice-aus` (Kaggle: CANCEL_ACKNOWLEDGED) para dar lugar
  al generador y al banco. Se pierde lo bajado (escriben al final). Se rehacen con el mismo código (SHA c8b75963… y 939a57b2…)
  cuando termine `cruces-yen-hf` o `indice-fra` y quede un lugar libre después; siguen corriendo esos dos.
- 2026-12-12 02:20 UTC: Hong Kong y Australia relanzados en la segunda cuenta de Kaggle (`nicobuttaro`), con el mismo código
  (SHA c8b75963… y 939a57b2…) y sin datasets adjuntos: `nicobuttaro/edgelab-m1-indice-hkg` y `nicobuttaro/edgelab-m1-indice-aus`.
  La salida queda en esa cuenta; los datasets privados se crean ahí y no se comparten entre cuentas sin preguntarle a Nico.
- 2026-12-12 02:45 UTC: la primera versión en `nicobuttaro` se guardó antes de que Nico verificara el teléfono y esa cuenta todavía
  no resolvía nombres (lo comprobó otro hilo con un notebook mínimo), así que probablemente no bajaba nada. Con la cuenta ya verificada
  y la red confirmada, se guardó la versión 2 de los dos notebooks con el mismo código (SHA c8b75963… y 939a57b2…), internet activado
  y sin datasets adjuntos. Esa versión es la que vale.

## Decisiones metodológicas (tomadas según el North Star, sin consultar)

1. **Sólo DESC y REP; el embargo y lo reservado no se piden.** Sesión = fecha de (hora de NY + 6 h), la misma convención que el resto. Un día
   UTC d sólo contiene las sesiones d y d+1; se pide un día si alguna de las dos es DESC/REP y se descartan después los minutos de sesiones
   EMBARGO. Se verificó con `a5_bloque` que ningún día pedido (2003-01-01 a 2026-09-30) toca sesiones reservadas: sólo DESC, REP o EMBARGO.
   El notebook afirma `ts < 2026-09-30 22:00 UTC` y `particion ⊆ {DESC, REP}` antes de escribir.
2. **Índices desde el datafeed directo, BID, desde 2016, de lo nuevo a lo viejo.** El sondeo (`edgelab-m1-sondeo-ritmo`) mostró que el
   datafeed corta entre la mitad y tres cuartos de los pedidos desde Kaggle, con cualquier ritmo (5 s, 2 s, 1 s, 0,3 s). La historia
   completa de 23 mercados (unos 230 mil pedidos) no entra; tres índices BID desde 2016 (unos 2.800 pedidos cada uno) sí, con reintentos,
   6 hilos y plazo de 10,5 h. Se pide de lo más reciente hacia atrás para que, si se acaba el plazo, quede la historia más útil. Un notebook
   por índice para repartir el corte entre sesiones. ASK se deja afuera: duplica los pedidos y el spread de un CFD de índice se modela
   aparte en costos.
3. **Cruces del yen desde la copia de Hugging Face, no desde el datafeed.** Es la misma fuente primaria (ticks de Dukascopy agregados a
   1 minuto) y se baja en segundos. Como cada archivo es un mes UTC entero, sólo se piden los meses cuyos días tocan únicamente sesiones
   DESC/REP/EMBARGO (39 de 72 entre 2020-04 y 2026-03); un mes con días reservados no se baja nunca, aunque eso deje huecos. Se descartan
   2026-04 (incompleto en la copia) y NZDUSD (sólo desde 2025).
4. **Validación de la copia contra la fuente primaria.** EURUSD de la copia contra el datafeed de Dukascopy en dos días DESC/REP por mes
   permitido, probando desfases de -1, 0 y +1 minuto y cierre BID, ASK o medio; se adopta lo que coincide y se aplica a todos los pares.
   Cada cruce se triangula con mayor de la copia × USDJPY del datafeed en esos días. No usa los datasets privados, para que el notebook
   no dependa de compartir nada entre cuentas.
5. **Índices CFD contra el contado.** Retorno diario del CFD al cierre local contra ^FCHI, ^HSI y ^AXJO de Yahoo, pidiendo a Yahoo sólo
   los tramos DESC/REP.

## Qué no se hizo y por qué

- Mayores (GBPUSD, AUDUSD, USDCAD, USDCHF, NZDUSD) e índices ya presentes en parte (DAX, FTSE, Euro Stoxx, Nikkei, SMI, IBEX, AEX): el
  armador los tiene (grupos `a` y `b`) pero el datafeed no da para todos en una corrida. Quedan para corridas siguientes si los primeros
  tres índices salen bien.
- CADJPY y NZDJPY: no están en la copia de Hugging Face; desde el datafeed entran en una corrida aparte con `python tools/kaggle_datos_crudos_20261211.py a`
  acotado.
