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
