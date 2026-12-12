# Confianza sin forward: RB-DE40 y USDJPY-RUPTURA-3H (2026-12-11)

Estado: RESULTADO. Pre-registro: PREREGISTRO_ROBUSTEZ.md. Código: `tools/robustez_rupturas.py`. JSON: RESULTADO_ROBUSTEZ.json.

| | RB-DE40 | USDJPY-RUPTURA-3H |
|---|---|---|
| Meseta en DESC | **MESETA**: 17/18 celdas > 0 (−0,001 a +0,091 R) | **MESETA**: 8/9 celdas > 0 (−0,002 a +0,046 R) |
| Stouffer DESC+REP | p 0,029 → **0,57 con Bonferroni (20)** | no aplica (DESC es el origen de la idea) |
| Permutación de signo por mes | p 0,019 (75 meses) | p 0,025 (96 meses DESC+REP); sólo REP p 0,11 |
| Monte Carlo: MDD en R (p50 / p5) | −18 / −34 R | −230 / −440 R (canasta de 10 horas a 1 R cada una) |
| Prob. de 12 meses negativos (p50) | 16 % | 20 % |
| HOLDOUT A5 intacto | 27 meses, potencia **0,16** (hacen falta 412) | 33 meses, potencia **0,15** (hacen falta 581) |

**Lectura:**
- Las dos son **robustas en forma**: mesetas amplias (no picos) y positivo mensual que no se explica por signo al azar.
- Pero **ninguna herramienta sin datos nuevos las confirma**. Con la multiplicidad de la familia, RB-DE40 deja de ser significativa
  (0,57). Abrir el HOLDOUT A5 tiene potencia 0,15–0,16 (K27 exige 0,80): no se abre, se gastaría la única apertura en un NO_CONCLUYENTE.
- El motivo es el mismo en las dos: el efecto es chico frente al ruido **mensual**. Muchas operaciones no ayudan si están correlacionadas
  (las 10 horas de USDJPY se mueven juntas: 210 ops/mes valen como unas pocas independientes).
- En DESC la canasta de USDJPY rinde +0,035 R (con 1,2 pip), la mitad que en REP (+0,070): el efecto es real en forma, chico en tamaño.
- **Qué sí podría decidir sin forward:** más historia independiente. USDJPY antes de 2016 (Dukascopy tiene desde 2003) multiplicaría los
  meses ×2; DAX antes de 2018 no cotizaba en esa ventana. Sin eso, su lugar es como **patas chicas de cartera** en el forward de cartera.

## Líneas obligatorias (agregadas el 2026-12-12)

Calculadas después del resultado con `edgelab.research.diagnostico_grilla` y `edgelab.research.lectura_dos_preguntas` sobre los
`OPS_*` y JSON ya guardados (sin datos nuevos ni bloques sellados); no cambian el desenlace de arriba.

Lectura en dos preguntas: RB-DE40, Pregunta 1 NO_CONCLUYENTE (REP 17 meses, Sharpe 0,40, p 0,32, MDE 1,78), Pregunta 2 ACIERTO (placebo de hora en DESC p 0,05), prior económico: ventana de pre-apertura europea → `decidir` → `FORWARD_REGLA`. USDJPY-RUPTURA-3H, Pregunta 1 NO_CONCLUYENTE, Pregunta 2 SIN_PLACEBO en REP → `decidir` → `FORWARD_LO_MAS_SIMPLE`. BH sobre las dos: ninguna `GANA`.

Frecuencia: 20.35 ops/mes, +0.446 R/mes (+0.022 R/op), t mensual 0.48, 41 % de meses positivos, 17 meses (RB-DE40, REP); USDJPY-RUPTURA-3H en REP: 210.27 ops/mes, +14.687 R/mes, t 1.25, 22 meses.

Diagnóstico de grilla: USDJPY-RUPTURA-3H: 9 variantes; operaciones por celda 13401/15388/15577 (mín/mediana/máx); 0 celdas casi vacías (< 2308 op.); número efectivo de variantes sin calcular (el JSON guarda R y n por celda, no la serie mensual); perillas inertes: ninguna; Spearman(operaciones, R) -0.1.

Diagnóstico de grilla: RB-DE40: 18 variantes; operaciones por celda 1054/1166/1475 (mín/mediana/máx); 0 celdas casi vacías (< 175 op.); número efectivo de variantes sin calcular (mismo motivo); perillas inertes: cierre; Spearman(operaciones, R) -0.054.
