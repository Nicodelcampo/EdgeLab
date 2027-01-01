# Pre-registro DESC: `binarias_relojes_y_macro_desc_20261231`

Estado: `PREREGISTRO_DESC` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=12.0; ops_rep=300; potencia_rep=0.80; bruto_sd=0.20

## 1. Objetivo
Evaluar en `DESC` A5 las **`4` familias de relojes institucionales y eventos macro** para opciones binarias `5 m` y `15 m` (en la ventana de FX real y alto payout `80–92 %`) que habían quedado pendientes tras `binarias_ventana_alto_payout_desc_20261231`.

## 2. Universo y datos
- **`10` pares G7 FX:** `EURUSD, GBPUSD, USDJPY, EURJPY, GBPJPY, EURGBP, AUDUSD, AUDJPY, USDCAD, USDCHF`
- **`EURCHF`** (extra para `M2_ECB_1415CET_PREFIX`) y **`XAUUSD`** (para `M1`, `M3`, `M4`), todos en Dukascopy M1 real `bid/ask` (`2016–2026-09`, `DESC` A5).
- Calendario macro exacto: **`config/noticias/calendario_usd_tier1.csv`** (`2.823` eventos Tier-1 con timestamp UTC exacto).

## 3. Cuatro familias pre-registradas (`h = 5 m, 15 m`)

1. **`M1_US_MACRO_POST_SPIKE` (`08:30 NY` y `10:00 NY`, timestamps exactos de `calendario_usd_tier1.csv`):**
   - Si `|ret(t0-1m → t0+lag)| > rolling_60d_p75` causal (`shift(1)`), entrar a **`+2 min` y `+5 min`** (`FADE` y `CONT`, `h = 5 m, 15 m`) en `ALL10`, `MAJ4`, `JPY4` y `XAUUSD`.
   - **Placebo exacto:** días **sin evento** al mismo reloj (`08:30`/`10:00 NY`).
2. **`M2_ECB_1415CET_PREFIX` (`14:15 Europe/Berlin` = `13:15 UK`):**
   - Misma lógica de `M2_WMR_DAILY_PREFIX`: si `|ret 14:00→14:14 CET| > rolling_60d_p75` causal, entrar a **`14:16 CET`** (`FADE` y `CONT`, `h = 5 m, 15 m`) en `EUR_4` (`EURUSD, EURGBP, EURJPY, EURCHF`) y `ALL_EUR6` (`+ GBPUSD, USDJPY`).
   - **Controles:** `WEAK (<= p75)` y placebo **`12:15 CET`**.
3. **`M3_FOMC_POST_STATEMENT` (`FOMC` de `calendario_usd_tier1.csv`, sin `FOMC_MINUTES`):**
   - Entrar **`+5 min` tras el comunicado** (`t0+5m`, típicamente `14:05 NY`) y **`+5 min` tras el inicio de la conferencia** (`t0+35m`, típicamente `14:35 NY`), usando `sign(ret(t0-1m → t_ent))` (`FADE` y `CONT`, `h = 5 m, 15 m`) en `ALL10` y `XAUUSD`.
4. **`M4_LBMA_GOLD_FIX_PREFIX` (`10:30` y `15:00 Europe/London` en `XAUUSD`):**
   - Si `|ret 15m pre-fix| > rolling_60d_p75` causal, entrar **`+1 min`** (`10:31` y `15:01 UK`, `FADE` y `CONT`, `h = 5 m, 15 m`) vs `WEAK (<= p75)` y placebo **`12:30 UK`**.

## 4. Métricas y criterios `DESC`
- `n`, `n_days`, `ops_mes`, `WR`, `tie_pct`, `p_BE_ref`, `p_BE_lose_tie`, `EV_75`, `EV_80`, `EV_85`, `EV_90`, **`EV_80_pen025`**, `t_cl_ev80`, `t_cl_ev90`, `ea/la` (`<= 2021` vs `>= 2022`), `ev/od`, `raw_bps`.
- Control global: **`max_null` (`10.000` perms `sign-flip` agrupadas por día sobre `EV_80`)**.
- Ninguna familia M1 abre `REP` directo: si sobrevive `max_null` con `EV_80 >= +6,0 %` y `EV_80_pen025 > +3,0 %`, **siguiente paso obligatorio = verificación al segundo en `ticks/s1`** antes de cualquier `PREREGISTRO_REP`.
