# Iván Scherman — 3 estrategias públicas cuantitativas (WCTC 2023) en EdgeLab (`DESC` A5)

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: swing diario selectivo — estimado `~5–25` ops/año por activo (`~0,5–2` ops/mes en `ES`, más en canasta multi-activo).

## Cambio respecto a falla previa
Las reglas de EdgeLab ya estudiadas (`IBS_US2`, `PANICO`, `NOCHE_ARRIBA`, `C2VZ`, `PCR30`) miden caídas simples o niveles de volatilidad aislados, pero **no** habían probado las **tres reglas mecánicas públicas** atribuidas a **Iván Scherman** (ganador WCTC 2023 Futuros, `+491,95 %`, MaxDD `-26,2 %`) ni su replicación exacta sobre los **6 pares activo–volatilidad CBOE** que recién subimos en `edgelab-cboe-vol-11-diario-20261228` (`ES+VIX`, `NQ+VXN`, `RTY+RVX`, `YM+VXD`, `XAUUSD+GVZ`, `WTI+OVX`).

## Las 3 estrategias públicas a medir (`DESC`, estrictamente `< 2026-10-01`)

1. **`SCHERMAN_1_DIV_VIX_BB30` (Business Insider — backtest 1957–hoy `WR 75,3 %`, `PF 3,16`):**
   - **Entrada (Long):** en el día `t`, el precio marca un **nuevo mínimo de `L` días** (`Close[t] <= min_{t-L..t-1}(Close)`, o `Low[t] < min(Low)`, probaremos `L ∈ {5, 10, 20}`, canónica `L=10` + variante `SWING_20` doble mínimo local), **pero** su índice de volatilidad CBOE cierra **por debajo** de su máximo de la misma ventana (`VOL[t] < max_{t-L..t-1}(VOL)`), y el precio sigue **dentro** de las Bandas de Bollinger de `30` días (`SMA30 − 2·SD30 < Close[t] < SMA30`).
   - **Salida ganadora:** cierre `> SMA30`.
   - **Stop-loss:** cierre `< SMA30 − 2·SD30` (fuera de la banda inferior de `30` días).
   - **Variante de ejecución:** entrada al cierre de `t` (`lat = 0`) y a la apertura de `t + 1` (`lat = 1`).
   - **Activos:** `ES+VIX` (`2006–2026-09` futuros + control continuo `USA500+VIX` `2016–2026-09`), `NQ+VXN` (`USATECH+VXN`), `RTY+RVX` (`USSC2000+RVX`), `YM+VXD` (`USA30+VXD`), `XAUUSD+GVZ`, `WTI+OVX`.

2. **`SCHERMAN_2_VIX_BB20_RECHAZO` (charlas YouTube sobre anomalía del VIX):**
   - **Entrada (Long):** el índice de volatilidad cerró **por encima** de `SMA20 + 2·SD20` en `t-1` o `t-2` y en `t` **vuelve a cerrar por debajo** de `SMA20 + 2·SD20` con retorno diario negativo (`ret_vol < 0`; variante `ret_vol <= -3 %`).
   - **Salida:** primer día con `VOL <= SMA20(VOL)` o time-stop de `10` sesiones hábiles (más variante control con stop de precio `3 × ATR20`).
   - **Activos:** los mismos 6 pares + controles continuos Dukascopy.

3. **`SCHERMAN_3_3DOWN_SMA200_SMA5` (ponencia Rankia — reversión clásica):**
   - **Entrada (Long):** `SMA200` con pendiente positiva (`SMA200[t] > SMA200[t-1]`; variante `Close[t] > SMA200[t]`), **3 cierres consecutivos bajistas** (`C[t] < C[t-1] < C[t-2] < C[t-3]`), y `C[t] < SMA5[t]`.
   - **Salida:** primer cierre `> SMA5` (sin stop estático como en la charla + variante control con stop `3 × ATR20`).
   - **Activos:** los mismos 6 pares + controles continuos Dukascopy.

## Controles anti-sesgo y evaluación
- **Corte estricto `DESC` A5:** sólo entradas donde **el mes de entrada es `DESC`** y **toda la operación (`entrada..salida`) termina antes del `2026-10-01`**. *(Nota metodológica: como estas operaciones son swing de `2–15` días, las series diarias pre-holdout `< 2026-10-01` se usan sólo para el warmup causal de `SMA200/SMA30/BB`, y nunca se lee ninguna sesión `>= 2026-10-01`. Para máxima pureza A5, también reportamos el subconjunto donde además **el mes de salida** pertenece a `DESC`.)*
- **Rolls en futuros `nonadj_utc` (K68):** excluimos saltos de contrato usando el retorno diario robusto (y verificamos paridad `1:1` de `ES/NQ/RTY/YM` contra los índices spot continuos sin rolls `USA500/USATECH/USSC2000/USA30` en `2016–2026-09`).
- **Costos canónicos RT:** `0,02 %` (`2 pb`) futuros micro y `0,04 %` (`4 pb`) CFD/spot (más prueba adversa `2×`).
- **Estabilidad y decorrelación:** `n`, `WR`, `PF`, `Sharpe/op`, `net_bps`, `t_bps`, `early (2006–2016) / late (2017–2026)`, `even / odd` meses, `ex-top-5`, comparación vs `Buy & Hold` mismo período y **correlación diaria** contra `IBS_US2_PROXY`, `PANICO_PROXY` y `NOCHE_ARRIBA` (¿es edge nuevo o el mismo dip de bolsa?).
- **Evaluación binaria vs lineal:** `WR`, `pBE`, `EV` a `1 D`, `5 D` y a la salida natural con payouts `80 / 85 / 90 %`.
