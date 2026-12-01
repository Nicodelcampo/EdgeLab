# Pre-registro — ORB-V2-MC Multi-Clase Estructural (2026-12-01)

Estado: preregistrado
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — aplican K1–K52 (causalidad K48, potencia K49, K32 pre-registro antes de P&L, K33 costos estimados declarados en CL y 6J, custodia A5 estricta < 2025-08-01).
North Star (`docs/NORTH_STAR.md`): sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Protocolo: `EF3` / A5 estricto (`DESC <= 2018-12-31`, `REP 2019-01-01..2025-07-31`, `HOLDOUT >= 2025-08-01` sellado e intocable).

Antecedentes: `tools/antecedentes.py` (`orb0100_20261021`, `orb_nq_20261108`, `orb_a5_20261118`, `externas_estructurales_a5_20261118`, `t_regimen_20261118`). Los intentos previos con stop en mecha opuesta de 5m (`ORB5`), pullback EMA20 (`ORB-EMA20`) o salidas técnicas tempranas fallaron por fricción relativa excesiva (`0,37–0,53 R`) y entrega de días tendenciales, mientras que el control `ES5N` (30m open drive en régimen `RSI10` neutro) y `Dual Thrust` con piso de riesgo diario pasaron Fase 0 (`<= 0,08 R`) y mostraron señal estructural cuando no se regala la cola al cierre.

Cambio respecto a falla previa:
1. Contra `F-ORB5-BRUTO-ESTABLE` (`[NO_REPETIR]`): se elimina el stop micro en la mecha opuesta de 5m (~3–10 pts) y se impone un piso estructural diario causal `rg >= 0,65 * ATR20_D1` (`0,75 * ATR20_D1` en V1/V2/V6, `0,70 * ATR20_D1` en V5, `max(0,65 * rng4, 0,65 * ATR20_D1)` en V3, `0,65 * ATR20_D1` en V4). Medido sin retornos en Fase 0 sobre `barras_v2`: fricción de `0,019–0,054 R` en los 8 activos (`<= 0,08 R` requerido) y `EDGE_REQ <= 0,07` (`0,023–0,063`).
2. Contra `F-ORB-EMA20-NQ-STOP-OPUESTO` y `F-REELS-20261108` (`[NO_REPETIR]`): no se opera pullback 15m EMA20 ni ORB desnudo; se mantienen sólo variantes con ancla estructural diaria, filtros causales `d-1` (`ER14 >= 0,25`, `RSI10` neutro `[40, 60]`, `rng4`, gap causal) y controles pareados (`V1_CTRL` inversión en el mismo timestamp y `V4_EXTREMO` régimen opuesto).
3. Contra `F-SALIDA-TECNICA-REGALA-LA-GANANCIA` y `F-PRERANGO-0812` (`[NO_REPETIR]`): salida fija al cierre nativo de sesión (`fin_t`, sin TP técnico ni prerango arbitrario 08:00–12:00) usando ventanas nativas reales por clase (`09:30–15:55 NY` Renta Variable US, `08:20–16:30 NY` Oro, `09:00–16:30 NY` Crudo, `03:00–16:30 NY` EURUSD y USDJPY tras rechazo empírico G2 de `08:00–16:30` en USDJPY).

Potencia previa: Medición sin signo (Fase 0 sobre cache `barras_v2`, 2008–2025): 8 activos multi-clase (`NQ, ES, YM, RTY, GC, CL, EURUSD, USDJPY`) reducen la correlación media inter-series de `rho = 0,871` (4 índices US) a `rho = 0,290` (`rho = 0,067` en el núcleo ortogonal de 5 activos `NQ, GC, CL, EURUSD, USDJPY`), elevando el tamaño efectivo multi-clase para distinguir efectos netos `~0,05–0,08 R` (`>= 1000` sesiones efectivas en el pool agregado, 6 hipótesis declaradas). `NKD` fue descartado en Fase 0 por fricción (`0,0942 R > 0,08`) y movimiento requerido (`0,2246 >> 0,07`). Se declara uso de spread estimado 1 tick (K33) únicamente para `CL` (`LIGHTCMDUSD`) y `6J` (`USDJPY`, escalado por `ref^2` desde cotización CME a JPY/USD).

Diagnóstico de mecanismo:
- **Justificación económica:** En la apertura de liquidez primaria de cada mercado (apertura NYSE/CME equity, COMEX oro, NYMEX crudo, Londres+NY FX), el rebalanceo institucional de portafolios, flujos overnight y cobertura de inventario concentra descubrimiento de precio con persistencia hasta el cierre (`fin_t`) cuando el rango inicial no agotó el presupuesto de volatilidad diaria (`ER14 >= 0,25`, `RSI10` neutro `[40, 60]`, `Dual Thrust`), o revierte a la media (`V6_ORB30_FADE`) cuando la extensión temprana superó `0,90 * ATR20_D1`. Con un stop lo bastante ancho para absorber ruido de apertura (`>= 0,65 * ATR20_D1`), la fricción ronda `0,02–0,06 R` y permite capturar días de tendencia sin entregar la cola derecha.
- **Cómo podría refutarse:** (a) Si en `DESC` (`<= 2018`) y `REP` (`2019–2025-07`) las variantes activas no superan de forma consistente al control pareado de exposición (`V1_CTRL` / `V4_EXTREMO`) ni al nulo de inversión de signos; (b) si la ventaja observada en índices US (`NQ/ES/YM/RTY`) colapsa en activos ortogonales (`GC/CL/6E/6J`), confirmando que era deriva pasiva alcista de renta variable y no timing de apertura; (c) si al pasar a estrés de fricción (`adverso`/`severo` o spread medido futuro para `CL/6J`) el R neto neto queda dentro de ruido (`|t| < 1,645` o MDE sin potencia).

## Definiciones e hipótesis congeladas para exploración A5 (`ORB-V2-MC`)

1. `V1_ORB5_ATR`: ruptura del rango inicial de 5 minutos en ventana nativa, stop estructural `max(or5_rg, 0,75 * ATR20_D1)`, salida `fin_t`. Control directo: `V1_CTRL` (lado opuesto en la misma vela `k` y mismo `rg`).
2. `V2_NOISE_STRUCT`: ruptura 5m filtrada por eficiencia de tendencia diaria causal (`ER14 >= 0,25`) y compresión (`or5_rg <= 0,45 * ATR20_D1`), stop `0,75 * ATR20_D1`, salida `fin_t`.
3. `V3_DUAL_THRUST_EOD`: ruptura `Open ± 0,65 * rng4` de Chalek (`4` sesiones previas), stop `max(0,65 * rng4, 0,65 * ATR20_D1)`, salida `fin_t`.
4. `V4_DRIVE30_NEUTRO`: impulso de los primeros 30 minutos (`|ret30m| >= 0,15 * ATR20_D1`) únicamente en régimen diario neutro `40 <= RSI10_D1 <= 60`, stop `0,65 * ATR20_D1`, salida `fin_t`. Control directo: `V4_EXTREMO` (`RSI10_D1 < 40` o `> 60`).
5. `V5_ORB30_GAP`: ruptura del rango 30m alineada con gap causal previo (`|gap| >= 0,15 * ATR20_D1`), stop `max(or30_rg, 0,70 * ATR20_D1)`, salida `fin_t`.
6. `V6_ORB30_FADE`: fade al cierre de los primeros 30m cuando la extensión acumulada desde `prev_close` supera `0,90 * ATR20_D1`, stop `0,75 * ATR20_D1`, salida `fin_t`.

## Familias e instrumentos

| Fuente Kaggle | Activo costo | Apertura NY | Cierre `fin_t` | Rango A5 (`DESC`+`REP`) |
| --- | --- | --- | --- | --- |
| `M1NT8:NQ` | `NQ` | `09:30` | `15:55` | `20080102–20250731` |
| `M1NT8:GC` | `GC` | `08:20` | `16:30` | `20080102–20250731` |
| `M1DK:LIGHTCMDUSD` | `CL` (est. K33) | `09:00` | `16:30` | `20110103–20250731` |
| `M1DK:EURUSD_M1_dukas` | `6E` | `03:00` | `16:30` | `20080102–20250731` |
| `M1DK:USDJPY_M1_dukas` | `6J` (est. K33, `ref^2`) | `03:00` | `16:30` | `20080102–20250731` |
| `M1NT8:ES` | `ES` | `09:30` | `15:55` | `20080102–20250731` |
| `M1NT8:YM` | `YM` | `09:30` | `15:55` | `20080102–20250731` |
| `M1NT8:RTY` | `RTY` | `09:30` | `15:55` | `20170710–20250731` |
