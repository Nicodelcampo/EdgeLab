# FABRICA_SQX: canasta de estrategias simples con grillas fijas, selección en DESC y una lectura REP (pre-registro, 2026-11-30)

Estado: PRE-REGISTRO — EF3 (proceso: selección en DESC, confirmación en REP). Familia nueva `FABRICA_SQX` (padre `META_SIMULADOR_EDGELAB_V2`,
cuya receta replica). **Pruebas:** 157 = 156 estrategias nuevas generadas + 1 lectura REP de la canasta (la prueba que decide).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Diseño: [PLAN.md](PLAN.md). Catálogo: `config/fabrica_sqx/ideas.json`. Herramienta: `tools/fabrica_sqx.py`. Plan de corridas:
  `PLAN_CORRIDAS.csv`.

Cambio respecto a falla previa:
- **F-SQX-TSMOM-SP-D1, F-SQX-REVERSION-SP-H4 y F-SQX-CATALOGO-NO:** usaban búsqueda genética libre o fichas sueltas juzgadas una por una.
  Acá no hay búsqueda: son grillas chicas fijadas antes, se exportan todas, hay placebo del proceso y se juzga la canasta.
- **F-MULTIACTIVO-MECANISMOS-AL-NIVEL-DEL-AZAR** (overnight sin condición entre 6 mecanismos canónicos): F01–F03 condicionan la noche a la
  caída del día o al movimiento de otra sesión. La noche condicionada tiene evidencia propia (F-C2VZ-VENTAJA-NOCTURNA: noche +0,067 ATR,
  t 3,72).
- **F-SELECCION-EN-GRILLAS-GRANDES:** el representante de cada familia es la celda de t mediano, no la mejor, y la canasta se confirma en REP.

Antecedentes:
- `python tools/antecedentes.py "fabrica de estrategias simples canasta seleccion simple" --familia META_SIMULADOR_EDGELAB_V2`.
- Motor V2: holdout A5 Sharpe 0,84 (t 1,73); K óptimo 5–15; la selección compleja empeora.
- Corridas de SQX anteriores: lo generado no superó al nulo.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K27: potencia abajo;
- K33/K34: spreads estimados declarados;
- K51: contado antes;
- K55/K56: diagnóstico abajo;
- K58: horas en Nueva York, verificadas en una muestra;
- K66: no aplica (futuros y CFD, sin ETF);
- holdout A5 y TERMINAL sin leer.

Potencia previa: la prueba es la canasta en REP (≈ 3 años de meses REP intercalados, ≈ 36–40 meses).
- Con el Sharpe esperado del motor (≈ 0,6 anual) y 38 meses, la potencia es ≈ 0,3.
- Con 1,0, ≈ 0,6.
- **No alcanza para confirmar sola:** un nulo no mata el proceso. La decisión se completa con la apertura del HOLDOUT A5 (≈ 3 años más) y el
  forward, combinados con Stouffer, declarado acá.

Diagnóstico de mecanismo:
- Grillas de 1 a 4 celdas por familia e instrumento.
- Número efectivo ≈ 19 mecanismos (las celdas de una familia están muy correlacionadas).
- Se publica, por familia e instrumento: celdas, t mediano, fracción positiva y si hay meseta (`SELECCION.json`).
- Episodios: la canasta por mes y por año en DESC y REP.

## Costos
- Canónicos de `edgelab/costos.py`, por operación, del futuro equivalente al símbolo de SQX.
- **Spreads estimados declarados (K33/K34):** CL, 6J, ZB y ZN. Se usan sólo dentro de `costos.estimados_permitidos` con este pre-registro
  como motivo.
- Las operaciones de SQX sobre CFD de Dukascopy se valúan en puntos del índice o del precio y se les resta la fricción del futuro.

## Regla de selección (sólo meses DESC de A5, `tools/fabrica_sqx.py seleccionar`)
- **Requisitos:** ≥ 30 operaciones y ≥ 24 meses con operación.
- **Meseta** por familia e instrumento: t mediano de la grilla > 0 y ≥ 2/3 de celdas con t > 0.
- **Representante:** la celda de t más cercano a la mediana.
- **Orden y topes:** por t; ≤ 2 por instrumento, ≤ 3 por arquetipo; K = 12.
- **Pesos:** 1 / desvío mensual DESC.
- **Tres versiones:** «nuevas» (primaria, sin anclas), «con_anclas» (descriptiva: las anclas ya fueron miradas) y «placebo» (la misma
  regla sobre `NULO_*`).
- `SELECCION.json` se committea antes de `rep`.

## Prueba (una lectura REP, `tools/fabrica_sqx.py rep`)
- **A_FAVOR:** t mensual de la canasta «nuevas» ≥ 1,645.
- **NO_CONCLUYENTE:** 0 < t < 1,645, con IC y efecto mínimo detectable.
- **EN_CONTRA:** t ≤ 0.
- **Descriptivo:** «con_anclas» y placebo en REP.
- **Después:**
  - A_FAVOR o NO_CONCLUYENTE → pre-registro de la apertura del HOLDOUT A5 de la canasta y forward en papel.
  - EN_CONTRA → se documenta y se re-evalúa el catálogo, sin re-elegir sobre REP.

## Justificación económica
- Cada familia tiene la suya en el catálogo.
- La del proceso: muchas primas chicas e independientes (prima nocturna, eventos, volatilidad implícita, valor relativo, flujos de
  calendario y de cambio de moneda) se suman mejor que una sola grande. La selección simple con topes evita concentrarse en ruido.

## Cómo podría refutarse
- **La canasta «nuevas» con t ≤ 0 en REP.**
- **El placebo da en DESC una canasta tan buena como la real:** el proceso no distingue la señal del azar.
- **Pocas mesetas:** si menos de 3 familias tienen meseta en DESC, no hay materia prima. Se informa sin leer REP.
