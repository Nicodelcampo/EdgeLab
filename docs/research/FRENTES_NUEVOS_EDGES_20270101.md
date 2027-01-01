# Frentes pendientes para nuevos edges (post-auditoría de `1 074` factores)

Estado: VIGENTE
Frecuencia: multi-frente (alta/media frecuencia en predicción y cripto; dataset propietario en BYMA/ROFEX; ejecución y datos exógenos en props/cripto/binarias).
Lectura en dos preguntas:
- **Pregunta 1 (¿por qué cambiar de frente en vez de seguir iterando sobre velas M1 de `NQ`/`ES`/`EURUSD`?):** En [FACTORES.jsonl](FACTORES.jsonl) (`1 074` entradas), **`78 %` (`835`) se concentró en futuros CME, commodities y FX spot sobre velas M1/D1 públicas** — los mercados más arbitrados del mundo, donde los últimos barridos cerraron `0/67`, `0/84`, `0/66`, `0/96` y `0/20`. En cambio, casi todos los edges que sobrevivieron `HOLDOUT` en [EDGES_PROBABLES.md](../cartera/EDGES_PROBABLES.md) provienen de **universos anchos con menos competencia institucional** (`CRIPTO_COMBO`, `OFI`, `TEMPORADA_INTL4`, `PRIMAS_CANASTA`) o de **restricciones mecánicas medidas con datos de mayor resolución** (`M2_WMR_DAILY_PREFIX`, `HOLDOUT 4/4`).
- **Pregunta 2 (¿cuál es el orden de ejecución?):** Arrancar por **Frente 1 (`Polymarket`/`Kalshi`)** con diagnóstico `E0` en `DESC` A5, luego **Frente 2 (Cripto multi-*venue* + *maker* `0 bps`)**, en paralelo dejar andando el colector propietario del **Frente 3 (`BYMA`/`ROFEX`)**, y ejecutar las auditorías concretas de **Frente 4**.

---

## Ranking de calidad de información e infraestructura en EdgeLab

| Ranking | Frente | Madurez datos / infra | Por qué acelera el descubrimiento de edges |
|---|---|---:|---|
| **#1** | **Frente 2 — Cripto Perpetuos multi-*venue*** | **`10/10`** | Datasets PIT multi-año ya listos (`Binance 15m/4H`, `Bybit 221 perps 4H/8H`), mejor edge confirmado (`CRIPTO_COMBO`, `Sharpe 0,95, P=1,00`), y APIs públicas históricas sin key recién validadas (`Hyperliquid` `235` perps con *funding*/*premium* horario + `Binance` `fundingRate`/`markPrice`). |
| **#2** | **Frente 1 — Mercados de predicción** | **`8/10`** | Tubería local HTTP JSON probada (`76 s`, `0` Colab, `1 052/1 058` series `v2` de Polymarket + `Kalshi /historical/*`). |
| **#3** | **Frente 4 — Microestructura / Ejecución** | **`7/10`** | `L2 ES` (`64` sesiones auditadas) + ticks FX Dukascopy al segundo (`M2_WMR_DAILY_PREFIX` `HOLDOUT 4/4`). |
| **#4** | **Frente 3 — `BYMA` / `ROFEX`** | **`2/10`** | Sin historial limpio de puntas `bid/ask`; requiere dejar corriendo un grabador `3+` meses. |

---

## Mapa de frentes pendientes

| # | Frente | Estado | Hipótesis / Palanca de ventaja | Datos / APIs disponibles | Primer paso concreto |
|---|---|---|---|---|---|
| **1** | **Mercados de predicción (`Polymarket` / `Kalshi`)** | `PARCIAL_CERRADO` | *E0 top-600 (`>\$7M`) y tier mediano (`\$50K–\$1M`, `1 052` mercados) ya cerrados `NO_REPETIR` para FLB y shocks diarios (spread `1,0 ¢` incluso en tier mediano).* Sólo quedan vivos **Kalshi no-MVE (`3–9 ¢` spread)** y **arbitraje *cross-venue* en vivo**. | `gamma-api.polymarket.com`, `data-api.polymarket.com/v2/prices-history`, `clob.polymarket.com/book`, `api.elections.kalshi.com/trade-api/v2/historical/*`. | Colector en vivo de libros `Kalshi` no-MVE (`3–9 ¢`) vs `Polymarket` vs CME. |
| **2** | **Cripto multi-*venue* (`Hyperliquid`/`Lighter` vs `Binance`/`Bybit`) + ejecución *maker* `0 bps`** | **`HOLDOUT_CONFIRMADO (DECAY2)`** | *`58` altcoins (`HOLDOUT A5 + POST_20260930`, paridad DESC `0,000`):* **`S1_THR12_DECAY2_C7D` `CONFIRMA_HOLDOUT=True` (`4/4`)**: `HO_A5 M12 +14,96 bp` (`t +2,21`), `POST +228,22 bp` (`n=49, t +1,99, p5 -76,8`), `COMBINED +80,68 bp` (`t +2,25, T24 +68,68`). `ALL_THR3_7D` fuerte en `HO_A5` (`+22,51 bp, t +3,30`), pero `COMBINED` `False` (`t +1,33`) por dispersión `2026-12`. | APIs públicas `Hyperliquid` + `Binance` + `Bybit` + series PIT Kaggle (`edgelab-cripto-*`). | Auditar en vivo qué `12` monedas concentraron `2026-11/12`, profundidad/ADL/*slippage* real y operar con margen `3×` + tope por moneda antes de escalar capital. |
| **3** | **Dataset propietario `BYMA` / `ROFEX` (mercado local AR)** | **`PENDIENTE_REGISTRADO`** | Hoy sólo `4/1 074` factores (`0,4 %` del repo). Baja competencia quant global: ratios `GD/AL`, curvas `LECAP/BONCAP/CER`, tasa implícita `ROFEX` vs caución, brecha `MEP/CCL` intradía y *skew* retail en opciones locales (`GGAL`/`YPFD`). | Requiere colector propio de puntas `bid/ask` reales (Veta/Matriz/BYMADATA) para armar `>= 3` meses limpios sin sesgo. | *(Pendiente registrado)* Dejar corriendo un grabador liviano de libro (`bid/ask`, volumen, timestamp UTC) en un esquema estándar fuera del repo (Kaggle privado). |
| **4** | **Fricción, ejecución y datos exógenos no-OHLCV** | **`PENDIENTE_REGISTRADO`** | Desbloquear señales que ya tienen bruto bueno pero mueren en costo/ejecución, y evitar repetir OHLCV puro en acciones US. Incluye: (a) compuertas livianas `L1/L2` sobre `L2 ES` (`64` sesiones limpias ya auditadas), (b) hoja operativa + auditoría manual en vivo `10–20` sesiones de `M2_WMR_DAILY_PREFIX` (`16:01–16:06 UK`), (c) auditoría `1H_EXT`/liquidez/delisting de `FCARRY` para HyroTrader, y (d) si se vuelve a acciones US, sólo con *short interest/borrow fee*, *Form 4 insiders* o revisiones. | `L2 ES` (`edgelab-l2-es-20261015`), `M2_WMR` live audit, `FCARRY` Bybit 1H, fuentes SEC/FINRA públicas. | *(Pendiente registrado)* Ejecutar (b) hoja operativa `M2_WMR_DAILY_PREFIX` y (c) auditoría `FCARRY` `1H_EXT` HyroTrader; para (a), pedir OK explícito antes de cambiar `research_allowed` en `L2 ES`. |

---

## Reglas comunes para todos los frentes
- Ninguna corrida gasta `REP` ni `HOLDOUT` sin pasar antes por `tools/indagar_previo.py auditar --estricto` y `E0` en `DESC` A5 (`< 2026-09-30T22:00:00Z`).
- Nunca subir datos crudos de mercado al repo público; caches crudos sólo en scratch local o datasets privados de Kaggle.
- Todo resultado de calibración/eventos multi-opción debe **clusterizar errores estándar por evento/fecha**, descontar fricción real medida (`bid/ask`) y comparar contra tasa libre de riesgo cuando inmovilice capital (`~4,5 %` anual USD).
