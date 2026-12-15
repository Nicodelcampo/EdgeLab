# Auditoría Forense Anti-Sesgos (`2026-12-14`)

## 1. `IBS_U20_SECTORES_11ETF` (integridad `HOLDOUT A5`, `% dólar vs R`, ejecución `open+1`)

- **Integridad de partición y solapamientos (`HOLDOUT A5`):** bloques únicos = `['HOLDOUT']`, solapes mismo día/ETF = `0`.
- **Igual peso en dólar (`%` con K66 + `2 bps`):**
  - `DESC`: `+0.2589%/op`, Sharpe `+1.086` (`next_open`: `+0.1648%/op`, Sh `+0.812`).
  - `REP`: `+0.3220%/op`, Sharpe `+1.501` (`next_open`: `+0.2010%/op`, Sh `+0.881`).
  - `HOLDOUT A5`: `+0.2834%/op`, Sharpe `+1.217`, `p_boot = 0.0015`.

## 2. `XS_TAKER_FLOW_7D_DB` (eliminación de look-ahead `0.427%`, prefijo, delisting `-50%` y delay `+4H`)

- **Causalidad por prefijo bit a bit (`< 2024-06-01`):** `prefijo_invariante = True` sobre `711` días.
- **`DESC` estrictamente causal (`40m`):** Sh `0 bps = +0.978`, `10 bps = +0.877`, `40 bps = +0.573`, `p_plac = 0.0025`.
- **`REP` estrictamente causal (`12m`):** Sh `0 bps = +1.380`, `10 bps = +1.200`, `40 bps = +0.670`, `p_plac = 0.0175`.
- **Shock delisting `-50%` si falta `open[D+1]`:** `DESC Sh 10 bps = +1.221`, `REP Sh 10 bps = +1.695`.
- **Ejecución diferida `+4H` (`open 04:00 UTC`):** `DESC Sh 10 bps = +0.830` (`0 bps = +0.950`), `REP Sh 0 bps = +1.281`, `REP Sh 10 bps = +1.110`.
- **Puerta para `HOLDOUT A5`:** `gate_holdout_ok = True`.
