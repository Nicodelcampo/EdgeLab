# PRIMAS_CANASTA en HOLDOUT con los seis fondos: 1,013 en vez de 1,017 (2026-12-30)

Estado: RESULTADO — corrección de la lectura del 9 de diciembre (K77), autorizada por Nico. Plan: [PLAN.md](PLAN.md). Números: `MEDIDAS.json`. 0 pruebas y 0 variantes nuevas.
Frecuencia: posiciones diarias casi siempre activas; 48 meses.
Lectura en dos preguntas: Pregunta 1, GANA (Sharpe 1,013, t 2,03, p 0,021, IC 90 % 0,10 a 2,03). Pregunta 2, SIN_PLACEBO, igual que la original: son primas por exposición.

| 48 meses HOLDOUT | Con cinco fondos (publicada) | Con los seis |
|---|---:|---:|
| **Canasta, Sharpe** | 1,017 | **1,013** |
| Bonos y metales, Sharpe | 0,175 | 0,129 |
| Por mes | +0,43 % | +0,42 % |
| Meses a favor | 67 % | 67 % |
| Sin 2020, 2025 y 2026 | 0,22 | 0,19 |

- **La conclusión no cambia.** Las otras cuatro familias dan exactamente lo mismo y ningún veredicto se mueve.
- **Sigue la misma debilidad:** sin 2020, 2025 y 2026 quedan 39 meses con Sharpe 0,19.
- Con todo lo corregido después (reloj de octubre de 2020, K76, y spreads) también da 1,013.

**Control:** con cinco fondos se repite la lectura publicada mes por mes (diferencia máxima 0,0000005). Las dos primeras corridas cortaron sin mostrar cifras, porque la lectura original era anterior a K76. Primero lo atribuí a los costos y estaba equivocado; lo resolvió correr el código exacto de aquel día al lado del actual. Está contado en el plan.

**Sin recalcular:** la premuestra de 2006 a 2010 (0,73) tiene el mismo defecto y no entraba en el permiso.
