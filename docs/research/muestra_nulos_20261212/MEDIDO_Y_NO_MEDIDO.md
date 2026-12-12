# MUESTRA_NULOS: qué se midió y qué no (2026-12-12)

## Medido
- P(algún falso) por mundo de F12, P12 y F24 contra su base (E0_sinfwd para F12 y F24, E0 para P12), con las armas de
  MUESTRA_CONFIRMACION sin cambios (`muestra_confirmacion.armas_nulos`, que un test compara con `armas_w1`).
- 1.000 mundos nulos nuevos por familia y nulo (neto cero y realista), 4 familias del banco de PR 210, semillas que no se usaron antes.
- Diferencias pareadas por mundo con IC 95 % por bootstrap de mundos (4.000 réplicas); por familia, en `resumen.csv`.

## No medido
- Potencia y FDR: no se volvieron a medir; son los de MUESTRA_CONFIRMACION (F12 +0,103 a 0,10 R).
- Otros cortes de BH o de bloques junto con más muestra: no entran en esta pregunta.
- Mercados nuevos del PR 214: todavía no tienen tablas de eventos.
- Ninguna fila de REP, HOLDOUT, EMBARGO o TERMINAL: el cargador estricto no las parsea.
- Kaggle: no se usó; las cuentas 2 y 3 no tenían internet en los cuadernos. Corrió en la nube de Duet con el código fijo del commit 401d24ca.
