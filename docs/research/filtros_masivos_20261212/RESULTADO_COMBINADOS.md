# Filtros combinados: suman algo en 4 series, pero ninguna pasa la corrección (resultado, 2026-12-12)

Estado: RESULTADO de `PREREGISTRO_COMBINADOS.md`. Tabla completa: `RESULTADO_COMBINADOS.csv` (34 series).

- **0 de 34 pasan BH** (el primero necesitaba p <= 0,003; el mejor da 0,012). Ninguna nominada.
- **Señal agregada leve:** 4 series con p < 0,05 (1,7 esperadas por azar), 6 con p < 0,10. Las cuatro primeras son justo las del
  lote 2/3, donde los p individuales ya estaban enriquecidos; el lote 1 (estrategias ATH) sigue sin nada.

| Serie | Sharpe madre | Sharpe filtrado (fuera de muestra) | ops tomadas | p |
|---|---|---|---|---|
| T-NQ | 0,19 | 0,69 | 43 % | 0,012 |
| RQ5 | −0,06 | 0,28 | 60 % | 0,038 |
| ZB-NQ | 0,27 | 0,65 | 28 % | 0,044 |
| TT-NQ | 0,65 | 1,05 | 27 % | 0,046 |

- Lectura: la intuición de Nico tiene algo de razón —en esas series la combinación mejora el Sharpe fuera de muestra más que el
  azar en la mayoría de las réplicas—, pero con 34 series probadas no alcanza para separarlo del ruido.
- La votación también **empeora** a varias series buenas (IBS10-ES 0,89 → 0,12; R-NQ 1,07 → 0,48; DONCH-GC 0,59 → −0,14): aprender
  direcciones de 40 filtros con pocos cientos de operaciones mete ruido. No es un procedimiento para aplicar a ciegas.
- REP: la de T-NQ ya se gastó en esta familia (T-NQ pierde en REP, −0,04 R/op); para T sólo queda forward. RQ5, ZB-NQ y TT-NQ
  no tienen REP leído en FILTROS_MASIVOS.

Frecuencia: 34 series evaluadas (~5–30 ops/mes por serie); T-NQ 43%, RQ5 60%, ZB-NQ 28%, TT-NQ 27% de ops conservadas en votación fuera de muestra DESC.

Lectura en dos preguntas: ¿gana? NO_CONFIRMA: 0 de 34 por BH; ¿de dónde? el placebo da 4 series con p < 0,05 contra 1,7 esperadas: pista, no evidencia.
