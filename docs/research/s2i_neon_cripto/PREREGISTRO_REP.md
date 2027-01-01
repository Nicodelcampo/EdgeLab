# Pre-registro REP: `s2i_neon_cripto` (`F-S2I-NEON-CRIPTO-HYRO-4H8H`)

Estado: `PREREGISTRO_REP` (**lectura ÚNICA congelada de `REP` A5**, `< 2026-09-30T22:00:00Z`; autorizada explícitamente por Nico el `2026-12-31`; **CERO `HOLDOUT`, CERO `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=120.0; ops_rep=300; potencia_rep=0.80; bruto_sd=0.20
Mecanismo: Flujo transversal y carry en perpetuos cripto líquidos (Bybit PIT): combinación de eficiencia de tendencia ajustada por actividad (`CM4`), momentum ajustado por volatilidad (`XSMOM`), desequilibrio de volumen agresor (`OFI`) y carry de funding rezagado (`-F_lag`), con histéresis de ranking (`K=4 / Hold=10`, corte `8H`) que reduce rotación y evita *short-squeezes* y delistados.
Placebo: `100` desplazamientos circulares de tiempo (`[180, T-180]` barras 4H) sobre la matriz de scores elegibles, preservando exactamente universo Bybit, autocorrelación y rotación mensual.
Presupuesto_friccion: `10 bps` RT (`0,0005 * dw`, maker/mixto) y `20 bps` RT (`0,0010 * dw`, taker conservador), más penalidad `-30 %` sobre `|w|` ante cualquier barra sin dato (`delist_hits`). En `DESC`, `Sh_0 = 1,57–1,75` vs `Sh_20 = 1,17–1,37` (`B/C > 3×`).
E0_previo: Diagnóstico completo en `docs/research/s2i_neon_cripto/INFORME_S2I.md` (430 ensayos `DESC`, auditoría forense 1H y HyroTrader `6.000` caminos). En este `REP` sólo se leen **2 candidatos congelados (`K=2`)**.

## 1. Reglas congeladas (0 parámetros ajustables)
- **Universo:** Bybit PIT (`>=180 d` listado, mediana `QV 30d >= 50 M USD`, excl. TradFi, `UNIVERSO_PIT.csv` top-20/25 causal con `vol360 >= 0,25`).
- **Features (`L = 42` barras 4H = `7 d`):** `COMBO_TRIPLE_42 = 0,35*z(CM4) + 0,35*z(XSMOM) + 0,30*z(OFI)` y `COMBO_FCARRY_42 = COMBO_TRIPLE_42 + 0,25*z(-F_lag)`.
- **Pesos:** `build_weights_deadband_py(k_side=4, hold_rank=10, step_bars=2, max_short_w=0.125)` (`+0,5 / -0,5` neutral).
- **Dos candidatos únicos:**
  1. `B_BYB_COMBO_TRIPLE_42_K4H10_8H` (`DESC Sh_10 = 1,367`, `Sh_20 = 1,168`).
  2. `B_BYB_COMBO_FCARRY_42_K4H10_8H` (`DESC Sh_10 = 1,557`, `Sh_20 = 1,366`).

## 2. Compuerta de paridad y criterios de confirmación `REP`
- **Paso A (obligatorio antes de leer `REP`):** en `DESC` A5 (`2022–2026-09`) debe reproducir `Sh_10` dentro de `±0,15` de `1,367` y `1,557`. Si falla, abortar sin abrir `REP`.
- **Paso B (criterios congelados en `REP` A5 `2022–2026-09`):**
  1. `Sh_10 > 0,60` y `Sh_20 > 0,40` (con penalidad delist `-30 %`).
  2. `p_plac <= 0,05` contra `100` desplazamientos circulares de tiempo.
  3. Retención `>= 40 %` respecto de `DESC` (`Sh_10_REP / Sh_10_DESC >= 0,40`).
  4. Al menos `3/5` años (`2022–2026`) positivos a `10 bps`.
- **Decisión posterior:** si confirma, pasar a evaluación HyroTrader / decisión de `HOLDOUT` con OK de Nico; si no confirma, no gastar `HOLDOUT`.
