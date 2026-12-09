# MVC1_HOLDOUT_A6: lectura informativa del HOLDOUT A5 de MVC1 (tendencia CTA no-equity) (resultado, 2026-12-09)

Estado: RESULTADO — EF4 informativa (HOLDOUT-A6 §A6-2), pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (familia `MVC1_HOLDOUT_A6`,
1 prueba, padre `MACRO_CTA_VRP_20Y`). Apertura registrada en `HOLDOUT_VENTANAS.jsonl` antes de calcular
(`MACRO_CTA_VRP_20Y::holdout_A5_informativa_A6_20261209`). TERMINAL sin leer. Runner: `tools/mvc1_holdout_a6.py leer`; números en
[RESULTADO.json](RESULTADO.json) y la serie en [SERIE_HOLDOUT_MENSUAL.csv](SERIE_HOLDOUT_MENSUAL.csv).

## Veredicto: **NO_CONCLUYENTE**, positivo y más alto que en desarrollo
| Tramo | Meses | Sharpe en exceso de caja | t | IC |
|---|---:|---:|---:|---|
| DESC+REP (K66) | 186 | 0,24 | 0,93 | 95 % −0,26 a 0,74 |
| **HOLDOUT A5** | **63** | **0,55** | **1,26** | 90 % −0,17 a 1,27 (bootstrap −0,18 a 1,24) |

- p unilateral 0,10 contra α 0,05: no confirma. El MDE al 80 % es 1,09, así que la lectura no tenía potencia para confirmar un efecto del
  tamaño de desarrollo (potencia previa 0,135). Por eso es informativa.
- Media +0,14 % por mes (bruto 1, sin apalancar); 36 de 63 meses positivos.

Lectura en dos preguntas: Pregunta 1 NO_CONCLUYENTE (Sharpe 0,55, t 1,26, p 0,104, IC 90 % −0,18 a 1,24, MDE 1,09; meses no usados para
elegir; prueba única). Pregunta 2 no aplica en esta lectura (prima de tendencia por exposición direccional, declarado antes).
`lectura_dos_preguntas.decidir` → **FORWARD_LO_MAS_SIMPLE**.
Frecuencia: rebalanceo diario escalonado, rotación ≈ 9 veces por año; 57 % de meses positivos y +0,14 % por mes en exceso de caja (sin R).
Diagnóstico de grilla: sin grilla; una regla fija con 4 horizontes promediados.
Episodios: el resultado se apoya en los años de crisis o de tendencia macro fuerte. Por año HOLDOUT (3 meses cada uno): 2008 +1,5 %,
2020 +2,6 %, 2022 +4,6 %, 2015 +2,6 %; los peores 2009 −3,2 %, 2011 −2,8 % y 2023 −3,4 %. Sin 2022 el Sharpe baja a 0,32; sin 2008, 2020 y
2022 a 0,03. Esa dependencia de las crisis es lo esperado de una prima de tendencia (convexidad), no un defecto del dato, pero significa
que en años tranquilos rinde ≈ 0.

## Lectura
- **Suma al libro, no cambia la cartera.** Con el holdout la posterior de MVC1 pasa de 0,15 a 0,24 (P(>0) 0,88), al umbral de PROBABLE.
  Sus pesos en las vías siguen ≈ 0 porque está correlacionada 0,49 con el motor V3-C, que ya cubre ese riesgo.
- **Dónde suma:** como cobertura de crisis frente a Carril 2 y las primas (compra bonos y oro en las caídas de 2008, 2020 y 2022).
- **No es frecuencia nueva.** Es una prima de swing personal; no aporta operaciones intradía para props.
- La apertura de `MACRO_CTA_VRP_20Y` queda gastada; sólo se relee por un error de integridad registrado (A6-1).

Aporte al referente: se leyó sin forward el último holdout sellado de la tendencia no-equity. Dio 0,55 (no concluyente), y la candidata
queda medida con 249 meses en lugar de 186. La cartera no cambia, porque el motor ya cubre ese riesgo.
