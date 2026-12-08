# Pre-registro — Ortogonalidad de las mesetas amplias: ¿la misma regla con otros parámetros es una estrategia descorrelacionada?

Estado: VIGENTE — pre-registro committeado antes de correr el análisis.

North Star sha256: 16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345
Fecha: 2026-12-08 · Etapa del embudo: EF2 (exploratorio; DESC → REP de A3, ningún holdout) · Familia: ORTOGONALIDAD_MESETAS

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §1 (cadena estándar), §6 (errores K y guardas), §7 (diagnóstico de grilla,
K55/K56: grillas casi copias) y §9 (K67, calibración por canastas y N_eff).

Antecedentes: `python tools/antecedentes.py "meseta amplia ortogonalidad variantes decorrelacionadas mismos parametros canasta"`.
Encontró:
- `F-N-DILUYE-SOLO-CON-MECANISMOS-DISTINTOS` (PALANCA_DE_DISENO): el N diluye sólo si suma mecanismos distintos.
- `F-GRILLAS-CASI-COPIAS-Y-EPISODIOS`: leer una grilla por su número efectivo de variantes.
- `F-AJUSTE-FINO-NO-PAGA`: mover una perilla dentro de una meseta no mejora fuera de muestra.
- `F-FRECUENCIA-POR-SELECCION` (NO_REPETIR): ganar frecuencia filtrando lo ya elegido no funciona.
- `F-MESETAS-PARES-FRANKLIN-SUB` y `mesetas_y_regimenes_20261208/INFORME_MESETAS_Y_REGIMENES.md` (Antigravity): 7 pares de la
  misma familia sobre 100 estrategias ya curadas; los que confirman son submecanismos (FS_O, FS_S, FS_N), es decir eventos distintos.

Código reutilizado: `edgelab.research.regimen_offline.decodificar` (lector de cubos) y la semántica de celdas acumuladas de
`edgelab.research.grilla_masiva.tensor/acumular` (modos grupo, ge, le, eq_any, extremos). Lo nuevo es la pertenencia de cada
operación a una celda (para medir solapamiento de eventos entre celdas) y las canastas congeladas en DESC.

Cambio respecto a falla previa: el informe de Antigravity buscó pares sobre estrategias ya curadas (selección heredada) y sin
nulo. Esta corrida (1) usa las grillas completas de 106 cubos (47 familias), sin curaduría; (2) clasifica cada par por la
fuente de la decorrelación (eventos disjuntos, filtros anidados, misma entrada con otra salida); (3) compara contra canastas
al azar de la misma meseta; (4) congela todo en DESC y lee REP una sola vez. No se elige ninguna regla para operar.

## Hipótesis

Pregunta de Nico (2026-12-08): en las mesetas amplias, ¿dos versiones de la misma regla con distintos parámetros son
rentables y suficientemente descorrelacionadas como para operarlas juntas como estrategias distintas?

Justificación económica: si una regla captura un mecanismo real, sus variantes que operan **eventos distintos** (otro
horario, otro lado, otro umbral disjunto) son apuestas casi independientes sobre el mismo mecanismo: sumarlas sube la
frecuencia y el Sharpe sin bajar el R por operación. Las variantes que operan **los mismos eventos** con otra salida o un
filtro anidado sólo reparten la misma apuesta; su decorrelación aparente en la muestra de elección es ruido de pocos días
y no debería persistir.

Cómo podría refutarse:
- si la canasta descorrelacionada congelada en DESC (B2) no supera en Sharpe REP a la mejor celda sola (B0), la
  descorrelación dentro de una meseta no se aprovecha;
- si B2 no supera a canastas al azar del mismo tamaño dentro de la misma meseta, elegir por decorrelación no agrega nada;
- si la canasta restringida a eventos disjuntos (B3) no supera a B2, la fuente de la decorrelación no importa.

## Diseño (congelado)

- **Datos:** los 106 cubos de `nicolasbuttaro/edgelab-cubos-regimen` (`data/cubos_regimen/x/*.json`), R neto por operación,
  2025-08-05 a 2026-09-30. DESC: sesiones < 2026-04-01. REP: 2026-04-01 a 2026-09-30. Nada ≥ 2026-10-01.
- **Celdas:** las de la grilla acumulada (misma semántica que `grilla_masiva.tensor`). Elegibles: ≥ 30 operaciones en DESC.
- **Meseta (DESC):** celdas elegibles con R medio por operación > 0 y t del R diario ≥ 1,0. Si pasan más de 200, las 200 de
  mayor t. Un cubo entra si su meseta tiene ≥ 5 celdas.
- **Serie diaria:** suma de R del día por celda sobre el calendario de sesiones del cubo (0 si no opera).
- **Solapamiento de eventos** entre dos celdas: Jaccard de las operaciones de cada una, evaluando la perilla `ejecución` en el
  nivel de la primera (así dos salidas distintas de la misma entrada cuentan como los mismos eventos).
- **Clase del par:** `disjuntos` (Jaccard 0), `misma_entrada_otra_salida` (difieren en `ejecución` y Jaccard ≥ 0,8),
  `solapados` (el resto).
- **Canastas** (todas congeladas con DESC; peso igual, media de las series diarias de sus miembros):
  - B0: la celda de mayor t en DESC.
  - B1: toda la meseta.
  - B2: greedy por t decreciente, agregar si |corr DESC| ≤ 0,45 con todas las ya elegidas, hasta 5.
  - B3: como B2 pero exigiendo además Jaccard 0 con todas las ya elegidas.
  - Nulo: 200 canastas al azar del tamaño de B2 dentro de la meseta.
- **Pruebas primarias** (3, BH q 0,10; unidad = familia, promedio de sus cubos, t de una muestra):
  - P1: Sharpe REP (B2) − Sharpe REP (B0) > 0.
  - P2: Sharpe REP (B2) − mediana del nulo > 0.
  - P3: Sharpe REP (B3) − Sharpe REP (B2) > 0 (cubos donde B3 tiene ≥ 2 miembros).
- **Descriptivo:** corr REP mediana por clase de par; Spearman corr DESC → corr REP por clase (¿persiste la
  decorrelación?); R neto REP por día de cada canasta con su t; fracción de celdas de la meseta con R REP > 0 frente al
  total de celdas elegibles; Sharpe REP predicho por la fórmula S·√(n/(1+(n−1)ρ̄)) frente al realizado.

Diagnóstico de mecanismo: se reporta por cubo cuántas celdas elegibles y de meseta hay, el número efectivo de variantes de
la meseta (N_eff = (Σλ)²/Σλ² de la matriz de correlación DESC) y qué perillas diferencian a los miembros de B2 y B3.
Episodios: R REP de cada canasta por mes (abr–sep), para ver si un solo mes la sostiene.

Potencia previa: análisis analítico sin operaciones propias previas. La unidad son ≈ 40 familias con meseta. Con
desvío entre familias de la diferencia de Sharpe ≈ 1,0 (anualizado, 6 meses de REP), la diferencia mínima detectable con
potencia 0,8 a α 0,05 unilateral es ≈ 2,5·1,0/√40 ≈ 0,39. Se publica la MDE observada; un nulo sin potencia no cierra nada.

Número efectivo de hipótesis: 3 primarias. Lo demás es descriptivo.

Riesgos y datos faltantes:
- REP ya fue leído por campañas previas de estos cubos (F-REGIMEN-OFFLINE): no es una réplica virgen, es una lectura
  exploratoria; cualquier canasta interesante va a HOLDOUT A5 o forward, nunca a operar desde acá.
- 6 meses de REP: Sharpe con error estándar ≈ 1,4 por cubo; sólo se lee agregado.
- Los cubos de la misma familia en distintos instrumentos no son independientes: por eso la unidad es la familia.
