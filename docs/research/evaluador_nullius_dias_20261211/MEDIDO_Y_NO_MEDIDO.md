# EVALUADOR_NULLIUS (días, contra cero): qué se midió y qué no (2026-12-11)

## Medido
- Tres reglas nuevas (Z_ctrl, Z_rec, Z) sobre los mismos 3.600 mundos del banco de PR 210 (4 familias de tablas reales, sólo filas DESC,
  signo de cada día sorteado), junto a las seis de la medición anterior, que se repitieron idénticas.
- Control contra cero: pool centrado en su media; sorteo por días enteros (un día del pool por cada día de la celda, con tantas entradas
  como la celda tuvo ese día); 10.000 sorteos por celda.
- Diferencias pareadas por mundo con IC 95 % por bootstrap contra E0, E, N_ctrl y entre variantes.

## No medido
- Z con el requisito de ≥ 4/5 bloques de E0: es la explicación candidata del exceso de falsos en neto_cero. Necesita otro pre-registro.
- El diagnóstico de varianza fue exploratorio (20 mundos de una familia), no una prueba contada.
- Ninguna fila de REP, HOLDOUT, EMBARGO o TERMINAL: el cargador no las parsea.
- Familias fuera de las 4 del banco y mundos con más de una celda verdadera.
- Kaggle: no se usó (cuenta principal con 5 sesiones ocupadas; la segunda sin internet). Corrió en la nube de Duet con el mismo código fijo.
