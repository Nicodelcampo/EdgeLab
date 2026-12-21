# Pre-registro — `macro_intradia_limpia7p_20261220` (`MACRO_INTRADIA_LIMPIA7P`, `1` prueba)

Fecha: 2026-12-20
Estado: PRE-REGISTRO
North Star `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Etapa EF3 (`DESC` y **1 única lectura confirmatoria en `REP` de A5**; `EMBARGO`, `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0, §1, §2, §3, §5.
Antecedentes: «macro intradia limpia 7 patas FOMC VIX IBS10 RTY YM NQ ES» — familias relacionadas: `IBS_SESION_SIGUIENTE` (`F-IBS-SESION-SIGUIENTE-PROP`, `PISTA_VIVA`), `PRE_FOMC`, `VIX_STRESS`. Código: `edgelab/research/macro_intradia_limpia7p.py`.
Cambio respecto a falla previa: en vez de operar la canasta de 12 patas (que incluía `IBS20_EX10` y `VIX_NQ/ES` destruidos por el stop intradía), se evalúa como regla congelada únicamente el núcleo de 7 patas disjuntas (`< 16:40 ET`, 1 micro/pata, stop fijo `$150/pata`) cuyo edge neto se preserva o mejora bajo stop intradía en `DESC`.
Potencia previa: en `DESC` (`1.318` sesiones en el span de `RTY`, `2017–2026`), la cartera `limpia_7p` con `stop_150` y `1` micro/pata mostró `Sh_d = 1,20` (`R` positivo con stop acotado). La lectura de `REP` (`~25–30` meses A5 en el span de `RTY`) evalúa una sola cartera agregada (1 prueba reservada en `LibroLord`), más el desglose descriptivo de las 7 patas.
Diagnóstico de mecanismo: no aplica — cartera congelada de 7 patas sin grilla ni ajuste de parámetros.
Encaje: cuenta=intradia_prop; ops_mes=16.0; ops_rep=300; potencia_rep=0.55; bruto_sd=0.242
Frecuencia: ~16 operaciones de pata por mes (`~300–400` operaciones totales en el bloque `REP` de A5 en el span de `RTY`).

## Justificación económica
Tres primas macro/flujo conocidas en índices bursátiles estadounidenses —(1) deriva alcista previa al anuncio de la Fed (`FOMC`), (2) rebote en estrés de volatilidad (`VIX > 1,15 × MA20`) en Londres para small-caps (`RTY`), y (3) reversión de cierre débil (`IBS_prev < 0,10`) en el tramo final `RTH_CLOSE` (`14:00–15:55 ET`)— pueden comprimirse en franjas horarias intradía disjuntas (`< 16:40 ET`) con stop fijo de `$150` por micro, capturando expectativa neta positiva con riesgo acotado y sin exposición nocturna al corte diario.

## Cómo podría refutarse
Si en la lectura única de `REP` (con reserva en `LibroLord`): (1) la ganancia neta total de la cartera `<= 0` o `Sh_d_2x <= 0` (no resiste doble costo), (2) `p_mes > 0,10` bajo el nivel reservado de `LibroLord`, o (3) no supera el placebo de fechas permutadas (`p_placebo > 0,10`).

## Regla congelada (1 única prueba en `REP`)
- Universo: `RTY` (`M2K`, `$5/pt`), `NQ` (`MNQ`, `$2/pt`), `YM` (`MYM`, `$0,50/pt`), `ES` (`MES`, `$5/pt`), barras `M1_nonadj_utc` (`< 2026-10-01`), span de sesiones de `RTY`.
- 7 patas largas (`+1`, `1` micro cada una, stop barra-a-barra M1 conservador `$150 USD` por pata, flat al final de la ventana):
  1. `F4_FOMC_RTY__GLOBEX` (`18:05–03:00 ET`)
  2. `F4_FOMC_NQ__GLOBEX` (`18:05–03:00 ET`)
  3. `F4_FOMC_ES__GLOBEX` (`18:05–03:00 ET`)
  4. `F6_VIX_RTY__LONDON` (`03:00–08:20 ET`)
  5. `F4_FOMC_YM__RTH_OPEN` (`09:30–12:00 ET`)
  6. `F1_IBS10_RTY__RTH_CLOSE` (`14:00–15:55 ET`)
  7. `F1_IBS10_YM__RTH_CLOSE` (`14:00–15:55 ET`)
- Señales estrictamente causales: `is_fomc_day`, `vix_prev_close > 1,15 * MA20(vix_prev_close)`, `IBS_prev < 0,10` (lag-1 sin cruzar fronteras A5).
- Costos: fricción canónica `base` (`1×`) y estrés `2×` de `edgelab/costos.py`.
Pregunta 1: edge neto de la cartera `limpia_7p` en `REP` (`neto_usd_sum`, `R_medio_op`, `Sh_d_1x`, `Sh_d_2x`, `Sh_m`, `IC90`, `p_mes` unilateral, `MDD_usd`) evaluado a 1 paso reservado en `LibroLord`.
Pregunta 2: placebo de fechas permutadas (`B = 400`), estabilidad anual y desglose descriptivo de cada una de las 7 patas en `DESC` vs `REP` (sin seleccionar patas a posteriori).
