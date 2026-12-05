# MOTOR_MINI_BUILDER_MEJORAS: ¿qué cambio del motor Mini-Builder mejora lo que entrega en índices? (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF2 (exploratorio de desarrollo), sólo meses **DESC** de A5 de NQ, ES y YM (M1NT8 1h, 2008-01 → 2025-07), partidos
en DESC-A (meses DESC pares, elige) y DESC-B (impares, evalúa). REP ya se leyó en MOTOR_MINI_BUILDER; HOLDOUT A5 y TERMINAL sin leer.
Familia nueva `MOTOR_MINI_BUILDER_MEJORAS` (padre `MOTOR_MINI_BUILDER`). **Pruebas:** 4 (una por variante, Fisher entre los 3 índices), BH q 0,10.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-05): «indagá para maximizar en índices o futuros el resultado mejorando el builder».
- Módulo: `tools/motor_mini_builder_mejoras_20261205.py` (commiteado antes de correr).

Cambio respecto a falla previa: MOTOR_MINI_BUILDER v2 pasó en índices (p_Fisher 0,029) con poco nivel (+0,01 a +0,09 R/op) y no transfirió a
GC, 6E, CL, ZB (p 0,198). Tres fallas de diseño conocidas: (1) la selección en DESC sigue sumando el movimiento de los huecos entre meses (el
mismo artefacto que invalidó la v1 en la evaluación); (2) las 30 reglas elegidas son variantes del mismo mecanismo (en ES casi todas de fin de
mes), así que el volumen no da diversidad; (3) cada índice elige por separado sobre su propio ruido. Las variantes atacan una cada vez.

Antecedentes:
- `docs/research/motor_mini_builder_20261204/RESULTADO.md`, `DESCARTADA_V1.md`; `docs/research/motor_mini_builder_transferencia_20261205/RESULTADO.md`.
- F-MOTOR-MINI-BUILDER-INDICES-REP, F-MOTOR-MINI-BUILDER-NO-TRANSFIERE, F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO.
- `config/metasimu/calibracion_confianza_v3.json`: el óptimo medido de la canasta está en N_eff ≈ 3–6 (≈ 5–9 estrategias); de ahí K = 10.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — K1–K66:
- K28: Fase 2 `simular_estado_cpu` calibrada; evaluación sin cruces de huecos (`_mascara_cruce_huecos`).
- K34: fricción canónica (`edgelab/costos.py`), verificada contra la del loader en cada índice.
- Sesgo declarado: las ideas de V1–V3 salen de haber visto REP de MOTOR_MINI_BUILDER; por eso se prueban sólo en DESC y la confirmación de la
  variante elegida, si la hay, va a una apertura del HOLDOUT A5 de índices con pre-registro propio (una vez por familia).

Potencia previa: en REP la diferencia real − nula fue +0,02 a +0,10 R/op con ≈ 900 días; DESC-B tiene ≈ 1.570 días por índice, así que el error
por corrida baja ≈ 25 %. Con 19 nulas por índice el p mínimo es 1/20 y con 3 índices Fisher llega a ≈ 0,003. Potencia estimada para la diferencia
de REP: ≈ 0,5–0,6 por variante. Es exploratorio: lo que sale de acá elige qué confirmar, no confirma.

Diagnóstico de mecanismo: grilla fija de 6.930 combinaciones del catálogo; por corrida se guardan las reglas elegidas por variante, las
operaciones y el R por regla en DESC-B. V2 reporta cuántas reglas pasan el filtro de diversidad (|ρ| diaria ≤ 0,5). Episodios: R por
regla y operaciones por índice en DESC-B.

## Variantes (lo único que cambia es la selección en DESC-A)
- **V0** motor congelado (Top-30 por pctl_nulo, delta_t, t_real; ops/mes ≥ 2).
- **V1** V0 sin cruzar huecos entre meses al elegir.
- **V2** V1 + selección diversificada (|ρ| de la señal diaria ≤ 0,5 con las ya tomadas), K = 10.
- **V3** V1 + ranking conjunto (la misma regla en los tres índices, ordenada por la media de pctl_nulo y delta_t), Top-30.

## Prueba
Por variante e índice: estadístico = R/op neto de la canasta elegida en DESC-B real (suma de R / suma de operaciones); p = rango de la real
entre 19 corridas nulas (bloques de 5 días); Fisher entre NQ, ES y YM; BH q 0,10 sobre las 4 variantes. **Variante elegida para confirmar:**
la de menor p_Fisher entre las que pasan BH y tienen R/op real > 0 en los tres índices; si ninguna, no se abre el holdout.

## Justificación económica
Un motor que elige reglas por el movimiento del hueco entre meses premia el arrastre de la deriva alcista, no la señal; quitarlo debería dejar
reglas con información propia. Reglas poco correlacionadas suman mecanismos distintos (más R por mes con el mismo riesgo), y exigir la regla en
tres índices a la vez reduce la selección de ruido de cada uno.

## Cómo podría refutarse
- V1–V3 no mejoran a V0 contra sus nulas en DESC-B (p igual o peor, R/op real igual o menor).
- La mejora aparece sólo en ES (el índice con el fin de mes más fuerte).
