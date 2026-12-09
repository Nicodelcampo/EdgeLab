# MOTOR_MINI_BUILDER_K68: re-medición del Mini-Builder como motor (NQ, ES, YM 1h) con el roll ajustado (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO — EF4, re-medición por integridad (K68) de la lectura de los meses REP de A5 (`2008-01 → 2025-07`) de
`motor_mini_builder_20261204` (v2). Familia `MOTOR_MINI_BUILDER_K68` (padre `MOTOR_MINI_BUILDER`). **Pruebas:** 1 (Fisher de los tres
índices, como el original). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Autorización: Nico, 2026-12-09 («más estrategias rentables, más frecuencia … evitando tener que ir a forward»); corrida aprobada por el
agente (decisión del 2026-10-20). HOLDOUT A5 y TERMINAL no se leen.
Cambio respecto a falla previa: el loader (`tools/kaggle_mini_builder/loader_datos.py`) leía el continuo de NT8 **sin ajustar el roll**:
70 rolls por índice en 2008–2025, con saltos medios de 17,6 / 52,1 / 140 puntos en ES / NQ / YM contra una barra de 1h mediana de 1,75 /
4,5 / 14 (≈ 10×). Afecta a los ATR, a los contextos y a toda operación abierta al reabrir tras el empalme, en DESC (selección y nulos) y en
REP (evaluación). Por la guía («una corrida lanzada con código que después se corrigió no se mira: se documenta como descartada y se
relanza») la v2 queda descartada (`config/errores_afectados.json`, K68) y se relanza igual con el ajuste `suma` (puntos exactos).

## Qué se corre (sin cambios salvo el ajuste)
`python tools/kaggle_mini_builder/run_motor_mini_builder.py --simbolos <S> --preregistro <este archivo> --out-dir
docs/research/motor_mini_builder_k68_20261209` con `MINI_ENTRADA=data/m1nt8`, para S = NQ, ES, YM: mismo catálogo de 6.930 combinaciones,
5 placebos internos, Top-K 30 en DESC con ops/mes ≥ 2, 39 corridas nulas por bloques de 5 días, evaluación en REP con
`fase2_cpu_numba.simular_estado_cpu` (K28), costos canónicos (K34), corte de huecos entre meses (v2).

Pregunta 1: ¿el motor elige mejor que el azar en REP? Fisher de los tres `p_motor` ≤ 0,05 (como el original) y mediana real de R/op > 0.
Pregunta 2: contra las 39 corridas nulas (el propio diseño: la nula es la selección hecha sobre precios permutados).

## Potencia
Potencia previa: la del original (≈ 2.400–7.800 operaciones en ≈ 900 días REP por índice; potencia por índice ≈ 0,5, combinada por
Fisher mayor). Sin cambio de N.

## Cómo se usa (decidido antes)
- Si Fisher ≤ 0,05 con R/op real > 0: el motor sigue como pista viva y se pre-registra la apertura de su HOLDOUT A5 (NQ, ES, YM, todos los
  meses HOLDOUT 2008–2026-09) con plan de potencia; es la fuente de frecuencia más alta con evidencia del repo.
- Si no: la ventaja de REP de la v2 era artefacto del roll; factor NO_REPETIR para el Mini-Builder en índices sin ajuste y no se abre el
  holdout.
- Se publica la comparación con la v2 (mismo diseño) como sensibilidad, no como elección.

Antecedentes: «mini builder motor» — `motor_mini_builder_20261204/RESULTADO.md` (v2: p_Fisher 0,029; ES +0,089 R/op, NQ +0,066, YM +0,008),
`F-MOTOR-MINI-BUILDER-INDICES-REP`, `F-MOTOR-MINI-BUILDER-NO-TRANSFIERE`, `F-MOTOR-MINI-BUILDER-MEJORAS-DESC`, K68 en
`ERRORES_Y_GUARDAS_AGENTE_DEBIAN_20261026.md`.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (A5, REP una vez por familia; relanzar tras corrección de código), §3 (K68 roll), §11.
Diagnóstico de mecanismo: grilla fija de 6.930 combinaciones; el estadístico es la mediana de R/op de las 30 elegidas, contra la misma
mediana de 39 selecciones sobre precios permutados. Se publican operaciones por índice y la comparación con v2.
Frecuencia: ≈ 3–9 operaciones por día hábil por índice en REP (v2); se compara por R por mes, no por operación.

## Justificación económica
Si la búsqueda por bloques causales encuentra estructura real en los índices, el proceso (no una regla) tiene que elegir mejor que sobre
precios sin estructura, también con los precios corregidos.

## Cómo podría refutarse
p_Fisher > 0,05 o mediana real de R/op ≤ 0 con el roll ajustado: lo de la v2 se explicaba por los saltos de roll.
