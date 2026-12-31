# Pre-registro — Punto 3: Rupturas H1/H4 en 13 pares FX con filtro de régimen macro (`DESC` A5)

Fecha: `2026-12-31`
Rama: `gemini/ticks-forex-y-binarias-20261230`
Estado: `PRE-REGISTRADO` (antes de correr en Colab).
Ámbito estricto: **SÓLO `DESC` A5 (`2016-01-01 .. 2026-09-30`, `time_utc_ns < 2026-09-30T22:00:00Z`)**. **CERO `REP`, CERO `HOLDOUT`.**

## 1. Motivación
- `F-USDJPY-RUPTURA-3H-REGIMEN` mostró que las rupturas intradía en `USDJPY` pagan en regímenes de divergencia/tendencia (`2012–15`, `2022–25`) y sangran en rango.
- **Nunca probamos filtrar rupturas FX usando los drivers macro reales que ya están en Kaggle** (`DOLLARIDXUSD` / `DXY`, `USTBONDTRUSD`, `BUNDTREUR`, `UKGILTTRGBP` y `VIX` CBOE) sobre los `13` pares FX.

## 2. Universo (`13` pares FX) y drivers macro
- **Pares (`edgelab-dukascopy-m1-20261222` + `USDJPY_m1.parquet` de `edgelab-dukascopy-usdjpy-2016-2022`):**
  `EURUSD`, `GBPUSD`, `USDJPY`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`, `EURGBP`, `EURCHF`, `EURJPY`, `GBPJPY`, `AUDJPY`, `USDMXN`.
- **Drivers causales (`close` diario `t-1`, `shift(1)` estricto):**
  - `DOLLARIDXUSD` (`DXY`), `USTBONDTRUSD`, `BUNDTREUR`, `UKGILTTRGBP` (`edgelab-dukascopy-m1-20261222`).
  - `VIX` (`edgelab-cboe-vol-11-diario-20261228 :: cboe_11_volatility_daily_dev_ext2006.parquet`).

## 3. Regímenes macro congelados (causales al cierre `t-1`)
1. **`REG_DXY_TREND`:** `|ret_20d(DXY)| >= percentil_60_rolling_252d`.
2. **`REG_BOND_DIV`:** `|ret_20d(USTBOND) - ret_20d(BUND)| >= percentil_60_rolling_252d`.
3. **`REG_VIX_MOD`:** `VIX_prev >= 18,0`.
4. **`REG_MACRO_2OF3`:** al menos `2` de las `3` condiciones activas.
- **Controles obligatorios:** `NO_FILTER` (sin filtro) y **`INV_*`** (complemento exacto de cada régimen, para medir con Welch `t_diff` si el régimen separa ventaja real y no sólo beta de años volátiles).

## 4. Mecánicas de ruptura congeladas (`lat = 1` apertura siguiente)
- **M1 (`H4_DONCH`):** barras H4 UTC. Donchian `L = 20` barras (`shift(1)`), entrada apertura de la barra H4 siguiente, salida Donchian opuesto `L/2 = 10`, tope `24` barras H4 (`4` días), o stop conservador `2,0 × ATR20_H4`.
- **M2 (`H1_LDN3H`):** rango `07:00–09:59 UTC` (`hi`, `lo`). Ruptura por cierre H1 en `10:00–15:59 UTC` (máx. 1 op/día por par), entrada apertura H1 siguiente, salida `16:00 UTC` o stop `1,0 × ATR14_D1` (`shift(1)`), **sin swap overnight**.
- **Canastas iguales:** `FX13_H4_DONCH` y `FX13_H1_LDN3H` (y sensibilidad excluyendo `USDMXN`: `FX12_*`).

## 5. Costos realistas prop Forex (FTMO / 5%ers)
- RT spread+comisión (pb): `EURUSD/USDJPY = 1,2`; `GBP/AUD/CAD/CHF = 1,6`; `EURGBP/EURCHF = 2,0`; `NZD/EURJPY/GBPJPY/AUDJPY = 2,4`; `USDMXN = 6,0`.
- Swap overnight: `0,5 pb/día` en `H4_DONCH` (`0` en `H1_LDN3H`). Se reportan `1×` y `2×`.

## 6. Vara de supervivencia (`PISTA_VIVA` en `DESC`)
1. `n >= 40` trades (o `>= 60` días activos para canastas).
2. `net_bps > 0` y **`net_2x_bps > 0`**.
3. `t_net >= 2,0`, `ex5 > 0`.
4. `ea > 0` (`2016–2021`) y `la > 0` (`2022–2026`); `ev > 0` y `od > 0` (años pares/impares).
5. **`REG_*` supera estrictamente a `INV_*` (`Welch t_diff >= 1,8`)** y mejora el promedio/Sharpe sobre `NO_FILTER`.
