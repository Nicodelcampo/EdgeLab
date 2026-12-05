# MOTOR_MINI_BUILDER_TRANSFERENCIA: ¿el motor Mini-Builder también le gana al azar fuera de los índices de EE.UU.? (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF4, lectura única de los meses **REP** de A5 (M1NT8 1h, 2008-01 → 2025-07) en GC, 6E, CL y ZB, que nadie miró en el
Mini-Builder. Familia nueva `MOTOR_MINI_BUILDER_TRANSFERENCIA` (padre `MOTOR_MINI_BUILDER`). **Pruebas:** 1 (Fisher entre los 4 activos).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-05): «lanzalo» (confirmar transferencia fuera de índices de EE.UU.).

Cambio respecto a falla previa: MOTOR_MINI_BUILDER v2 pasó (p_Fisher 0,029) sólo en índices de EE.UU. correlacionados, así que no
distingue un motor general de un sesgo de índices (deriva alcista, fin de mes). Su v1 se descartó porque las operaciones cruzaban huecos entre
meses REP; esta corrida usa la evaluación corregida (`_mascara_cruce_huecos`) desde el inicio.

Antecedentes:
- `docs/research/motor_mini_builder_20261204/RESULTADO.md` y `DESCARTADA_V1.md`; F-MOTOR-MINI-BUILDER-INDICES-REP.
- `docs/research/motor_builder_20261204/MINI_BUILDER_COMO_MOTOR.md` (diseño); F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES (otro mecanismo que no transfirió).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — K1–K66:
- K34/K33: costos de `edgelab/costos.py`. GC y 6E tienen spread medido. **CL y ZB tienen spread ESTIMADO**: se declaran acá y se usan sólo dentro de
  `costos.estimados_permitidos` con este pre-registro como motivo; su resultado no habilita promoción sin medir el spread.
- K28: Fase 2 `simular_estado_cpu` calibrada; evaluación sin cruces de huecos entre bloques A5.
- HOLDOUT A5 y TERMINAL sin leer.

Potencia previa: en índices, la diferencia real − mediana nula fue +0,02 a +0,10 R/op con dispersión nula ≈ 0,03–0,05; p por activo 0,025–0,35.
Si el efecto transfiere con la misma magnitud, la potencia con 4 activos poco correlacionados (Fisher) es ≈ 0,6–0,7; un nulo NO refuta el motor
(sólo dice que no se detectó transferencia). p mínimo por activo 1/40.

Diagnóstico de mecanismo: el motor es exactamente el de MOTOR_MINI_BUILDER (grilla fija de 6.930 combinaciones, 5 placebos internos con
tendencia, Top-K 30 en DESC por (pctl_nulo, delta_t, t_real) con ops/mes ≥ 2) contra 39 corridas nulas por bloques de 5 días; evaluación en REP
con trailing 2 ATR, 48 barras. Hermanos cross-asset del loader: GC↔SI, CL↔NG, 6E↔6B, ZB↔ZN. Episodios: operaciones por activo en REP.

## Prueba
Por activo, p = (1 + #{nulas ≥ real}) / 40 sobre la mediana de R/op neto de las 30 reglas. Prueba única: Fisher sobre GC, 6E, CL y ZB;
transfiere si p_Fisher ≤ 0,05. Descriptivo: Fisher de las 7 series (índices + estos) y real − nula por activo.

## Justificación económica
Si el motor encuentra estructura causal (rupturas con flujo de órdenes stop, compresión de volatilidad, calendario de rebalanceo) y no sólo la
deriva alcista de las acciones, lo que elige sobre datos reales debería rendir más que lo elegido sobre ruido también en metales, divisas,
energía y tasas.

## Cómo podría refutarse
- p_Fisher > 0,05 con real − nula ≤ 0 en la mayoría de los 4 activos: el motor sólo capta un sesgo de índices de EE.UU.
- Ventaja sólo en GC (el activo con más deriva propia en 2008–2025).
