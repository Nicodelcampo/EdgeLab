# Pre-registro de lectura única de `REP` — `WMR_1600UK EOM` (`GBPUSD` + `EURUSD`)

Estado: `PREREGISTRO_REP` (**BORRADOR — pendiente de autorización explícita de Nico antes de leer `REP`**; **cero `HOLDOUT`**).
Rama / referencia congelada: `gemini/ticks-forex-y-binarias-20261230`, commits `be50644b8` ([EXPLORACION.md](EXPLORACION.md)) y `40a4a0884` (`docs/research/fx_pistas_vivas_profundizacion_20261231/EXPLORACION.md`).

## 1. Reglas congeladas (cero re-optimización, cero grilla)
- **Primaria individual:** **`GBPUSD · WMR_1600UK · EOM` (último día hábil del mes) · `SHORT_FIX_1600` · `lat = 60 s` (`16:01:00 → 16:31:00 Europe/London`, `h = 1800 s`)**.
  - Referencia `DESC` (`2018–2026-07`): `n = 59`, `WR = 69,5 %`, `EV_80 = +25,1 %` (`t = +2,31`), `EV_90 = +32,0 %` vs `NON_EOM` (`47,2 %`, `EV_80 = -15,0 %`, `t = -5,87`).
- **Primaria de familia (mayor potencia):** **Canasta equiponderada `GBPUSD + EURUSD · EOM · SHORT_FIX_1600 · 16:01 → 16:31 UK (h = 1800 s)`**.
  - Referencia `DESC`: `n = 120`, `WR = 65,8 %`, `EV_80 = +18,5 %` (`t = +2,36`), `EV_90 = +25,1 %`.
- **Controles obligatorios (informativos):** `NON_EOM` (mismo reloj), `T-1 EOM` (penúltimo día hábil), `lat = 5 s` (`16:00:05 → 16:30:05 UK`) y retorno lineal neto de `bid/ask` real.

## 2. Partición estricta (`A5`)
- **Sólo meses `REP`** (`a5_meses(año)[mes] == "REP"`, `2018-01-01 .. 2026-09-30`, `time_utc_ns < 2026-09-30T22:00:00Z`).
- **Cero `HOLDOUT`:** prohibido leer, imprimir o calcular cualquier métrica sobre meses `HOLDOUT` o fechas `>= 2026-10-01`.

## 3. Potencia esperada y regla de veredicto (fijada ANTES de leer `REP`)
- **Muestra esperada en `REP` (`2018–2026-09`, `~17` meses `REP`):** `n ≈ 17` en `GBPUSD` solo (`MDE80` de `WR` `≈ +26 pp` sobre `50 %`) y **`n ≈ 34` en la canasta `GBPUSD + EURUSD`**.
- **`CONFIRMA` (`PISTA_VIVA`):** en la primaria individual (`GBPUSD`) o en la canasta (`GBPUSD + EURUSD`), **`EV_80 >= +10 %`** (`WR >= 61,1 %`, `tie = refund`), **`t_ev80 >= 1,65`** (`p_one_sided <= 0,05`), y brecha **`EOM − NON_EOM >= +10 pp` de `WR`**.
- **`NO_CONCLUYENTE / EN_SEGUIMIENTO`:** `EV_80 > 0` (`WR > 55,6 %`, signo correcto) pero `t_ev80 < 1,65` o brecha `< +10 pp`.
- **`DESCARTA (NO_REPETIR)`:** `EV_80 <= 0` (`WR <= 55,6 %`) en ambas primarias.

## 4. Requisito previo de ejecución
- No correr en Colab hasta recibir autorización explícita de Nico (`"autorizo REP WMR_1600UK EOM"`).
- Paralelamente (fuera de Dukascopy), verificar en cuenta real de Quotex / IQ Option (Binary, nunca Digital) / Pocket Option el payout y la ausencia de bloqueo a las `15:59–16:01 UK` en `EOM`.
