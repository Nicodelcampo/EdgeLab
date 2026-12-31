# Pre-registro de lectura única de `HOLDOUT` A5 — `WMR_1600UK EOM` (`GBPUSD` + `EURUSD`)

Estado: `EJECUTADO` — ver [RESULTADO_HOLDOUT.md](RESULTADO_HOLDOUT.md) (**autorizado explícitamente por Nico el `2026-12-31`: «abri el holdout de la prioridad 3»**).
Referencias congeladas: [EXPLORACION.md](EXPLORACION.md), [PREREGISTRO_REP.md](PREREGISTRO_REP.md), [RESULTADO_REP.md](RESULTADO_REP.md) y [RESULTADO_REP.json](RESULTADO_REP.json).
Nota de contexto (Stage 2 `flujos_settlement_institucionales_20261231`): en futuros CME `6B`/`6E`, el tramo `2006–2017` pre-Dukascopy fue plano/negativo en bruto (`6B -1,77 bp`, `6E -0,01 bp`), mientras que `2018–2026` fue positivo (`6B +0,68 bp`, `6E +1,57 bp`). Este `HOLDOUT` mide estrictamente `2018-01-01 .. 2026-09-30` (`A5 == "HOLDOUT"`).

## 1. Reglas congeladas (cero re-optimización, cero grilla)
- **Primaria individual:** `GBPUSD · WMR_1600UK · EOM` (último día hábil del mes) · `SHORT_FIX_1600` · `lat = 60 s` (`16:01:00 → 16:31:00 Europe/London`, `h = 1800 s`).
- **Primaria de familia:** canasta equiponderada `GBPUSD + EURUSD · EOM · SHORT_FIX_1600 · 16:01:00 → 16:31:00 UK (h = 1800 s)`.
- **Controles obligatorios (informativos):** `NON_EOM`, `T-1 EOM`, `lat = 5 s` (`16:00:05 → 16:30:05 UK`).
- **Tres escalones de costo spot FX prop (informativos en cada celda):**
  1. `lin_raw_bps`: `bid/ask` real Dukascopy (`(1 - ask_out / bid_in) * 1e4`).
  2. `lin_prop_5usd_bps`: `lin_raw_bps - 0,45 bp` (comisión RT `\$5/lote` tipo FundedNext sobre spot Dukascopy).
  3. `lin_prop_cons_bps`: retorno `mid` menos `config/costos/forex_props_costos.json` (`1,6 bp` `GBPUSD`, `1,2 bp` `EURUSD`).
- **Combinado informativo `REP + HOLDOUT`:** se reporta la unión de `RESULTADO_REP.json` y `RESULTADO_HOLDOUT.json` (`~45` días `EOM`).

## 2. Partición estricta (`A5`)
- **Sólo meses `HOLDOUT`** (`a5_meses(año)[mes] == "HOLDOUT"`, `2018-01-01 .. 2026-09-30`, `time_utc_ns < 2026-09-30T22:00:00Z`).
- **Cero `HOLDOUT_SELLADO`:** no se toca ningún dato `>= 2026-10-01` ni `C:\EdgeLab\HOLDOUT_SELLADO`.

## 3. Regla de veredicto (fijada ANTES de leer `HOLDOUT`)
- **`CONFIRMA` (`PISTA_VIVA`):** en la primaria individual (`GBPUSD`) o en la canasta (`GBPUSD + EURUSD`), **`EV_80 >= +10 %`** (`tie = refund`), **`t_ev80 >= 1,65`** (`p_one_sided <= 0,05`), y brecha **`WR_EOM − WR_NON_EOM >= +10 pp`**.
- **`NO_CONCLUYENTE`:** `EV_80 > 0` en al menos una primaria sin cumplir todos los umbrales de `CONFIRMA`.
- **`DESCARTA` (`NO_REPETIR`):** `EV_80 <= 0` en ambas primarias.
