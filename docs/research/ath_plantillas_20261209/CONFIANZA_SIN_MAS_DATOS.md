# ATH-PLANTILLAS: ¿se puede ganar confianza o acortar el forward sin datos nuevos? (2026-12-09)

Estado: ANÁLISIS (no abre holdout, no cuenta pruebas nuevas: recombina resultados ya publicados). Plan de potencia con
`holdout_ventanas.plan_potencia` (efecto esperado = mitad del de desarrollo, encogimiento por selección, K27).

| Candidata | Stouffer DESC+REP (p) | × Bonferroni 18 | R/op conjunto | ops/mes | HOLDOUT A5 limpio | Potencia de abrirlo | Forward (e-proceso) |
|---|---|---|---|---|---|---|---|
| IBS-NQ | 0,0014 | **0,026** | +0,18 | 2,0 | 2006–2015 (30 meses, ~60 ops; 2016+ gastado) | 0,19 | ~326 meses |
| Canasta IBS (mensual) | 0,0009 | **0,017** | +0,28 R/mes | — | (pata NQ gastada desde 2016) | — | ~485 meses |
| Donchian-GC | 0,0096 | 0,17 | +0,11 | 2,8 | 2008–2026 (57 meses, ~160 ops) | 0,17 | ~765 meses |
| TT-NQ | 0,0058 | 0,10 | +0,13 | 2,4 | 2006–2026 (63 meses, ~150 ops) | 0,22 | ~518 meses |

**Lectura:**
- **Con lo que hay, la evidencia más fuerte es la combinada:** IBS-NQ y la canasta IBS siguen significativas (p 0,026 y 0,017) aun
  pagando la multiplicidad entera de la familia (Bonferroni, más severo que BH). Es la cota honesta de «más confianza sin más datos». No
  sustituye la confirmación: DESC fue la etapa de selección.
- **Abrir los HOLDOUT A5 intactos no conviene:** potencia 0,17–0,22 (< 0,80 que exige K27). Se gastaría la única apertura casi seguro
  en un NO_CONCLUYENTE. Queda sellado.
- **El forward solo no decide** en plazos útiles (cientos de meses con el efecto encogido). Es la consecuencia de reglas de ~2 operaciones
  por mes con R chico (F-FRECUENCIA-MINIMA-B). Lo que sí acorta: (a) **datos previos a 2006** para IBS (índices diarios desde los 90: es
  muestra nunca vista, con IBS medido al cierre diario — requiere descarga, a confirmar con Nico); (b) llevar estas reglas como **patas
  de cartera** junto al combo cripto y Carril 2 (el forward que decide es el de la cartera, no el de cada regla); (c) no seguir buscando
  frecuencia por transferencia: Donchian fuera del oro y IBS en RTY ya fallaron.
