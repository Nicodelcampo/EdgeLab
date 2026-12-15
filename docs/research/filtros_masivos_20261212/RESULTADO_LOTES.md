# Filtros masivos: resultados de los lotes 1 y 3 (2026-12-12; el lote 2 sigue corriendo)

Estado: RESULTADO de `PREREGISTRO_LOTE1.md` y `PREREGISTRO_LOTE3.md`. Tablas completas: `RESULTADO_LOTE1.csv`, `RESULTADO_LOTE3.csv`.
Nulo: permutación de bloques de 3 meses, calibrado con ruido (4,5 % bajo 0,05) y filtros falsos (5,0 %). La corrida con la rotación
vieja (p mínimo ~1/150) está descartada y guardada como `DESCARTADA_ROTACION_*`; no se lee.

## Lote 1: 30 series ATH × 70 filtros, 1.364 lados
- **0 por BH, 0 nominados.** p bajo 0,05: 4,5 % (igual que el ruido). Mínimo p 0,0001 (RB-USDJPY a inicio de mes, n 121), que baja
  el R mensual de 1,48 a 0,65: aunque pasara no serviría.
- Lectura: sobre estas estrategias no hay filtros de efecto >= 0,2–0,4 R. Filtros más chicos no quedan descartados (sin potencia).

## Lote 3: amplitud ES/EMD/RTY sobre 22 series de índices, 111 lados
- **0 por BH, 0 nominados.** Mínimo p 0,0068 (TT-NQ cuando EMD NO le ganó a ES en 5 sesiones), lejos del umbral BH (~0,0009).
- **Pista (no evidencia):** p bajo 0,05 en 11,7 % de los lados (13/111, el doble del nulo) y concentrado en la rotación: en 15 de 16
  (10 sesiones) y 15 de 18 (5 sesiones) series el lado «EMD no le ganó a ES» rinde más que el resto. Las series comparten días y
  mercado, así que los lados no son independientes: es una sola observación (régimen de mega-caps), no quince.
- Divergencia de las 10:30 y volatilidad relativa: sin señal (p mediana 0,13–0,95).
- Siguiente paso posible, sólo si se pre-registra: `rot_emd5/10` como UN filtro sobre una canasta fija de las series de índices,
  leído una vez en REP. No se toca HOLDOUT.

Frecuencia: la de cada serie madre (ver CELDAS_*). Diagnóstico de mecanismo: diferencia con − sin contra placebo de igual cobertura.

Lectura en dos preguntas: ¿gana? NO_CONFIRMA: 0 filtros por BH en los lotes 1 y 3; ¿de dónde? no aplica, sin nominados (el lote 1 es igual al ruido y la rotación del lote 3 es una sola pista dependiente).
