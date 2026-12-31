# Pre-registro — Binarias de solape Londres–NY, Fixes institucionales y Barridas de sesión (`DESC` A5)

Fecha: `2026-12-31`
Rama: `gemini/ticks-forex-y-binarias-20261230`
Estado: `PRE-REGISTRADO` (antes de correr en Colab).
Ámbito estricto: **SÓLO `DESC` A5 (`2018-01-01 .. 2026-09-30`, `time_utc_ns < 2026-09-30T22:00:00Z`)**. **CERO `REP`, CERO `HOLDOUT`.**

## 1. Motivación operativa (Pocket Option, IQ Option, Quotex, Deriv)
Tras la auditoría operativa de Pocket Option, IQ Option y Quotex:
- `5 s` y payouts fijos `90–98 %` suelen estar limitados a feeds **OTC sintéticos** (no backtesteables con Dukascopy).
- En **mercado real (L–V)** los tres prohíben bots externos en sus términos y tienen latencia humana realista (**`lat = 5 s` a `60 s`**).
- Los payouts reales alcanzan su máximo (**`75–92 %`**) en el **solape Londres–NY** (mientras en Tokio Pocket Option suele caer a `50–70 %`).
  - Evidencia empírica en vivo (`2026-12-31 14:30 UTC / 11:30 ARG`, capturas de Quotex demo enviadas por Nico): pares FX **reales (no-OTC)** pagaron **`EUR/JPY 92 % / 92 %`**, **`AUD/JPY 92 % / 90 %`**, **`EUR/AUD 87 % / 90 %`**, **`EUR/GBP 86 % / 90 %`**, **`GBP/USD 86 % / 90 %`** (`1+ min / 5+ min`), y la UI dispone de **`OPERACIÓN PENDIENTE`** nativa (útil para entrar en eventos a hora fija sin bots). *(Pendiente validar paridad demo vs real y horario `00:55 UTC` Tokio.)*
- **Empates (ATM):** Pocket Option, Quotex e IQ Option **Binary** devuelven la apuesta (`tie = refund`); Deriv e IQ Option **Digital** cobran pérdida total (`tie = loss`).

Por eso evaluamos exclusivamente eventos y estructuras de **baja frecuencia, gatillo manual claro y liquidez real**, en los plazos `5 m / 15 m / 30 m / 1 h`, con **`lat = 5 s` y `60 s`**, reportando `EV_75`, `EV_80`, `EV_90` (con `refund`) y `EV_80_tieloss`.

## 2. Datos (`100 %` privados en Kaggle, `s1`/ticks reales Dukascopy)
- **`2018–2022` (`s1` 1 segundo):** `nicolasbuttaro/edgelab-forex-s1-20261230` v3 (`EURUSD`, `GBPUSD`, `XAUUSD`).
- **`2022–2026-09` (ticks reales):**
  - `EURUSD`: `nicolasbuttaro/edgelab-dukascopy-6e-eurusd` (`EURUSD_ticks.parquet`)
  - `GBPUSD`: `nicolasbuttaro/edgelab-dukascopy-6b-gbpusd` (`GBPUSD_ticks.parquet`)
  - `XAUUSD`: `nicolasbuttaro/edgelab-dukascopy-xauusd-ticks-m1` (`XAUUSD_ticks.parquet`, `2022-07..2026-09`, sin duplicar `2022-07` con `s1`)
  - `USDJPY`: `nicolasbuttaro/edgelab-dukascopy-usdjpy-2016-2022` (`2018..2022`) + `nicolasbuttaro/edgelab-dukascopy-6j-usdjpy` (`USDJPY_ticks.parquet`)

## 3. Bloques e hipótesis congeladas

### Bloque 1 — Fixes institucionales y cortes (`lat ∈ {5, 60} s`, `h ∈ {300, 900, 1800} s`)
- **B1a. WM/Reuters Fix `16:00 Europe/London`** (`EURUSD`, `XAUUSD`, `USDJPY`, + `GBPUSD` como control de replicación):
  - Grupos: `EOM` (último día hábil del mes) vs `NON_EOM` (control).
  - Reglas: `FADE_PREFIX_15M` (contra el movimiento `15:45→16:00 UK`), `SHORT_FIX_1600`, `LONG_FIX_1600`.
- **B1b. Fix del BCE `14:15 Europe/Berlin`** (`EURUSD`, `GBPUSD`):
  - Grupos: `ALL_DAYS` y `EOM`.
  - Reglas: `FADE_PREFIX_15M` (contra `14:00→14:15 Berlin`), `SHORT_ECB`, `LONG_ECB`.
- **B1c. Corte diario de opciones FX de NY `10:00 America/New_York`** (`EURUSD`, `GBPUSD`, `USDJPY`):
  - Grupos: `ALL_DAYS` y `EOM`.
  - Reglas: `FADE_PREFIX_30M` (contra `09:30→10:00 NY`), `CONT_PREFIX_30M` (a favor de `09:30→10:00 NY`), `SHORT_NYCUT`.
- **B1d. Fixes de oro LBMA `10:30` y `15:00 Europe/London`** (`XAUUSD`):
  - Grupos: `ALL_DAYS` y `EOM`.
  - Reglas: `FADE_PREFIX_15M`, `SHORT_FIX`, `LONG_FIX`.

### Bloque 3 — Barridas de rango de sesión (`skew < 0`, `lat ∈ {5, 60} s`, `h ∈ {300, 900, 1800, 3600} s`)
- **B3a. Rango Asia (`00:00–06:59 UTC`) barrido en apertura de Londres (`07:00–09:30 UTC`)** en `EURUSD`, `GBPUSD`, `XAUUSD`, `USDJPY`.
- **B3b. Rango Londres (`07:00–12:59 UTC`) barrido en apertura de NY (`13:00–15:30 UTC`)** en `EURUSD`, `GBPUSD`, `XAUUSD`, `USDJPY`.
- Mecánica causal (velas M5 agregadas de `mid` 1 s, **máx. 1 op/día por evento**):
  - `SWEEP_HI_FADE` (SHORT): primera vela M5 con `hi > rng_hi` y `close < rng_hi`.
  - `SWEEP_LO_FADE` (LONG): primera vela M5 con `lo < rng_lo` y `close > rng_lo`.
  - `SWEEP_BOTH_FADE`: la primera que ocurra (HI o LO).
  - Controles obligatorios: `SWEEP_CONT` (mismo instante, dirección opuesta = continuación de ruptura) y `NO_SWEEP_PLACEBO` (días sin barrida al mismo segundo de entrada / dirección aleatoria reproducible).
- Entrada estrictamente causal: `bar_end_s + lat` (`5 s` y `60 s` después del cierre de la vela M5).

## 4. Vara de supervivencia (`PISTA_VIVA` en `DESC`)
Para pasar como candidata `PISTA_VIVA` (nunca promoción ni apertura de `REP`/`HOLDOUT` por sí sola):
1. `n >= 40` operaciones en `DESC` (`2018–2026-09`).
2. `EV_80 > +5,0 %` y **`EV_75 > 0,0 %`** (con `tie = refund`).
3. `t_ev80 >= 2,2`.
4. Estabilidad temporal: **`ea_ev80 > 0` (`2018–2022`) y `la_ev80 > 0` (`2023–2026`)**, y **`ev_yr_ev80 > 0` (años pares) y `od_yr_ev80 > 0` (impares)**.
5. Margen claro contra el control correspondiente (`NON_EOM` en Bloque 1; `SWEEP_CONT` y `NO_SWEEP_PLACEBO` en Bloque 3).
6. Robustez de latencia manual: mantener signo positivo y ventaja entre **`lat = 5 s`** y **`lat = 60 s`**.
7. Se reporta además `skew_lin` y retorno lineal neto (con fill real `bid/ask`) para evaluar cuándo la binaria agrega valor estructural frente al spot lineal.

## 5. Regla de disciplina estadística
- Total de celdas reportadas en `RESULTADOS.json` (incluyendo controles y ambos `lat`), sin ocultar fallidas.
- Cualquier hipótesis que falle claramente queda registrada como `NO_REPETIR` en `FACTORES.jsonl`.
