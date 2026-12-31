# Pre-registro de lectura única de `REP` — Cartera global congelada `SCHERMAN_S3 + S1`

Estado: `PREREGISTRO_REP` (autorizado explícitamente por Nico el `2026-12-31`; **una única lectura de `REP`**, **cero `HOLDOUT`**).
Rama / código congelado de referencia: `gemini/ticks-forex-y-binarias-20261230`, commit **`4ecb1e7cc`** (`docs/research/cartera_global_scherman_20261230/`).

## 1. Reglas congeladas (cero cambios, cero re-optimización)
- **`SCHERMAN_S3`** (`10` índices globales sin cherry-picking, incl. `CHEIDXCHF`: `ES, NQ, EMD, YM, AUS, CHE, ESP, EUS, FRA, JPN`):
  - Entrada (`lat = 1` apertura siguiente): `3` cierres bajistas consecutivos (`C[t] < C[t-1] < C[t-2] < C[t-3]`), `C[t] < SMA5[t]`, `SMA200[t] > SMA200[t-1]`.
  - Salida (cierre): primer `C > SMA5` o `max_hold = 60` sesiones.
- **`SCHERMAN_S1` (`L5`, `BB30`)** (`Core 3`: `YM+VXD, NQ+VXN, XAU+GVZ`; `Core 4`: suma `XAG+GVZ`):
  - Entrada (`lat = 1` apertura siguiente): `C[t] <= min(C[t-5..t-1])`, `vol[t] < max(vol[t-5..t-1])`, `BB30_lo[t] < C[t] < SMA30[t]`.
  - Salida (cierre): `C > SMA30` o `C < BB30_lo` o `max_hold = 45` sesiones.
- **Costos canónicos RT:** `2,0 pb` (`ES, NQ, YM`), `2,5 pb` (`EMD`), `4,0 pb` (`AUS, CHE, ESP, EUS, FRA, JPN, XAU`), `6,0 pb` (`XAG`). Se reportan tanto **`1×`** como **`2×`** (adverso).

## 2. Partición estricta (`A5`)
- **Sólo meses `REP`** (`a5_meses(año)[mes] == "REP"`) con fecha estrictamente `< 2026-10-01` (`HOLDOUT_UTC = 2026-09-30T22:00:00Z`).
- **Prohibido** leer, imprimir o calcular cualquier métrica sobre meses `HOLDOUT` o fechas `>= 2026-10-01`.

## 3. Endpoints primarios y benchmarks
- **Primarios (`2016–2026-09 REP`):**
  - `GLOBAL_50S3_50S1_C3`: `50 % S3_GLOBAL_ALL10 + 50 % S1_CORE3` (referencia `DESC`: `Sharpe +1,377`, `ret +4,63 %/año`).
  - `GLOBAL_50S3_50S1_C4`: `50 % S3_GLOBAL_ALL10 + 50 % S1_CORE4` (referencia `DESC`: `Sharpe +1,291`, `ret +5,20 %/año`, `MaxDD -4,05 %`).
- **Secundarios:** `EQ5_REF`, `S3_GLOBAL_ALL10`, `S3_NON_US_ALL6`, `S1_CORE3`, `S1_CORE4`, `BENCH_IBS_ES`, `BENCH_PANICO_ES`, **`FUT06_EQ4_FIXED` / `FUT06_EQ4_VT20`** (`2006–2026-09 REP`), desglose por las `14` piernas individuales (entrada en `REP` + sensibilidad entrada **y** salida en `REP`), y matriz de correlación diaria en `REP`.

## 4. Regla de veredicto fijada ANTES de mirar `REP`
- **`CONFIRMA`:** en `C3` o `C4`, `Sharpe_REP >= +0,50`, `ret_2x_REP > 0`, retención `>= 40 %` frente a `DESC`, `t_daily_REP >= 1,65` (`p_one_sided <= 0,05`), y `>= 60 %` de las `14` piernas individuales positivas netas en `REP`.
- **`NO_CONCLUYENTE / EN_SEGUIMIENTO`:** `0 < Sharpe_REP < +0,50` o `t_daily_REP < 1,65` (o `< 60 %` de piernas positivas).
- **`DESCARTA (NO_REPETIR)`:** `Sharpe_REP <= 0` o `ret_2x_REP <= 0`.
