# Descubrimiento intradía: Oro Overnight, Flujos de Calendario, Idea 81 (NKD) y Superficie CBOE (DESC)

Estado: EXPLORACION (sólo DESC, 41 variantes, `REP` y `HOLDOUT` sin tocar).

## Resumen por frente

| Frente | Mejor ficha | Días/mes | Bruto | Costo | Neto | Sharpe | p | p placebo | Últimos años | Veredicto |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **A. Oro Overnight (`GC/SI`)** | `A_GC_OVERNIGHT_1805_0820_SIN` | 19,16 | +0,001 | 0,054 | **−0,053** | −1,16 | 1,000 | 1,000 | +0,000 | **`NO_REPETIR`**: sin bruto frente a fricción diaria |
| **B1. Goldman Roll (días 5–9)** | `B1_GOLDMAN_ROLL_ENERGIA_CORTO` | 4,90 | +0,007 | 0,022 | **−0,015** | −0,27 | 0,811 | 0,436 | −0,019 | **`NO_REPETIR`** (`0/5` mercados en largo y corto) |
| **B2. `FOMC_MINUTES` (`09:30–13:55`)** | **`B2_FOMC_MIN_PRE_0930_1355`** | 0,60 | **+0,136** | 0,040 | **+0,096** | **+0,43** | 0,076 | **0,015** | **+0,119** | **`PISTA_VIVA`** (`4/4` mercados, 0% solap. con `PRE_FOMC`) |
| **B2. `FED_CHAIR_TESTIMONY`** | **`B2_FED_TEST_SES_LARGO`** | 0,31 | **+0,125** | 0,027 | **+0,098** | **+0,57** | **0,028** | 0,095 | **+0,110** | **`PISTA_VIVA`** (`3/4` mercados, 0% solap. con `PRE_FOMC`) |
| **B2. VIX expiry / Russell / Rebal trim.** | `B2_VIX_EXP_RTH_CORTO` / `RUSSELL` | 0,87–1,84 | +0,025 a +0,062 | 0,015–0,045 | −0,069 a +0,018 | −0,44 a +0,14 | >0,37 | >0,09 | mixto | **`NO_REPETIR`** solos |
| **B3. Idea 81 (`NKD` TEMPORADA diaria)** | `B3_ID81_NKD_TEMP_1805_1635_S15` | 6,13 | +0,012 | 0,082 | **−0,070** | −0,70 | 0,986 | 0,833 | −0,037 | **`NO_REPETIR`**: fricción diaria destruye el edge semanal |
| **C. Superficie CBOE (`ID10`, `VolTarget`, `HYG/LQD`, `VIX1D`)** | `C2_VOLTARGET_REFUGIO_LARGO` / `C4_VIX1D_CORTO` | 0,47–3,58 | −0,185 a +0,125 | 0,013–0,066 | −0,251 a +0,069 | −0,90 a +0,36 | >0,26 | >0,10 | negativo salvo `VIX1D` corto (+0,042) | **`NO_REPETIR`** patas cortas/bonos en sesión CME |

## Lectura clave

- **Dos pistas nuevas vírgenes en calendario Fed (`FOMC_MINUTES` `09:30–13:55` y `FED_CHAIR_TESTIMONY` `18:30–16:35`):** mismo mecanismo de prima de incertidumbre previo a comunicación de la Fed que `PRE_FOMC`, pero en fechas 100% disjuntas (`0,0%` de solapamiento), con `+0,096` / `+0,098 R/op` y `+0,119` / `+0,110` en `2022+`. Juntas forman `FED_NUEVAS_SOLO` (`Sh 0,58, p 0,030`) y sumadas a `PRE_FOMC` forman `FED_UNIFICADA` (`Sh 0,71, p 0,009, 2022+ Sh 1,04`).
- **Cierres limpios en DESC:** Oro Overnight diario (`GC/SI`), Goldman Roll (`CL/NG/GC/SI/HG`), Idea 81 (`NKD` diario) y todas las patas cortas de estrés de volatilidad/crédito (`ID10`, `VolTarget`, `HYG/LQD`) no cubren la fricción de reapertura diaria.

Detalle completo en [TABLA.md](TABLA.md) y [MEDIDAS.json](MEDIDAS.json).

Aporte al referente: descarta cuatro frentes completos en DESC sin gastar REP y abre dos eventos Fed no-anuncio (`FOMC_MINUTES` y `FED_CHAIR_TESTIMONY`) con alta consistencia en 2022–2026.
