# MOTOR_MINI_BUILDER_MEJORAS: ninguna variante supera a sus nulas, y el motor congelado tampoco en DESC (resultado, 2026-12-05)

Estado: RESULTADO — EF2, pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (4 pruebas, familia `MOTOR_MINI_BUILDER_MEJORAS`, BH q 0,10).
- Datos: DESC de A5 de NQ, ES y YM, M1NT8 a 1 h, 2008-01 → 2025-07. DESC-A (meses pares) elige y DESC-B (impares) evalúa.
- REP, HOLDOUT A5 y TERMINAL sin leer.
- Herramienta: `python tools/motor_mini_builder_mejoras_20261205.py correr|resumir` → `RESULTADO.json`. Una corrida real y 19 nulas por índice.

## Primario: R/op neto de la canasta en DESC-B, contra sus 19 corridas nulas
| Variante | NQ real (p) | ES real (p) | YM real (p) | p_Fisher |
|---|---|---|---|---|
| V0 motor congelado (Top-30) | −0,032 (1,00) | −0,056 (0,80) | −0,024 (0,85) | 0,99 |
| V1 sin cruzar huecos | −0,001 (0,65) | −0,065 (0,80) | −0,023 (0,65) | 0,90 |
| V2 diversificada (K = 10) | **+0,028 (0,05)** | −0,064 (0,80) | −0,046 (1,00) | 0,38 |
| V3 ranking conjunto | −0,037 (0,95) | −0,059 (0,90) | −0,019 (0,80) | 0,99 |

Medianas nulas: −0,047 a +0,004 R/op. **Ninguna variante pasa BH**, ninguna tiene R/op > 0 en los tres índices, y no se abre el holdout.

## Lectura
- **Las mejoras no mejoran:** V1–V3 no le ganan a V0 contra sus nulas (refutación 1 del pre-registro).
  - La única señal es V2 en NQ (p 0,05), una celda de 12, que no cuenta.
- **El motor congelado no reproduce en DESC lo que mostró en REP.**
  - En MOTOR_MINI_BUILDER v2 le ganó a 39 nulas en REP (p_Fisher 0,029).
  - Acá, con la mitad de los meses DESC para elegir, queda por debajo de la mediana de sus nulas en los tres índices.
  - No refuta la lectura de REP (otra muestra, el doble de meses para elegir), pero la vuelve frágil: el efecto del motor depende de cuánto
    dato tiene para elegir y no es estable entre muestras.
- **Mecanismo de la falla** (diagnóstico de las reglas elegidas):
  - En ES y YM, con la mitad de los meses, el motor elige mayormente **cortos** de tendencia: TSMOM corto 21-63-126, ruptura corta de 6–12
    barras y contexto «riesgo» por ZB. En índices con deriva alcista esos cortos pierden fuera de la muestra (mediana −0,04 a −0,06 R/op
    por regla, 2–9 de 30 positivas).
  - En NQ elige rupturas compradas (Donchian 20/55); con diversificación suma la banda de ruido de Zarattini, que es la familia RQ5.
- **Consecuencia operativa:** la salida del motor Mini-Builder **no** pasa a forward como fábrica (ítem I de
  `auditoria_descartes_20261205/AUDITORIA.md`). Antes hace falta corregir el catálogo (bloques diarios a 1 h, salidas CPU fuera de la
  búsqueda) y medir cada bloque contra su placebo (paso 2 del plan).

Diagnóstico de grilla: 6.930 combinaciones del catálogo por corrida.
- Elegidas por variante: 30 (V0, V1, V3) y 10 (V2, las que pasan |ρ| ≤ 0,5).
- Gatillos dominantes: TSMOM corto y ruptura corta en ES/YM; Donchian comprado en NQ.
- Operaciones en DESC-B: 3.365–15.444 por índice.

Episodios: R por regla en DESC-B (`_cache/*_s0.pkl`). Mediana por regla −0,037 (NQ), −0,057 (ES), −0,036 (YM) en V0; positivas 7, 5 y 9 de 30.

Aporte al referente: evita llevar a forward una fábrica cuya ventaja no se sostiene entre muestras. Muestra que el problema está en lo que
el catálogo ofrece (cortos de tendencia en índices alcistas), no en cómo se elige.
