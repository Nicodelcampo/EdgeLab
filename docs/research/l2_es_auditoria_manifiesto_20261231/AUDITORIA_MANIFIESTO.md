# Auditoría de manifiesto L2 ES (`nicolasbuttaro/edgelab-l2-es-20261015`)

Estado: VIGENTE
Fecha: `2026-12-31`
Fuente auditada: `L2_RELEASE_MANIFEST.json` (`197 KB`, descargado de Kaggle privado el `2026-12-31`, **sin leer retornos ni precios**).

## 1. Resumen del release
- **Schema / Instrumento:** `edgelab_l2_release_v1` · `ES` (`NT8_MBP10_REPLAY_V1`: `ts_us` reloj ART leído como UTC; `price_tick` enteros; `side` `0=ASK / 1=BID`; `operation` `0 alta / 1 cambio / 2 baja`).
- **Tamaño y cobertura:** **`708` archivos**, **`7,02 GB`**, **`177` entradas de sesión** (`ES_09-26` + `ES_12-26`).
- **Ventana declarada (enmienda `2026-09-24`):** desarrollo `2026-07-01 .. 2026-10-31`; holdout L2 `2026-11-01 .. 2026-12-31` *(no incluido)*.
- **Estado actual:** **`research_allowed: False`** (`"L2 sin auditoria de payload ni aprobacion externa propias; uso solo para preparacion tecnica hasta entonces."`).

## 2. Los 4 bloqueadores concretos antes de pasar a `research_allowed: True`
1. **Auditoría de payload pendiente:** verificar integridad de `l2_depth` / `l1_quotes` / `aggregates/*.npz` (esquema, monotonía temporal, cero NaN/precios negativos, SHA-256 coincidente con `files`).
2. **Desfase de reloj `P-84`:** el manifiesto advierte que **`5` de `194` archivos L2 del repo tienen el reloj corrido (`P-84`)** → verificar qué sesiones dentro de las `177` de `ES` coinciden contra `ES` ticks/M1 (apertura `09:30 NY` = pico de volumen/actividad).
3. **`3` sesiones corruptas ya marcadas (`flagged_sessions`, excluir siempre):**
   - `ES_09-26` · `20260811`: `ABSTAIN_CROSSED_BOOK` (`crossed_ratio = 0,999988`, `2.264.423` eventos).
   - `ES_12-26` · `20260717`: `ABSTAIN_INVALID_LEVEL` (`abstain_row = 195`, sólo `7` snapshots válidos).
   - `ES_12-26` · `20260811`: `ABSTAIN_CROSSED_BOOK` (`crossed_ratio = 0,994697`, `265.150` eventos).
4. **Solape de contratos y frontera de ticks:** `ES_09-26` y `ES_12-26` se solapan en fechas (hay que elegir 1 contrato líder por sesión de forma causal), y **el holdout de ticks sigue desde `2026-10-01`**: no mezclar un resultado de ticks `jul–oct` con un modelo L2 entrenado en `oct`.
   *(Nota adicional del manifiesto: la clasificación de agresor del L2 es heurística sin validar — **no usar**.)*

## 3. Checklist técnico mínimo para destrabar Opción C (`G4`, piloto acotado `baseline vs LightGBM/CNN chica`, sin retornos hasta aprobar)
1. Correr script de QA técnico (cero retornos) sobre los `708` archivos en Colab CPU (`~3–5 min`): SHA-256, `P-84` vs pico `09:30 NY`, exclusión de las `3` sesiones `flagged_sessions` y mapa líder único `ES_09-26 → ES_12-26`.
2. Congelar recorte `2026-07-01 .. 2026-09-30` (para respetar también la frontera `2026-10-01` de ticks) y verificar cuántas sesiones limpias quedan (`~60–65` sesiones hábiles de `ES`, `~800–1.000` episodios `32/32` a `1800 s`).
3. Recién entonces pedir OK explícito de Nico para cambiar `research_allowed` y lanzar el piloto acotado en `G4`.
