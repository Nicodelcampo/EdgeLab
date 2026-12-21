# M1 V5: comparación de buscadores en el banco DR (plan previo a medir)

Estado: PLAN (2026-12-18), escrito y guardado antes de correr. Sólo mundos sintéticos: sin REP, sin HOLDOUT, sin resultados reales.
Frecuencia: diaria (958 sesiones por mundo).
Lectura en dos preguntas: se completa en el resultado.

Variantes, fijas en `recuperacion_dr.DETECTORES`:
- `base`: máximo z con nulo de signos a 0,05 en la primera mitad y réplica de la misma regla a 0,05 en la segunda.
- `pond`: igual que `base`, ponderando cada sesión por ATR20/ATR5 (normalización por volatilidad causal).
- `completo`: máximo z con nulo familiar a 0,05 sobre las 958 sesiones, más suma neta positiva en cada mitad.
- `bh`: candidatos por BH (q = 0,20) en la búsqueda, y réplica de cada candidato con su propio nulo a 0,05 / número de candidatos.

Mundos: semilla 20261218 y 100 por escenario (nulo, débil 0,16, medio 0,30, fuerte 0,55). Los mismos mundos para las cuatro variantes, así que la comparación es emparejada.

Regla de decisión, fijada antes de medir. Una variante mejora a `base` si cumple las dos condiciones:
1. en el nulo, confirma 5 o menos de 100;
2. en débil + medio + fuerte (300 mundos), recupera más que `base`, y la diferencia de discordantes emparejados es significativa con McNemar unilateral exacto a 0,05 / 3 (Bonferroni por tres variantes).

Si ninguna cumple, se mantiene `base`. No se cambian semilla, umbrales ni variantes después de ver resultados.
