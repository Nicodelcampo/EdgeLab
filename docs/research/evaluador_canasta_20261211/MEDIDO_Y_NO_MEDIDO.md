# EVALUADOR_CANASTA: qué se midió y qué no (2026-12-11)

## Medido
- Dos reglas de confirmación nuevas (J, J_corr) y una referencia (E0_fecha) contra E y E0, en las 4 familias del banco de PR 210 (sólo
  filas DESC, signo de cada día sorteado), con tres escenarios de siembra: una celda, la mitad de los mercados de una idea y todos los
  mercados de su canasta por correlación.
- Agrupamiento parcial por Bayes empírico: dispersión entre mercados en pseudo-DESC, media de la canasta y celda encogida en pseudo-REP,
  p por sorteo del signo de cada día (2.000 sorteos), las demás puertas de E0 sin cambios.
- Canasta por correlación con `canasta_que_suma` de PR 205 (mínimo 0,2 de N efectivo) y la correlación de las sumas diarias de R bruto
  por mercado en la tabla DESC real.
- Diferencias pareadas por mundo con IC 95 % por bootstrap.

## No medido
- Agrupamiento también en la exploración (elegir las 10 congeladas con la estimación encogida): el diagnóstico previo muestra que la
  exploración no es el cuello de botella (87-90 % de los mundos congelan la celda verdadera).
- Canastas con correlación de precios de mercado (la del mapa de potencia de PR 205): en el banco no hay precios, sólo eventos; se usó
  la de los eventos de cada familia, que en estas tablas es casi cero entre mercados.
- Ideas que funcionan en mercados de otra familia: el banco agrupa sólo dentro de una familia.
- Ninguna fila de REP, HOLDOUT, EMBARGO o TERMINAL: el cargador no las parsea.
- Kaggle: no se usó (en la última hora la cuenta principal estaba llena y la segunda no tiene internet). Corrió en la nube de Duet con
  el mismo código fijo.
