# Pre-registro REP: `binarias_flujos_alta_frecuencia_20261231` (`M2_WMR_DAILY_PREFIX`)

Estado: `EJECUTADO` — Veredicto `REP`: **`CONFIRMA_REP`** (`PISTA_VIVA`; ver [RESULTADO_REP.md](RESULTADO_REP.md)). (**lectura única `A5 == "REP"`**, `< 2026-09-30T22:00:00Z`; **cero `HOLDOUT`, cero `HOLDOUT_SELLADO >= 2026-10-01`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=17.5; ops_rep=375; potencia_rep=0.95; bruto_sd=0.25
Autorización explícita: Nico (`2026-12-31`: *"investiga en internet donde si podria funcionar y luego abrilo"*).
Antecedente congelado: [IDEAS.md](IDEAS.md) · [EXPLORACION.md](EXPLORACION.md) · [RESULTADOS.json](RESULTADOS.json).

---

## 1. Regla congelada (cero re-optimización, cero grilla)
- **Señal causal:** `ret_pre = mid(15:59:55 Europe/London) / mid(15:45:00 Europe/London) - 1`.
- **Filtro causal:** operar únicamente si `|ret_pre| > rolling_60d_p75` calculado sobre las **60 sesiones previas** (`shift(1)` estricto, mínimo 20 días previos). Para calentar el umbral rodante sólo se cargan fechas `A5 in ("DESC", "REP")` anteriores al día evaluado (`< 2026-09-30T22:00:00Z`; **cero `HOLDOUT`**).
- **Dirección:** **`FADE_PREFIX`** (`-sign(ret_pre)`).
- **Primaria de familia (canasta equiponderada, 5 pares):** `USDJPY`, `EURUSD`, `EURGBP`, `GBPJPY`, `GBPUSD` · entrada **`16:01:00 UK` (`lat = 60 s`)** · expiración **`h = 300 s` (`16:01:00 → 16:06:00 UK`)**.
- **Primarias individuales (informativas de referencia):** `USDJPY` y `EURUSD` (`L60`, `H300`).
- **Controles y diagnósticos (informativos):**
  - `WEAK (<= p75)` a las `16:01 → 16:06 UK`.
  - `PLC14UK` (`14:01 → 14:06 UK` con el mismo filtro causal `> rolling_60d_p75`).
  - `H900` (`15 min`, `16:01 → 16:16 UK`, por compatibilidad con `Deriv Rise/Fall` cuyo `min_dur = 15m` en FX real).
  - `L5` (`5 s`, `16:00:05 → 16:05:05 UK`).

## 2. Métricas obligatorias
- **Binarias:** `WR`, `tie_pct`, **`p_BE_refund = (1 - WR - tie) / WR * 100`**, **`p_BE_lose_tie = (1 - WR) / WR * 100`**, `EV_75`, `EV_80`, `EV_85`, `EV_90` (`tie=refund` y `tie=loss`), `t_cl_ev80`, `t_cl_ev90`, `p_cl_ev80` (1 cola, agrupado por día).
- **Spot FX lineal (3 escalones):** `raw_bps` (`bid/ask` real Dukascopy), `prop_5usd_bps` (`raw - 0,45 bp`), `prop_cons_bps` (`mid` menos [forex_props_costos.json](../../../config/costos/forex_props_costos.json)).
- **Desglose anual** por año disponible en `REP` y retención respecto de `DESC`.

## 3. Regla de veredicto (fijada ANTES de leer `REP`)
- **`CONFIRMA_REP` (`PISTA_VIVA`):** en `BASKET_L60_H300` se cumplen **todas** estas condiciones:
  1. `EV_80 >= +6,0 %` (`tie = refund`),
  2. `t_cl_ev80 >= 1,65` (`p_one_sided <= 0,05`),
  3. `EV_80 > 0` en **`>= 4/5` pares**,
  4. brecha **`WR_FADE − WR_PLC14UK >= +6,0 pp`**.
- **`NO_CONCLUYENTE`:** `EV_80 > 0` en `BASKET_L60_H300` sin cumplir todos los criterios de `CONFIRMA_REP`.
- **`DESCARTA` (`NO_REPETIR`):** `EV_80 <= 0` en `BASKET_L60_H300`.
