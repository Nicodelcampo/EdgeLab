# Pre-registro DESC: `familias_ortogonales_props_desc_20261231`

Estado: `PREREGISTRO_DESC` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=12.0; ops_rep=300; potencia_rep=0.80; bruto_sd=0.15

## 1. Objetivo
Buscar **familias intradía ortogonales** (plano diario antes de `16:55 NY`, cero overnight, `fric_R <= 0,08`, decorrelacionadas de `PROP_B2_LIMPIA` = `ORB_NQ + RUPTURA_PREVIA + ORO_MADRUGADA + BCE_SIGUE`) sobre activos **no-Nasdaq** y con **costos canónicos reales**.

## 2. Cuatro familias pre-registradas (`SOLO DESC` A5)

### `P1_BONDS_DIV_Y_REVERSION` (`ZN`, `ZB`, 2006–2026-09 CME M1 NT8)
- **P1a (reversión matinal):** si `|ret 08:00→09:45 NY| > rolling_60d_p75` causal (`shift(1)`), entrar `FADE` a las `09:50 NY` → `15:00 NY`, `SL = 0,50 / 0,75 ATR20`, `TP = EOD` o `1,5 R`.
- **P1b (divergencia bonos–equity vs `ES`):** comparar signo de `ret_bond(08:25→09:45 NY)` vs `ret_ES(08:25→09:45 NY)` cuando `|ret_bond| > rolling_60d_p75` causal: `FADE` cuando se mueven en el **mismo sentido** (quiebre de correlación negativa) y `CONT` cuando divergen.
- **Controles:** `WEAK (<= p75)` y placebo `11:30 → 15:00 NY`.

### `P2_ENERGY_METALS_OPEN_Y_EIA` (`CL`, `NG`, `HG`, `SI`, 2006–2026-09 CME M1 NT8)
- **Costos canónicos (`2–5 bp` RT en futuros CME, NO CFDs Dukascopy).** Reportar también Micro (`MCL`, `MHG`, `SIL`).
- **P2a (apertura pit):** `09:00 NY` en `CL/NG`, `08:20 NY` en `HG/SI`. Cuando `|ret 18:00→open-5m| > rolling_60d_p75` causal, evaluar `FADE` y `CONT` desde `open+5m → 14:20 NY`, `SL = 0,50 / 0,75 ATR20`, `TP = EOD` o `2,0 R`.
- **P2b (deriva post-EIA):** `CL` miércoles `10:30 NY`, `NG` jueves `10:30 NY`. Señal `ret(10:29→10:35 NY)`, entrada a **`10:36 NY`** (`lat = 6 min`, libro normalizado) → `14:20 NY` (`CONT` y `FADE`, todos y `|shock| > rolling_60d_p60` causal). **Placebo exacto:** días **no-EIA** a las `10:36 → 14:20 NY`.

### `P3_FX_INTRADAY_LDN_FADE` (`10` pares G7 Dukascopy M1 bid/ask real, 2016–2026-09)
- Universo: `EURUSD, GBPUSD, USDJPY, EURJPY, GBPJPY, EURGBP, AUDUSD, AUDJPY, USDCAD, USDCHF`.
- **P3a (`FADE` Londres → cierre NY):** cuando `|ret 02:00→08:00 NY| > rolling_60d_p75` causal, `FADE` de `08:05 → 16:00 NY`, `SL = 0,60 / 0,80 ATR20` (`fric_R <= 0,025`), `TP = 1,0 R / 1,5 R / EOD`, evaluado en canasta `10` pares y por par (vs `WEAK` y `CONT`).
- **P3b (corte transversal dólar-neutral intradía):** cada día, Long `2` pares más caídos vs Short `2` pares más subidos en `02:00→08:00 NY`, mantenido `08:05 → 16:00 NY` (plano diario, cero swap).

### `P4_DAX_US_LEAD_GAP` (`DEUIDXEUR` bid/ask real 2016–2026-09 + `ES` previo causal)
- Ventana `09:05 → 17:20 Europe/Berlin`, `SL = 0,60 ATR20`, `TP = EOD` / `1,5 R`.
- **(a)** `FADE` del gap nocturno DAX (`open 09:00 / prev_close 17:30 - 1`) si `|gap| > rolling_60d_p75` causal.
- **(b)** convergencia cuando DAX abre en contra del retorno cash previo de `ES` (`|ES_ret| > rolling_60d_p60` causal).

## 3. Reglas de simulación, costos y filtros `DESC`
- Estrictamente `a5_bloque(td) == "DESC"`, `< 2026-09-30T22:00:00Z`, `enderezar_reloj` (K76), exclusión de festivos/medias sesiones y días de roll.
- Ambigüedad intrabar M1 conservadora: **`SL` primero**.
- Multiplicidad global: **`max_null` (`10.000` permutaciones `sign-flip` agrupadas por día)** sobre todas las celdas primarias.
- Criterios para avanzar (sin abrir `REP` sin OK de Nico): `t_cl_net > q95_max_null`, `fric_R <= 0,08`, neto positivo en `1×` y `2×`, y **baja correlación (`|r| < 0,25`)** frente a `ORB_NQ`, `RUPTURA_PREVIA` y `PROP_B2_LIMPIA`.
