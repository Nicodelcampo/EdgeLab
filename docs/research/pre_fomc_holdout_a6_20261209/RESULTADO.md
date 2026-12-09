# PRE_FOMC_HOLDOUT_A6: lectura informativa del HOLDOUT A5 de la deriva pre-FOMC (resultado, 2026-12-09)

Estado: RESULTADO — EF4 informativa (HOLDOUT-A6 §A6-2), pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (familia `PRE_FOMC_HOLDOUT_A6`,
1 prueba, padre `PRE_FOMC_LIMPIO_20Y`). Apertura registrada en `HOLDOUT_VENTANAS.jsonl` antes de calcular
(`PRE_FOMC_LIMPIO_20Y::holdout_A5_informativa_A6_20261209`). TERMINAL sin leer. Runner: `tools/pre_fomc_holdout_a6.py leer`; números en
[RESULTADO.json](RESULTADO.json) y la serie en [SERIE_HOLDOUT_MENSUAL.csv](SERIE_HOLDOUT_MENSUAL.csv). Lector con el roll ajustado (K68).

## Veredicto: **positivo y significativo al 5 % sin corrección, pero informativo** (A6-2, declarado antes)
| Tramo | Meses | Comunicados | Sharpe | t | IC 90 % |
|---|---:|---:|---:|---:|---|
| DESC+REP (roll ajustado) | 168 | 102 | 0,40 | 1,48 | — |
| **HOLDOUT A5** | **57** | **38** | **0,79** | **1,73** | 0,04 a 1,55 (bootstrap −0,00 a 1,63) |

- p unilateral 0,042, contra un α 0,05 de prueba única. `leer_familia` lo marca GANA y `decidir` da OPERAR_LO_MAS_SIMPLE, pero el
  pre-registro declaró la lectura informativa: alimenta la posterior y no confirma sola. La potencia previa era 0,22.
- Concentración: sin el mejor mes 0,66, sin los 3 mejores 0,37, sin 2009 y 2020 0,36. Positivo en 10 de 19 años (en 5 de ellos ≈ 0). La
  prima existe, pero vive en pocos comunicados.

Lectura en dos preguntas: Pregunta 1 GANA como prueba única al 5 % (Sharpe 0,79, t 1,73, p 0,042, IC 90 % −0,00 a 1,63 por bootstrap, MDE
1,14; meses no usados para elegir). Pregunta 2 no aplica en esta lectura: prima de evento por exposición comprada. El placebo de días sin
FOMC ya se midió en DESC+REP (exceso +6,7 pb por evento). `decidir` → OPERAR_LO_MAS_SIMPLE. Queda subordinado a la regla informativa: el
tamaño sale de la posterior.
Frecuencia: 8 comunicados por año (≈ 0,7 por mes). 37 % de meses positivos, porque los meses sin comunicado dan 0. +7,9 %/año a 10 % de
volatilidad.
Diagnóstico de grilla: sin grilla; calendario ex ante y salida fija.
Episodios: por año (% a vol objetivo de la serie): 2009 +1,7, 2020 +1,35, 2024 +1,12, 2026 +0,87, 2012 +0,83; negativos 2010 −1,1,
2014 −0,86, 2011 −0,48, 2015 −0,48. Mejores meses 2024-06, 2012-04 y 2009-01.

## Lectura
- **El holdout confirma la dirección y duplica el efecto de desarrollo** (0,79 contra 0,40), con mucho ruido (IC hasta ≈ 0).
  - La posterior de PRE_FOMC pasa de 0,13 a 0,30 (P(>0) 0,90): PROBABLE.
  - En las vías: swing personal 0,79 → 0,84; FTMO swing 0,50 → 0,57; todo capital propio 1,26 → 1,30.
- **Sigue siendo una prima publicada** (Lucca y Moench 2015). La posterior parte de un prior centrado en 0 y ya descuenta el decaimiento.
- **Operación:** ES/MES o US500 el día del comunicado, 8 veces por año, a tamaño de la posterior.

Aporte al referente: una prima de evento publicada confirmó su signo en datos no usados (0,79, p 0,04), sin forward. Pasa a PROBABLE y sube
las tres vías donde entra.
