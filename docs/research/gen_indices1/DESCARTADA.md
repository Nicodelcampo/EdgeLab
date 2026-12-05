# gen_indices1 v1 — DESCARTADA sin leer (2026-12-01)

Estado: DESCARTADA.
- **Motivo:** la compuerta G2 de la v1 del generador (|movimiento| ≥ 3 × fricción) admitía reglas que necesitaban acertar ~1/3 del
  movimiento típico sólo para cubrir el costo.
  - La mediana del ratio de las 27 elegidas era 7,4; sólo 2 pasaban el umbral v2 (≥ 14×).
  - El punto de partida estaba contaminado: no podía salir un neto positivo por construcción.
- **Revisión:** la hizo Nico al ver el rango −0,04…+0,02 R de ORO-A5.
- **Estado de la corrida:** los kernels de Kaggle `t-gen-i-*` se lanzaron, pero NO se traen ni se leen.
  - Las 84 pruebas quedan contadas en el registro global (GEN_INDICES1); no se descuentan.
- **Reemplazo:** `../gen_sesion2/` (compuertas v2, tenencias largas, modo agrupado).
