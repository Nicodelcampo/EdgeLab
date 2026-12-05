# MOTOR_MINI_BUILDER_TRANSFERENCIA: resultado (2026-12-05)

Estado: RESULTADO — EF4, lectura única de los meses REP de A5 (M1NT8 1h, 2008-01 → 2025-07). Pre-registro `PREREGISTRO.md` (1 prueba,
Fisher sobre GC, 6E, CL y ZB). Evaluación sin cruces de huecos entre bloques; fricción canónica verificada por activo (CL y ZB con spread
ESTIMADO, declarado). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Datos: `resultados/`.

| Activo | R/op real (mediana de 30) | t mediano | Operaciones | Mediana de 39 nulas | Máx. nula | p del motor |
|---|---:|---:|---:|---:|---:|---:|
| GC | +0,003 | 0,06 | 4.925 | −0,019 | +0,028 | 0,150 |
| 6E | −0,077 | −1,23 | 8.233 | −0,038 | +0,013 | 0,825 |
| CL (spread estimado) | +0,019 | 0,10 | 5.370 | +0,013 | +0,048 | 0,425 |
| ZB (spread estimado) | −0,176 | −3,36 | 10.191 | −0,200 | −0,163 | 0,075 |

**Fisher (4 activos): χ² 11,07 (8 gl), p 0,198 > 0,05 → NO transfiere** (no se detectó; potencia declarada ≈ 0,6–0,7).
Descriptivo (no es la prueba): Fisher de los 7 activos con los índices, p 0,033.

## Lectura
- Fuera de índices el motor no elige mejor que el azar de forma detectable: real − nula ≈ +0,02 en GC, ZB y CL, negativa en 6E.
- **En términos absolutos nada es operable:** 6E y ZB pierden neto (en ZB, real y nulas por igual: la fricción estimada con este stop se come
  todo); GC y CL ≈ 0.
- Junto con la v2 de índices: la ventaja del motor parece **propia de los índices de EE.UU.** (deriva y calendario de fin de mes), no una
  capacidad general de encontrar estructura. Coincide con F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES.

Diagnóstico de grilla: no aplica — grilla fija de 6.930 combinaciones; 30 reglas por corrida y operaciones en REP en los JSON.
Episodios: operaciones por activo en la tabla (≈ 4.900–10.200 en ≈ 900 días REP); sin desglose mensual en esta versión.

## Siguiente
- Usar el Mini-Builder sólo sobre índices de EE.UU. y como generador para canasta, no como buscador universal.
- No re-optimizar el motor por activo con estos datos (sería elegir sobre REP).
