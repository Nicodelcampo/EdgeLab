# Volatility Targeting multiactivo (Carver / Moreira–Muir) — Pre-registro (`DESC` A5)

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: cartera diaria rebalanceada semanal/diariamente con banda muerta sobre `18` mercados líquidos (`~8–30` ajustes/mes en cartera, `swing_prop` / capital propio).

## Cambio respecto a falla previa
Los intentos previos de `TSMOM` sin `vol-target` (`NON_EQUITY_TSMOM_9FUT`) y `CARRIL2` en no-equity (`F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES`) fallaron usando tamaño fijo o `252-21` mensual sin escalar por volatilidad. Aquí aislamos exactamente el efecto de **`PRAC-VOL-TARGET`** (`target_vol / vol_20d`, acotado `[0,25×, 2,0×]`, con **banda muerta** de rebalanceo para no pagar fricción diaria) en **dos experimentos limpios**:

1. **Experimento 1 — Tendencia multiactivo `EMA 16/64` y `EMA 32/128` (`18` mercados Dukascopy M1 → diario, `2016–2026-09` `DESC`):**
   - Activos (`18`, todos en `edgelab-dukascopy-m1-20261222`):
     - Índices (`4`): `USA500`, `USATECH`, `USA30`, `JPN225`
     - Bonos (`3`): `USTBOND`, `BUND`, `UKGILT`
     - Metales (`2`): `XAUUSD`, `XAGUSD`
     - Energía (`2`): `LIGHTCMDUSD` (WTI), `BRENTCMDUSD`
     - FX (`7`): `EURUSD`, `GBPUSD`, `USDJPY` (`2023–26` nota), `AUDUSD`, `USDCAD`, `USDCHF`, `NZDUSD`
   - Comparación controlada (`lat = 1` apertura siguiente, **costos RT reales por clase**: `2–4 pb` índices/FX/bonos, `4–6 pb` metales/energía, más estrés `2×`):
     - `FIXED_NOTIONAL` (`w = 1/N` por activo activo, señal `sign(EMA_f - EMA_s)` o continua `tanh((EMA_f - EMA_s)/(1,5·ATR20))`),
     - `VOL_TARGET_20D` (inverso de volatilidad realizada `20 d` a `10 %` anual objetivo, tope `0,25×–2,0×`),
     - `VOL_TARGET_60D` (más estable, menos rotación),
     - `VOL_TARGET_DB` (con banda muerta: sólo rebalancear si `|Δw| > 20 %`).
   - Además: reporte por clase (`equity / bonds / metals / energy / fx`) y cartera combinada equiponderada en riesgo (`equal-risk`)!

2. **Experimento 2 — `VOL_TARGET` como capa de gestión de riesgo sobre estrategias de reversión (`DESC`):**
   - Sobre `Buy & Hold` de `USA500`, `XAUUSD`, `WTI` y sobre las señales `IBS < 0,20` y `S3_3DOWN_SMA200_SMA5` (`USA500`, `USATECH`): comparar `FIXED` vs `VOL_TARGET_20D` (`target_vol / vol_20d`, acotado `[0,25×, 2,0×]`).
   - Pregunta exacta: **¿mejora el Sharpe y recorta el MaxDD sin destruir retorno neto, especialmente en los episodios de estrés (`2020`, `2022`, `2025`)?**

## Controles anti-sesgo y vara
- `DESC` A5 estricto (`< 2026-10-01`, `HOLDOUT_UTC = 2026-09-30T22:00:00Z`). Señal en cierre `t`, ejecución en apertura `t + 1` (`lat = 1`).
- Costo proporcional a `|Δw|` (turnover real de cada rebalanceo!), más estrés `2×`.
- Splits `early (2016–2021)` vs `late (2022–2026)` y meses pares vs impares.
- Vara para decir que `vol-target` aporta de verdad: **ΔSharpe >= +0,15 y/o reducción de MaxDD >= 20 % relativo** manteniendo retorno anualizado neto comparable o superior, y signo positivo en ambas mitades.
