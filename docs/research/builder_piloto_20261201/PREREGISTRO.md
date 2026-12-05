# BUILDER-PILOTO: ¿el Builder de SQX le gana a su propio nulo? (pre-registro, 2026-12-01)

Estado: PRE-REGISTRO. Se commitea antes de correr cualquier búsqueda del piloto.
- **Pedido de Nico (2026-12-01):** «armalo y commiteá la idea de usar el Builder así profundizamos en ella y lo usamos de manera correcta,
  para mejorar la eficiencia, creatividad y volumen de ideas de EdgeLab».
- **Excepción declarada:** levanta, SÓLO para este piloto, la restricción de la sesión «sin búsqueda genética».
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `BUILDER_PILOTO`. **Etapa:** EF2 (¿genera señal el proceso?). **Herramienta:** `tools/sqx_builder_piloto.py`.

Antecedentes:
- **F-SQX-TSMOM-SP-D1 (NO_REPETIR):** Builder sobre S&P D1, 133.000 estrategias. La mejor real tenía t 4,13 y el máximo del nulo 5,54; el
  nulo superó al real en todos los cuantiles. En oro D1, real ≈ nulo.
- **F-SELECCION-EN-GRILLAS-GRANDES (NO_REPETIR):** elegir la mejor celda de una búsqueda grande no replica.
- **F-METASIMU-V2-MOTOR-TIMING (PISTA_VIVA):** un generador ciego al futuro, con selección simple Y nulo de exposición, sí produjo timing
  fuera de muestra. La diferencia está en medir el PROCESO contra su nulo, no la estrategia elegida.

Cambio respecto a falla previa:
- **El Builder no elige estrategias:** se mide si su distribución de resultados se separa de la de un nulo emparejado, con la misma
  configuración y el mismo presupuesto sobre los placebos `barras` de EURUSD (`NULO_EURUSD_M1_dukas_M1_b1..b3`).
- **Si se separa, el Builder es fuente de ideas:** se extraen los MECANISMOS (bloques recurrentes), se reescriben como reglas simples
  fijas y entran a la cadena normal (pre-registro, A5, placebo, canasta).
- **Ventana del Builder:** 2003-06-01 → 2011-12-30. Cualquier idea que salga se mide después SÓLO con sesiones ≥ 2012-01-01; los años que
  vio el Builder quedan fuera de su confirmación.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8.
- §4: selección y nulo.
- K32: contado antes.
- K38: regla de terceros fuera de su muestra.
- K60: la muestra no se cambia después.

Potencia previa:
- **Medición:** la distribución de un estadístico de proceso, no un efecto por operación.
- **Lectura:** cuantiles 50/90/99 y máximo del Sharpe IS anualizado de las estrategias con ≥ 2 operaciones por mes. 1 corrida real contra
  3 nulas.
- **Lo que se puede afirmar:** sólo una separación grande (cuantil 90 real > máximo de los cuantiles 90 nulos). Un resultado intermedio es
  NO_CONCLUYENTE y pide más corridas nulas.

Diagnóstico de mecanismo:
- **Única perilla:** el presupuesto (tiempo por corrida), igual para las 4.
- **Configuración:** la búsqueda EURUSD H1 de Nico clonada. Sin Retest de Monte Carlo, porque el filtro sería distinto entre real y nulo.
  Ranking sólo por trades > 2/mes, para registrar la distribución sin elegir.

## 1. Justificación económica
- Si EURUSD H1 tiene estructura explotable, una búsqueda amplia debería encontrar más (y mejores) reglas en el dato real que en un dato con
  la misma volatilidad y el orden destruido.
- Si no la encuentra, lo que el Builder «descubre» es ruido.

## 2. Cómo podría refutarse
- **Refutado:** el cuantil 90 y el máximo del real no superan a los de las 3 corridas nulas. Entonces el Builder, en esta forma, no aporta
  ideas sobre EURUSD H1 (alcance exacto: EURUSD H1, esta configuración, 2003–2011).
- **Riesgo a favor:** con 3 nulos, un real arriba de los 3 tiene p ≈ 0,25 por azar. Por eso se exige separación en varios cuantiles, no en
  uno; si es dudoso, más nulos.

## 3. Contador
- 1 prueba de proceso (real contra nulo) en `TRIAL_REGISTRY_GLOBAL.jsonl`.
- Las estrategias generadas NO cuentan como pruebas de reglas: ninguna se usa como regla. Cada mecanismo que se extraiga después se
  pre-registra y cuenta aparte.
