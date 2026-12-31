# Pre-registro HOLDOUT: `binarias_flujos_alta_frecuencia_20261231` (`M2_WMR_DAILY_PREFIX`)

Estado: `EJECUTADO` — Veredicto `HOLDOUT`: **`CONFIRMA_HOLDOUT`** ([RESULTADO_HOLDOUT.md](RESULTADO_HOLDOUT.md); **lectura única `A5 == "HOLDOUT"`**, `< 2026-09-30T22:00:00Z`; **cero `HOLDOUT_SELLADO >= 2026-10-01`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=17.5; ops_rep=560; potencia_rep=0.98; bruto_sd=0.25
Autorización explícita: Nico (`2026-12-31`, chat: *"autorizo abrir el holdout"*).
Antecedentes congelados: [IDEAS.md](IDEAS.md) · [EXPLORACION.md](EXPLORACION.md) · [PREREGISTRO_REP.md](PREREGISTRO_REP.md) · [RESULTADO_REP.md](RESULTADO_REP.md) (`CONFIRMA_REP`: `BASKET WR 60,78 %`, `EV_80 +9,90 %`, `t_cl +2,387`, `5/5` pares, brecha `+7,34 pp`).

---

## 1. Regla congelada (copia 1:1 de `PREREGISTRO_REP.md`, cero cambios)
- **Señal causal:** `ret_pre = mid(15:59:55 Europe/London) / mid(15:45:00 Europe/London) - 1`.
- **Filtro causal:** operar únicamente si `|ret_pre| > rolling_60d_p75` calculado sobre las **60 sesiones previas** (`shift(1)` estricto, mínimo 20 días previos). Para calentar el umbral rodante sólo se cargan fechas `A5 in ("DESC", "REP", "HOLDOUT")` estrictamente **anteriores** al día evaluado (`< 2026-09-30T22:00:00Z`; **cero `HOLDOUT_SELLADO >= 2026-10-01`**).
- **Dirección:** **`FADE_PREFIX`** (`-sign(ret_pre)`).
- **Primaria de familia (canasta equiponderada, 5 pares):** `USDJPY`, `EURUSD`, `EURGBP`, `GBPJPY`, `GBPUSD` · entrada **`16:01:00 UK` (`lat = 60 s`)** · expiración **`h = 300 s` (`16:01:00 → 16:06:00 UK`)**.
- **Controles informativos (idénticos a `REP`):** `WEAK (<= p75)`, `PLC14UK` (`14:01 → 14:06 UK`), `H900` (`15 min`, Deriv compat), `L5` (`5 s` latencia).

## 2. Métricas obligatorias
- **Binarias:** `WR`, `tie_pct`, **`p_BE_refund`**, **`p_BE_lose_tie`**, `EV_75`, `EV_80`, `EV_85`, `EV_90` (`tie=refund` y `tie=loss`), `t_cl_ev80`, `t_cl_ev90`, `p_cl_ev80` (1 cola, agrupado por día).
- **Spot FX lineal (3 escalones):** `raw_bps`, `prop_5usd_bps`, `prop_cons_bps`.
- **Desglose anual** por año en `HOLDOUT` A5 y **comparativa `DESC → REP → HOLDOUT`**.

## 3. Regla de veredicto (fijada ANTES de leer `HOLDOUT`)
- **`CONFIRMA_HOLDOUT` (`PISTA_VIVA`):** en `BASKET_L60_H300_FADE` se cumplen **todas** estas condiciones:
  1. `EV_80 >= +6,0 %` (`tie = refund`),
  2. `t_cl_ev80 >= +1,65` (`p_one_sided <= 0,05`),
  3. `EV_80 > 0` en **`>= 4/5` pares**,
  4. brecha **`WR_FADE − WR_PLC14UK >= +6,0 pp`**.
- **`NO_CONCLUYENTE`:** `EV_80 > 0` en `BASKET_L60_H300_FADE` sin cumplir los 4 criterios.
- **`DESCARTA` (`NO_REPETIR`):** `EV_80 <= 0` en `BASKET_L60_H300_FADE`.
