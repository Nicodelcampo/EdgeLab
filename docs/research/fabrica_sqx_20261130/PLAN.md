# FÁBRICA_SQX: muchas estrategias simples, elegidas con una regla simple y validadas como canasta (diseño, 2026-11-30)

Estado: PROPUESTA VIGENTE — diseño. El pre-registro que gobierna la corrida es [PREREGISTRO.md](PREREGISTRO.md). Pedido de Nico (2026-11-30):
«usar strategyquant y sus filtros para obtener un equilibrio entre cantidad y diversidad de estrategias, con n suficiente, con confiabilidad y
robustez equilibradas con la cantidad»; «prepara todo para luego delegar el trabajo que le corresponda a mi sesión local de claude».

## Por qué así (evidencia del repo)
- **Lo que funcionó:** muchas reglas simples, una regla de selección simple y la validación del proceso, no de cada pieza.
  - Motor V2: holdout A5 Sharpe 0,84 en exceso de caja; regenerado ≈ 0,6.
  - Carril 2: replica como canasta (REP t 3,11) aunque ninguna regla sola lo hacía.
- **Lo que no funcionó: SQX con búsqueda genética libre.**
  - 133.000 generadas en S&P D1: el nulo superó a lo real en todos los cuantiles, y los filtros de SQX aceptaron 4.507.
  - Mismo patrón en H4 y M30.
  - El problema fue la búsqueda sin control de multiplicidad, no la severidad.
- **Límites medidos:**
  - K óptimo 5–15 (con K = 25 el acierto de momento cae de 0,49 a 0,15).
  - La selección compleja empeora.
  - El N que diluye la incertidumbre es el de **mecanismos distintos**.

## Cómo
1. **Catálogo** (`config/fabrica_sqx/ideas.json`):
   - 19 familias nuevas con mecanismo, justificación económica, cómo podría refutarse y una grilla chica fijada antes. Se expanden a 156
     estrategias.
   - Más 18 anclas ya vivas en EdgeLab: T, R, Z, Carril 2, Pre-FOMC y C2VZ_GLOBEX.
   - Sin las familias en NO_REPETIR (verificado con `edgelab.research.memoria_activa`).
2. **Generación sin búsqueda:**
   - Las familias de motor SQX se programan en SQX con su grilla fija (sin genético) en la sesión local.
   - Las de motor EdgeLab (calendario de eventos, VIX y valor relativo) las corre la nube.
   - Se exportan **todas** las estrategias, no sólo las que pasan.
3. **Placebo:**
   - Cada estrategia de SQX corre también sobre su serie sintética `NULO_*` (`tools/sqx_nulo.py`).
   - Las de EdgeLab, con desplazamiento circular de la señal.
   - El placebo pasa por la misma selección: dice cuánto da el azar en este proceso.
4. **Filtros correctos, sólo en meses DESC de A5** (`python tools/fabrica_sqx.py seleccionar`):
   - Mínimo 30 operaciones y 24 meses activos.
   - **Meseta por familia e instrumento:** mediana de la grilla > 0 y ≥ 2/3 de celdas positivas. Representante: la celda de t mediano,
     no la mejor.
   - Orden por t; topes de ≤ 2 por instrumento y ≤ 3 por arquetipo; K = 12; pesos inversos al desvío mensual de DESC.
   - **Los tests de robustez de SQX (Monte Carlo, walk-forward) corren sobre todo el rango, incluidos REP y HOLDOUT:** se pueden mirar como
     descripción, pero nunca eligen ni descartan.
5. **Validación de la canasta (el proceso):**
   - una lectura REP (`rep`);
   - después, una apertura del HOLDOUT A5 con su propio pre-registro y plan de potencia;
   - forward con e-proceso; regeneración anual.
6. **Tamaño:** cada estrategia elegida entra con el peso de la canasta. En `EDGES_PROBABLES` la canasta entra como un edge con su posterior
   (prior del motor y la verosimilitud de REP y HOLDOUT).

## Quién hace qué
- **Sesión local (Windows de Nico, SQX):** generación y exportación de las familias SQX y sus placebos; ingesta. Instrucciones en
  `docs/infra/HANDOFF_SESION_LOCAL_20261130.md`.
- **Nube:** familias de motor EdgeLab y anclas; selección; lectura REP; registro; posteriores.
- **Nico:** decisiones de dinero real y todo lo que pide la interfaz de NinjaTrader o de SQX.

## Qué esperar
Algo del orden del motor (Sharpe ≈ 0,5–0,8 de la canasta regenerada), con más diversidad de mecanismos e instrumentos. Una canasta que se
valida como proceso, no una lista de estrategias «aprobadas» una por una.
