# Pre-registro REP: `scherman_out_of_asset_y_skew_20261230` (`S3_GLOBAL_EQ` + `S1_DIV_VOL`)

Estado: `PREREGISTRO_REP` (**lectura ÚNICA congelada de `REP` A5**, `< 2026-09-30T22:00:00Z`; autorizada explícitamente por Nico el `2026-12-31`; **CERO `HOLDOUT`, CERO `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Encaje: cuenta=swing_prop; ops_mes=6.0; ops_rep=150; potencia_rep=0.80
Mecanismo: Dos primas conductuales/de cobertura con cero optimización de parámetros: (1) `S3` compra agotamiento de 3 cierres bajistas bajo `SMA5` dentro de tendencia alcista (`SMA200` subiendo) en índices accionarios líquidos; (2) `S1` compra divergencia entre nuevo mínimo de precio `L5` y no-confirmación de la volatilidad implícita CBOE (`VOL < max_L5`) dentro de `BB30` inferior.
Placebo: Exceso Welch (`EX_bps`, `t_ex`) respecto al retorno incondicional de cada activo al mismo horizonte medio de tenencia (`hold`), descontando así la deriva secular de los índices.
Presupuesto_friccion: Costos canónicos RT (`2–4 pb` en futuros US y CFDs índices; `4–6 pb` en oro). En `DESC`, `S3` entrega `+35..+68 pb` netos (`B/C > 10×`) y `S1` entrega `+63..+111 pb` netos (`B/C > 15×`).
E0_previo: Exploración completa `DESC` en `docs/research/ivan_scherman_20261230/EXPLORACION.md` y generalización fuera de activo en `docs/research/scherman_out_of_asset_y_skew_20261230/EXPLORACION.md` (`9/10` índices en `S3` y `8/8` pares en `S1` positivos). Aquí sólo se leen **2 canastas congeladas (`K=2`)**.

## 1. Dos canastas congeladas (`lat = 1` apertura siguiente, 0 parámetros ajustados)
1. **`S3_GLOBAL_EQ` (`8` índices):** `ES_FUT`, `NQ_FUT`, `YM_FUT`, `EMD_FUT`, `JPNIDXJPY`, `FRAIDXEUR`, `ESPIDXEUR`, `AUSIDXAUD`.
   - Entrada: `SMA200[t] > SMA200[t-1]`, 3 cierres bajistas consecutivos, `C[t] < SMA5[t]`.
   - Salida: primer cierre `C > SMA5` (tope `60` días).
2. **`S1_DIV_VOL` (`4` pares):** `YM_FUT+VXD`, `NQ_FUT+VXN`, `XAUUSD+GVZ`, `RTY_FUT+RVX`.
   - Entrada: `C[t] <= min_5(C)` (`L=5`), `VOL[t] < max_5(VOL)`, `BB30_lo[t] < C[t] < SMA30[t]`.
   - Salida: `C > SMA30` o stop `C < BB30_lo` (`SMA30 - 2*SD30`, tope `60` días).

*(Entrada estrictamente en mes `REP` A5, salida `< 2026-10-01` sin pisar `HOLDOUT_SELLADO`.)*

## 2. Compuerta de paridad y criterios de confirmación `REP`
- **Paso A (obligatorio antes de leer `REP`):** en `DESC` A5 debe reproducir `n` dentro de `±5 %` en `ES_FUT` (`123`), `JPNIDXJPY` (`57`), `YM_FUT+VXD` (`78`) y `XAUUSD+GVZ` (`71`). Si falla, abortar sin abrir `REP`.
- **Paso B (criterios congelados por canasta en `REP` A5):**
  1. `S3_GLOBAL_EQ`: `EX_bps > 0`, `net_bps > +15 pb`, `>= 5/8` índices con `net_bps > 0`, `t_ex >= 1,65`.
  2. `S1_DIV_VOL`: `EX_bps > 0`, `net_bps > +25 pb`, `>= 3/4` pares con `net_bps > 0`, `t_ex >= 1,65`.
- **Decisión posterior:** si confirma, evaluar `HOLDOUT` con permiso de Nico o incorporar a cartera swing; si no confirma, no gastar `HOLDOUT`.
