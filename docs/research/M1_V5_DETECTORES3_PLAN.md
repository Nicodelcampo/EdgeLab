# M1 V5: tercera comparación, ventaja en uno o en los dos índices (plan previo a medir)

Estado: PLAN (2026-12-18), guardado antes de correr. Sólo mundos sintéticos del banco DR; sin REP, sin HOLDOUT, sin resultados reales.
Frecuencia: diaria (958 sesiones por mundo, ES y NQ).
Lectura en dos preguntas: se completa en el resultado.

Pregunta: ¿sumar ES y NQ (`agrupado`) diluye una ventaja que existe en un solo índice? ¿Lo resuelve una familia mixta?

Mundos (`recuperacion_dr2`, diseño `un_indice`, semilla 20261220):
- 300 nulos.
- Tres mecanismos (inventario, asia, londres) a intensidad fuerte (0,55), plantados de tres formas: en ambos índices, sólo en ES o sólo en NQ. 100 mundos por combinación, 900 plantados en total.

Buscadores, sobre los mismos mundos:
- `base_es`, `completo_es`, `completo_ambos` y `agrupado`, como en la comparación anterior;
- nuevo, `mixto`: una familia de 30 columnas (las 10 agrupadas más las 20 por instrumento) con el mismo nulo familiar y la misma consistencia entre mitades.

La recuperación cuenta si se confirma el mecanismo plantado, en cualquier columna.

Regla de decisión, fijada antes de medir:
1. Queda descartado el buscador que confirme más de 15 de 300 nulos.
2. Entre `agrupado`, `completo_ambos` y `mixto`, se elige el de mayor recuperación total en los 900 plantados.
3. El elegido debe ganarle a los otros dos con McNemar unilateral exacto a 0,05 / 2. Si no le gana a alguno, se elige el de menos falsos en el nulo entre los empatados.
4. Se informa la recuperación separada por forma de plantado (ambos, sólo ES, sólo NQ).

No se cambian semilla, umbrales ni variantes después de ver resultados.
