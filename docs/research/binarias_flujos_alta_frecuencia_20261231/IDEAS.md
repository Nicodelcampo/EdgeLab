# Pre-registro exploratorio: `binarias_flujos_alta_frecuencia_20261231`

Estado: `PRE-REGISTRADO` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=15; ops_rep=300; potencia_rep=0.75; bruto_sd=0.25

> Nota de gobernanza: cumple estrictamente `config/necesidades.json` (`ops_mes >= 4` y `ops_rep >= 100` en canasta/mecanismos), sin repetir `F-BINARIAS-SPOT-CONTINUAS-NO` ni `ECB/LBMA/SWEEP_CONT`. No se abre `REP` ni `HOLDOUT` sin autorización explícita de Nico y verificación previa de `encaje` + `potencia`.

## 1. Tres mecanismos institucionales de alta frecuencia (`>= 4 días/mes`)

1. **`M1_GOTOBI_CRUCES_TICKS`** *(flujo obligado de importadores japoneses, `~5 días/mes/par`)*:
   - **Regla:** venta (`SHORT`) en el fixing de Tokio `00:55:00 UTC` (`09:55 JST`) en días **Gotobi** (`5, 10, 15, 20, 25, 30` o hábil previo si cae sábado/domingo).
   - **Pares:** `USDJPY`, `EURJPY`, **`GBPJPY`** (ticks Tanda 2 recién subidos).
   - **Control:** días **NO-Gotobi** al mismo segundo `00:55:00 UTC`.
   - **Horizontes / latencias:** `h = 300 s, 900 s, 1800 s`; `lat = 1 s, 5 s, 60 s`.

2. **`M2_WMR_DAILY_PREFIX_REVERSAL_TICKS`** *(reversión de flujo forzado WMR diario, `~5,2 días/mes/par`)*:
   - **Regla:** en el fix diario `WMR 16:00 UK`, operar **`FADE_PREFIX`** únicamente si el empuje previo `15:45:00 → 15:59:55 UK` supera su percentil `75` causal de las `60` sesiones previas (`|ret| > rolling_60d_p75`, `shift(1)` estricto).
   - **Pares:** `EURUSD`, `GBPUSD`, **`EURGBP`**, **`GBPJPY`**, `USDJPY` (y canasta equiponderada).
   - **Controles:** días débiles (`<= p75`) y hora placebo **`14:00 UK`**.
   - **Horizontes / latencias:** `h = 300 s, 900 s, 1800 s`; `lat = 5 s, 60 s`.

3. **`M3_NY10_OPTION_CUT_TICKS`** *(vencimiento diario de opciones FX DTCC `10:00 NY`, `~5,2 días/mes/par`)*:
   - **Regla:** si la excursión `09:30:00 → 09:59:55 NY` supera su percentil `75` causal de las `60` sesiones previas (`shift(1)` estricto), medir **`FADE`** y **`CONT`** desde `10:00 NY`.
   - **Pares:** `EURUSD`, `GBPUSD`, **`EURGBP`**, `USDJPY`, **`GBPJPY`** (y canasta equiponderada).
   - **Control:** hora placebo **`11:00 NY`** con el mismo filtro causal.
   - **Horizontes / latencias:** `h = 300 s, 900 s, 1800 s`; `lat = 5 s, 60 s`.

## 2. Evaluación estadística y costos reales
- **Partición estricta `A5 == "DESC"`** (`< 2026-09-30T22:00:00Z`, cero `REP`, cero `HOLDOUT`).
- **Binarias:** `WR`, `tie_pct`, `EV_80`, `EV_85`, `EV_90` (`tie=refund`) y `EV_90_lose_tie`, con `t` agrupado por día (`t_cl_day`).
- **Spot FX lineal (3 escalones):** `raw_bps` (`bid/ask` real Dukascopy), `prop_5usd_bps` (`-0,45 bp` RT `\$5/L`) y `prop_cons_bps` (`mid` menos [forex_props_costos.json](../../../config/costos/forex_props_costos.json)).
- **Control de multiplicidad:** **`max_null` de `10 000` permutaciones `sign-flip` agrupadas por día** (preserva la correlación entre pares en la misma fecha) sobre las celdas primarias.
