# Pre-registro — Forex Props: Pares/Cross-Asset multi-día y Rebalanceo EOM por bolsas (`DESC` A5)

Fecha: `2026-12-31`
Rama: `gemini/ticks-forex-y-binarias-20261230`
Estado: `PRE-REGISTRADO` (antes de correr en Colab).
Ámbito estricto: **SÓLO `DESC` A5 (`2016-01-01 .. 2026-09-30`, `time_utc_ns < 2026-09-30T22:00:00Z`)**. **CERO `REP`, CERO `HOLDOUT`.**

## 1. Motivación
- En `FACTORES.jsonl` ya se cerraron (`NO_REPETIR`) la fuerza relativa intradía/diaria de divisas (`1–24 h`, `F-MONEDA-FUERTE-CONTRA-DEBIL-NO`), el carry mensual G10 (`F-CARRY-DIVISAS-G10-NO`), el reloj horario Breedon–Ranaldo (`FXF1`) y `Asia atrapada`.
- **Qué NO se probó todavía** con los `13` pares FX + materias primas + bonos soberanos + índices globales que ya están en `nicolasbuttaro/edgelab-dukascopy-m1-20261222`:
  - **Bloque A:** reversión a la media multi-día (`H = 5, 10` d) en pares estructurales / cointegrados y en **desvíos cross-asset FX vs materias primas / bonos soberanos**, operando sólo la pata líquida de Forex (apto para props Forex tipo FTMO / 5%ers / FundedNext).
  - **Bloque B:** flujo institucional de **rebalanceo de coberturas cambiarias a fin de mes (`EOM`)** guiado por el rendimiento relativo `MTD` entre bolsa de EE. UU. (`USA500`) y bolsas locales (`EUS/FRA`, `GBR`, `JPN`, `AUS`, `CHE`), saliendo en el Fix de Londres `16:00 UK` (Melvin & Prins).

## 2. Datos (`nicolasbuttaro/edgelab-dukascopy-m1-20261222`, privado en Kaggle)
- FX (`11`): `EURUSD`, `GBPUSD`, `USDJPY`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`, `EURGBP`, `EURCHF`, `EURJPY`, `GBPJPY`.
- Commodities / Bonos (`7`): `LIGHTCMDUSD`, `BRENTCMDUSD`, `COPPERCMDUSD`, `XAUUSD`, `BUNDTREUR`, `UKGILTTRGBP`, `USTBONDTRUSD`.
- Índices bursátiles (`7`): `USA500IDXUSD`, `EUSIDXEUR`, `FRAIDXEUR`, `GBRIDXGBP`, `JPNIDXJPY`, `AUSIDXAUD`, `CHEIDXCHF`.
*(Nota: `USDJPY_m1.parquet` cubre `2023–2026-09` en `edgelab-dukascopy-m1-20261222`; si hay cobertura menor se reporta `min/max` exacto por símbolo.)*

## 3. Hipótesis congeladas

### Bloque A — Reversión multi-día en pares FX y cross-asset (D1 UTC, entrada `lat = 1` apertura siguiente)
- **A1 (Pares FX / cruces estructurales):**
  - Pata simple: `EURGBP`, `EURCHF`, `AUDNZD_SYN` (`log(AUDUSD/NZDUSD)`).
  - Spread dólar-neutral (`beta` OLS causal en ventana `L`): `AUDUSD_vs_NZDUSD`, `EURJPY_vs_GBPJPY`.
  - Ventana causal `L ∈ {20, 60}` días, entrada `|z| >= 2,0`, salida `|z| <= 0,5` o tope `H ∈ {5, 10}` días hábiles.
- **A2 (Cross-asset FX vs Commodities / Bonos — operando sólo la pata FX):**
  - Regresión OLS causal (`L = 60` días, `log(FX) ~ alpha + beta * log(Driver)`), residuo `z` en `t`, entrada `lat = 1` apertura `t+1` si `|z_t| >= 2,0`, salida `|z| <= 0,5` o tope `H ∈ {5, 10}` d:
    - `USDCAD` vs `LIGHTCMDUSD` (WTI) y `BRENTCMDUSD`
    - `AUDUSD` vs `COPPERCMDUSD` y `XAUUSD`
    - `EURUSD` vs `log(BUNDTREUR / USTBONDTRUSD)`
    - `GBPUSD` vs `log(UKGILTTRGBP / USTBONDTRUSD)`
    - `USDJPY` vs `USTBONDTRUSD` y `JPNIDXJPY`
- **A_CTRL (Control univariado obligatorio):** misma señal `L`, `|z| >= 2,0`, `H` aplicada sólo al `log(FX)` (sin driver cross-asset), más exceso Welch `t_ex` contra el retorno incondicional de horizonte emparejado del mismo par FX.

### Bloque B — Rebalanceo cambiario `EOM` guiado por bolsas internacionales (`Melvin & Prins`)
- 5 pares emparejados:
  1. `EURUSD` ← `ret_MTD(USA500) - ret_MTD(EUSIDXEUR)` *(sensibilidad: `FRAIDXEUR`)*
  2. `GBPUSD` ← `ret_MTD(USA500) - ret_MTD(GBRIDXGBP)`
  3. `USDJPY` ← `-(ret_MTD(USA500) - ret_MTD(JPNIDXJPY))`
  4. `AUDUSD` ← `ret_MTD(USA500) - ret_MTD(AUSIDXAUD)`
  5. `USDCHF` ← `-(ret_MTD(USA500) - ret_MTD(CHEIDXCHF))`
- **Entrada causal:** señal `diff_MTD` medida al cierre de `T - k - 1`, entrada apertura UTC de `T - k` (`k ∈ {1, 2, 3}` últimos días hábiles del mes), salida **`16:00 Europe/London`** del último día hábil (`EOM`) desde M1.
- **Direcciones:** `REBAL_HEDGE` (si bolsa US supera a la local → vender USD / comprar FX local, i.e., `sign = +1` en `EUR/GBP/AUD`, `-1` en `USDJPY/USDCHF`) vs `MOM_EQUITY` (control signo opuesto).
- **Filtros:** `ALL_EOM` y `|diff_MTD| >= 1,5 %` (`MAG_150BP`).
- **Cartera principal:** **`FX_EOM_REBAL_5`** (pesos iguales sobre los 5 pares activos ese mes).
- **Placebo obligatorio:** **`MIDMONTH_PLACEBO`** (exactamente la misma regla en los días hábiles `10..15` del mes, donde no hay rebalanceo de coberturas `EOM`).

## 4. Costos realistas de prop Forex (FTMO / 5%ers)
- Spread + comisión RT: `EURUSD / USDJPY = 1,2 pb`; `GBPUSD / AUDUSD / USDCAD / USDCHF = 1,6 pb`; `EURGBP / EURCHF = 2,0 pb`; `NZDUSD / EURJPY / GBPJPY = 2,4 pb`.
- Penalización de swap overnight: `0,5 pb / día` en tenencias multi-día.
- Se reportan **siempre `1×` y `2×` costo**.

## 5. Vara de supervivencia (`PISTA_VIVA` en `DESC`)
1. `n >= 40` operaciones (o meses para `FX_EOM_REBAL_5`).
2. `net_bps > 0` y **`net_2x_bps > 0`**.
3. `t_net >= 2,0` y `t_ex >= 1,8` (Welch contra incondicional).
4. Estabilidad temporal: **`ea > 0` (`2016–2021`) y `la > 0` (`2022–2026`)**, y **`ev > 0` (pares) y `od > 0` (impares)**.
5. **`ex5 > 0`** (sin las 5 mejores operaciones).
6. Margen claro contra el control correspondiente (`A_CTRL` univariado para A2; `MIDMONTH_PLACEBO` para Bloque B).
