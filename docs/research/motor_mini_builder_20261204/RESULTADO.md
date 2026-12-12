# MOTOR_MINI_BUILDER: resultado v2 (evaluación corregida, 2026-12-05)

Estado: RESULTADO — EF4, lectura única de los meses REP de A5 (NQ, ES, YM, M1NT8 1h, 2008-01 → 2025-07). Pre-registro `PREREGISTRO.md`
(1 prueba, Fisher). La v1 (p_Fisher 0,034) está descartada: sus operaciones cruzaban los huecos entre meses REP (`DESCARTADA_V1.md`).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Datos: `v2/MOTOR_MINI_BUILDER_*.json`.

> **AFECTADO por K68 (2026-12-05)**: continuo de futuros NT8 sin ajustar el roll en tenencias de más de una sesión. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

| Índice | R/op real (mediana de 30 reglas) | t mediano | Operaciones | Mediana de las 39 nulas | Máx. nula | p del motor |
|---|---:|---:|---:|---:|---:|---:|
| ES | +0,089 | 0,44 | 2.402 | −0,012 | +0,055 | **0,025** (1.º de 40) |
| NQ | +0,066 | 0,75 | 7.791 | +0,021 | +0,077 | 0,100 |
| YM | +0,008 | 0,10 | 3.129 | −0,010 | +0,128 | 0,350 |

**Fisher: χ² 14,08 (6 gl), p 0,029 ≤ 0,05 → pasa la compuerta pre-registrada.**

## Lectura
- **El motor elige mejor que el azar** en los tres índices (real por encima de la mediana nula en 3/3), y la prueba combinada pasa.
- **Pero el nivel es chico:** +0,01 a +0,09 R por operación neta, y ninguna regla sola es significativa (t mediano 0,1–0,75). El motor
  aporta dirección, no reglas operables por sí mismas.
- **Matices:** (1) los tres son índices de EE.UU. correlacionados, así que Fisher (que supone independencia) es algo optimista; (2) la
  selección en DESC conserva el sesgo de huecos entre meses (igual para reales y nulos); (3) la evaluación usa una sola salida (trailing
  2 ATR, 48 barras), no la salida propia de cada firma.

Diagnóstico de grilla: no aplica — grilla fija de 6.930 combinaciones; por corrida, 30 reglas elegidas y operaciones en REP en los JSON.
Episodios: no calculados por mes en esta versión; las operaciones por índice están en la tabla (≈ 2.400–7.800 en ≈ 900 días REP).

## Siguiente
- Confirmar transferencia fuera de índices de EE.UU. (GC, 6E, CL, ZB) con el mismo protocolo, como prueba nueva pre-registrada.
- No elegir ni operar reglas sueltas de esta lista; el uso es el motor como generador para una canasta diversificada.
