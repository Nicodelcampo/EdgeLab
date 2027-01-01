# Pre-registro DESC: `binarias_ventana_alto_payout_desc_20261231`

Estado: `PREREGISTRO_DESC` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=15.0; ops_rep=350; potencia_rep=0.85; bruto_sd=0.20

## 1. Objetivo y ventana estricta de alto payout
Buscar **nuevas estrategias de opciones binarias `5 min` y `15 min`** dentro de la ventana **`08:00–17:00 Europe/London`** (sesión Londres + solape Londres–NY, donde Quotex / Pocket Option / IQ Option `Binary` pagan **`80–92 %`** en FX real no-OTC), **excluyendo explícitamente `15:45–16:15 UK` (`WMR`)** para ortogonalidad total respecto de `M2_WMR_DAILY_PREFIX`.

## 2. Universo y datos
- **`10` pares G7** en Dukascopy M1 real `bid/ask` (`2016-01..2026-09` `DESC` A5): `EURUSD, GBPUSD, USDJPY, EURJPY, GBPJPY, EURGBP, AUDUSD, AUDJPY, USDCAD, USDCHF`.
- Calendario macro: `us_market_events_calendar_2006_2026.parquet` (desde `nicolasbuttaro/edgelab-nt8-m1-futuros`).

## 3. Cuatro familias pre-registradas (`h = 5 min` y `h = 15 min`)

1. **`B1_LDN_OPEN_STOPRUN_FADE` (`08:00–08:45 UK`):**
   - Rango asiático `00:00–07:59 UK`. Primera vela M1 en `08:00–08:45 UK` que barre el borde (`high > hi_asia` o `low < lo_asia`) y cierra **de vuelta adentro** del rango (falsa ruptura / stop-run).
   - Evaluar `FADE` y `CONT` en `h = 5 m, 15 m` (canasta `10` pares, `MAJORS_4` y `JPY_4`) vs **placebo `12:00–12:45 UK`**.
2. **`B2_US_MACRO_POST_SPIKE` (`08:30 NY` = `13:30 UK` y `10:00 NY` = `15:00 UK`):**
   - En fechas exactas del calendario macro `us_market_events_calendar_2006_2026.parquet`: si el impulso inicial `|ret 08:30→08:32|` o `|ret 08:30→08:35| > rolling_60d_p75` causal (ídem `10:00 NY`), entrar a **`+2 min` y `+5 min`** (`FADE` y `CONT`, `h = 5 m, 15 m`).
   - **Placebo exacto:** días **sin evento** al mismo reloj exacto.
3. **`B3_NYSE_OPEN_FX_SPILLOVER` (`09:30 NY` = `14:30 UK`, pico `90–92 %` en Quotex):**
   - Si `|ret 09:30→09:45 NY| > rolling_60d_p75` causal, entrar a `09:46 NY` (`h = 5 m, 15 m`, `FADE` y `CONT`) en canasta `10` pares y sub-canasta `JPY_4` (`USDJPY, EURJPY, GBPJPY, AUDJPY`).
   - **Controles:** `WEAK (<= p75)` y **placebo `11:30 NY`**.
4. **`B4_OVERLAP_EXHAUSTION_FADE` (`09:00–15:30 UK`, excluye noticias `08:30/10:00 NY ± 15 m` y `WMR 15:45–16:15 UK`):**
   - **`B4a`:** racha de `5` velas M1 consecutivas del mismo signo con `|ret_5m| > rolling_p90` causal (cooldown `60 min`/par) → `FADE` (`h = 5 m, 15 m`).
   - **`B4b`:** exceso `|ret_15m| > 2,5 × rolling_60d_std_15m` causal (cooldown `60 min`/par) → `FADE` (`h = 5 m, 15 m`).

## 4. Métricas obligatorias y criterios `DESC`
- `n`, `n_days`, `ops_mes`, `WR`, `tie_pct`, `p_BE_ref`, `p_BE_lose_tie`, `EV_75`, `EV_80`, `EV_85`, `EV_90`, **`EV_80_pen025`** (penalización conservadora `-0,25 bp` en strike de entrada), `t_cl_ev80`, `t_cl_ev90`, `ea/la` (`2016–2021` vs `2022–2026`), `ev/od`, `raw_bps`.
- Control de multiplicidad: **`max_null` (`10.000` permutaciones `sign-flip` agrupadas por día sobre `EV_80`)**.
- **Regla para avanzar:** ninguna familia M1 abre `REP` directo; si sobrevive `max_null` con `EV_80 >= +6,0 %` y `EV_80_pen025 > +3,0 %`, **siguiente paso obligatorio = verificación al segundo en `ticks/s1`** antes de cualquier `PREREGISTRO_REP`.
