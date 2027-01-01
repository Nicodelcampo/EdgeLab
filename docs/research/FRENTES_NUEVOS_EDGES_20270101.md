# Frentes pendientes para nuevos edges (post-auditoría de `1 074` factores)

Estado: VIGENTE
Frecuencia: multi-frente (alta/media frecuencia en predicción y cripto; dataset propietario en BYMA/ROFEX; ejecución y datos exógenos en props/cripto/binarias).
Lectura en dos preguntas:
- **Pregunta 1 (¿por qué cambiar de frente en vez de seguir iterando sobre velas M1 de `NQ`/`ES`/`EURUSD`?):** En [FACTORES.jsonl](FACTORES.jsonl) (`1 074` entradas), **`78 %` (`835`) se concentró en futuros CME, commodities y FX spot sobre velas M1/D1 públicas** — los mercados más arbitrados del mundo, donde los últimos barridos cerraron `0/67`, `0/84`, `0/66`, `0/96` y `0/20`. En cambio, casi todos los edges que sobrevivieron `HOLDOUT` en [EDGES_PROBABLES.md](../cartera/EDGES_PROBABLES.md) provienen de **universos anchos con menos competencia institucional** (`CRIPTO_COMBO`, `OFI`, `TEMPORADA_INTL4`, `PRIMAS_CANASTA`) o de **restricciones mecánicas medidas con datos de mayor resolución** (`M2_WMR_DAILY_PREFIX`, `HOLDOUT 4/4`).
- **Pregunta 2 (¿cuál es el orden de ejecución?):** Arrancar por **Frente 1 (`Polymarket`/`Kalshi`)** con diagnóstico `E0` en `DESC` A5, luego **Frente 2 (Cripto multi-*venue* + *maker* `0 bps`)**, en paralelo dejar andando el colector propietario del **Frente 3 (`BYMA`/`ROFEX`)**, y ejecutar las auditorías concretas de **Frente 4**.

---

## Mapa de frentes pendientes

| # | Frente | Estado | Hipótesis / Palanca de ventaja | Datos / APIs disponibles | Primer paso concreto |
|---|---|---|---|---|---|
| **1** | **Mercados de predicción (`Polymarket` / `Kalshi`)** | `EN_CURSO` | Participantes mayormente retail/noticias, spreads anchos en Kalshi (`3–9 ¢`) y tier mediano Polymarket (`\$50K–\$1M`). *E0 top-600 Polymarket (`>\$7M`) ya cerró `NO_REPETIR` para FLB/shocks taker (`1,0 ¢` spread mediano; shocks `+1,91 ¢` bruto, `+0,91 ¢` neto `1×`).* | APIs públicas sin key: `gamma-api.polymarket.com`, `data-api.polymarket.com/v2/prices-history`, `clob.polymarket.com/book`, `api.elections.kalshi.com/trade-api/v2/historical/*`. | Siguiente en Frente 1: tier mediano Polymarket (`\$50K–\$1M`) + *maker*, y desacople/MM en vivo `Kalshi` no-MVE (`3–9 ¢` spread) vs `Polymarket` vs CME. |
| **2** | **Cripto multi-*venue* (`Hyperliquid`/`Lighter` vs `Binance`/`Bybit`) + ejecución *maker* `0 bps`** | `PENDIENTE` | Construye sobre nuestro bloque #1 (`CRIPTO_COMBO`, `Sharpe 0,95`, `P=1,00`). El diferencial de *funding*/*basis* DEX vs CEX, cascadas de liquidaciones + OI minuto a minuto en `100+` perpetuos y pasar de *taker* (`10–20 bps`) a *maker* Post-Only (`0 bps`) casi duplica el Sharpe si la selección adversa es baja. | APIs públicas Hyperliquid / Binance / Bybit + serie PIT ya en Kaggle (`edgelab-cripto-*`). | E0 de tasa real de llenado Post-Only + selección adversa en perpetuos, y snapshot/colector de *funding*/*basis* `Hyperliquid` vs `Binance`/`Bybit`. |
| **3** | **Dataset propietario `BYMA` / `ROFEX` (mercado local AR)** | `PENDIENTE` | Hoy sólo `4/1 074` factores (`0,4 %` del repo). Baja competencia quant global: ratios `GD/AL`, curvas `LECAP/BONCAP/CER`, tasa implícita `ROFEX` vs caución, brecha `MEP/CCL` intradía y *skew* retail en opciones locales (`GGAL`/`YPFD`). | Requiere colector propio de puntas `bid/ask` reales (Veta/Matriz/BYMADATA) para armar `>= 3` meses limpios sin sesgo. | Dejar corriendo un grabador liviano de libro (`bid/ask`, volumen, timestamp UTC) en un esquema estándar fuera del repo (Kaggle privado). |
| **4** | **Fricción, ejecución y datos exógenos no-OHLCV** | `PENDIENTE` | Desbloquear señales que ya tienen bruto bueno pero mueren en costo/ejecución, y evitar repetir OHLCV puro en acciones US. Incluye: (a) compuertas livianas `L1/L2` sobre `L2 ES` (`64` sesiones limpias ya auditadas), (b) hoja operativa + auditoría manual en vivo `10–20` sesiones de `M2_WMR_DAILY_PREFIX` (`16:01–16:06 UK`), (c) auditoría `1H_EXT`/liquidez/delisting de `FCARRY` para HyroTrader, y (d) si se vuelve a acciones US, sólo con *short interest/borrow fee*, *Form 4 insiders* o revisiones. | `L2 ES` (`edgelab-l2-es-20261015`), `M2_WMR` live audit, `FCARRY` Bybit 1H, fuentes SEC/FINRA públicas. | Ejecutar (b) y (c) en paralelo a los Frentes 1–2; para (a), pedir OK explícito antes de cambiar `research_allowed` en `L2 ES`. |

---

## Reglas comunes para todos los frentes
- Ninguna corrida gasta `REP` ni `HOLDOUT` sin pasar antes por `tools/indagar_previo.py auditar --estricto` y `E0` en `DESC` A5 (`< 2026-09-30T22:00:00Z`).
- Nunca subir datos crudos de mercado al repo público; caches crudos sólo en scratch local o datasets privados de Kaggle.
- Todo resultado de calibración/eventos multi-opción debe **clusterizar errores estándar por evento/fecha**, descontar fricción real medida (`bid/ask`) y comparar contra tasa libre de riesgo cuando inmovilice capital (`~4,5 %` anual USD).
