# Pre-registro DESC: `e0_lag_triangular_ticks_desc_20261231`

Estado: `PREREGISTRO_DESC` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=15.0; ops_rep=300; potencia_rep=0.80; bruto_sd=0.20
Mecanismo: Arbitraje triangular y latencia de actualización de liquidez entre el cruce FX (`EURJPY`, `GBPJPY`, `EURGBP`) y su precio sintético formado por los mayores líquidos (`EURUSD × USDJPY`, `GBPUSD × USDJPY`, `EURUSD / GBPUSD`), donde un proveedor de liquidez actualiza primero los mayores antes de re-cotizar el cruce. Antecedentes revisados vía `tools/indagar_previo.py`: `0` coincidencias para `triangular` en `FACTORES.jsonl` (hipótesis virgen).
Placebo: Misma ventana horaria (`08:00–17:00 UK`, excl. `15:45–16:15 UK`) condicionada a base pequeña `|b(t)| <= p50` causal (sin desvío triangular), emparejando cooldown de `300 s`.
Presupuesto_friccion: Spread real `bid/ask` de Dukascopy en el cruce (`EURJPY`/`GBPJPY`/`EURGBP`, tipicamente `0,6–1,2 pb`); en lineal exige `|b(t)| > spr_cross + 0,5 pb` y `Bruto/Costo >= 3×`; en binarias `5 s / 60 s / 300 s` exige `EV_80_pen025 > +3,0 %` (`WR >= 55,6 % + 4 pp` antes de penalización).
E0_previo: Este documento define exclusivamente el diagnóstico `E0` físico al segundo (`K=3` triángulos, sin grilla de parámetros ni de horarios), más medición auxiliar del spread real por hora de `GBPJPY` y `EURJPY` (deuda cerrada del Carril C ya frenado por `F-FX-DN-EURJPY-GBPJPY-REP`).

## 1. Objetivo
Medir al segundo en ticks/`s1` reales sincronizados (`2023–2026-09`, `DESC` A5) si el desvío triangular entre los cruces FX y su par sintético dura lo suficiente (`>= 5 s`) para ser explotable en opciones binarias de FX real o en spot lineal, y cerrar la deuda de medición de spread real por hora de `GBPJPY`/`EURJPY`.

## 2. Protocolo congelado (`SOLO DESC` A5)
- **Datos Kaggle:**
  - `nicolasbuttaro/edgelab-forex-s1-20261230` (`EURUSD`, `GBPUSD`, `USDJPY` s1)
  - `nicolasbuttaro/edgelab-forex-eurjpy-ticks-2326-20261231`
  - `nicolasbuttaro/edgelab-forex-gbpjpy-ticks-2326-20261231`
  - `nicolasbuttaro/edgelab-forex-eurgbp-ticks-2326-20261231`
- **Ventana:** `08:00–17:00 Europe/London`, excluyendo `15:45–16:15 UK` (WMR). **Sólo `DESC` A5 (`< 2026-09-30T22:00:00Z`).**
- **Tres triángulos:**
  1. `EURJPY` vs `EURUSD × USDJPY`
  2. `GBPJPY` vs `GBPUSD × USDJPY`
  3. `EURGBP` vs `EURUSD / GBPUSD`
- **Base sintética:** `b(t) = (cross_mid / synth_mid - 1) * 10_000` (bps).
- **Mediciones `E0`:**
  1. Distribución de `|b(t)|` (`p50, p95, p99, p99.9`), spread medio `spr_cross(t)`, y `%` de segundos con `|b(t)| > spr_cross(t) + 0,5 bp`.
  2. Curva de decaimiento causal tras `|b(t)| > rolling_p99` (`shift(1)` causal, cooldown `300 s`, sin solape): retorno en dirección de reversión del cruce (`-sign(b(t)) * ret_cross`), del sintético y de `b(t)` en `+1s, +2s, +5s, +15s, +60s, +300s`, contra placebo (`|b(t)| <= p50`).
  3. Diagnóstico en `+5s, +60s, +300s`: `n`, `n_days`, `WR`, `EV_80`, `EV_80_pen025`, `EV_90`, `t_cl_ev80`, `net_spot_bps` (tras spread real).
  4. Auxiliar Carril C: spread medio real `bid/ask` (bps) de `GBPJPY` y `EURJPY` en `DESC` A5 a las `00:00 UTC`, `08:00 UTC`, `13:00 UTC` y `16:00 UK`.
- **Criterio de corte (`Kill gate`):** si vida media `< 5 s` o `EV_80_pen025 <= 0 %` y `net_spot_bps <= 0`, cerrar como `NO_REPETIR`.
