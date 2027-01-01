# Pre-registro DESC: `bonos_continuacion_stop_ancho_desc_20261231`

Estado: `PREREGISTRO_DESC` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=10.0; ops_rep=250; potencia_rep=0.80; bruto_sd=0.15

## 1. Motivación
En `familias_ortogonales_props_desc_20261231` (`P1a`/`P1b`), `FADE` matinal en bonos del Tesoro (`ZN`/`ZB`) perdió fuerte en **bruto** (`ZN -0,1014 R`, `t_gr = -3,17`; `ZB -0,0969 R`, `t_gr = -2,73` vs `WEAK -0,015/-0,010` y placebo `11:30 -0,014/-0,035`), y `P1b_ZB_DIV_CONT` dio `+0,1176 R` bruto — **con `corr_all = +0,024` vs `PROP_B2_LIMPIA`**. Sin embargo, los stops angostos (`SL = 0,50–0,75 ATR20`) metían `fric_R = 0,13–0,20`. Acá testeamos limpiamente la hipótesis de **continuación (`CONT`) con stop ancho (`SL >= 1,25 ATR20` / `NO_SL`)** para bajar `fric_R <= 0,06–0,08`.

## 2. Regla y grilla congelada (`SOLO DESC` A5)
- **Activos:** `ZN` (`2006–2026-09`), `ZB` (`2011–2026-09`) CME M1 NT8 (costos canónicos `1×` base y `2×` adverso) + canasta `ZN + ZB` equiponderada en R.
- **Fuentes auxiliares:** `ES` (filtro `DIV_ES`), `config/noticias/calendario_usd_tier1.csv` (filtro `MACRO_0830`).
- **Ventanas de señal (`|ret_pre| > rolling_60d_p75` causal `shift(1)`):**
  - `W1`: `08:00→09:45 NY`, entrada `09:50 NY` → `15:00 NY`.
  - `W2`: `08:25→09:00 NY`, entrada `09:05 NY` → `15:00 NY`.
  - `W3`: `08:25→09:45 NY`, entrada `09:50 NY` → `15:00 NY`.
- **Stops:** `SL = 1,25 ATR20`, `1,50 ATR20`, `2,00 ATR20`, y `NO_SL` (cierre forzado `15:00 NY`, riesgo normalizado por `1,0 ATR20`).
- **Sub-filtros:** `ALL`, `MACRO_0830` (días con dato Tier-1 `08:30 NY` de `calendario_usd_tier1.csv`), `DIV_ES` (bono y `ES` divergen en `08:25→09:45 NY`).
- **Controles:** `WEAK (<= p75)`, `FADE`, y placebo `11:30 → 15:00 NY`.
- **Control de multiplicidad:** `max_null` (`10.000` perms `sign-flip` agrupadas por día).
- **Criterios para avanzar (sin abrir `REP` sin OK de Nico):** `t_cl_net > q95_max_null`, `fric_R <= 0,08`, neto positivo en `1×` y `2×`, consistencia `ea/la` y `ev/od`, y baja correlación (`|r| < 0,25`) vs `PROP_B2_LIMPIA`.
