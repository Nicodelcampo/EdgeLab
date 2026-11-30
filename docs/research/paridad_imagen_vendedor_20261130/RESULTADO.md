# PARIDAD-IMAGEN-VENDEDOR: con el backtest arrancando el 2021-09-01 y el tamaño del vendedor, 6 de 14 curvas de FundedSync coinciden con la imagen; O, S, W, Q, E y Z siguen distintas (resultado, 2026-11-30)

Estado: RESULTADO — descriptivo. Compara curvas ya medidas contra una imagen publicada: no hay pre-registro, no se elige ninguna
regla, no hay P&L nuevo de research y no se toca el holdout (los datos cortan en 2026-04-30).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Herramienta: `python tools/paridad_imagen_vendedor_20261130.py vectorizar|correr|correr_sep|comparar`.
- Salidas:
  - `PUNTOS_LIMPIOS.csv` (vectorización);
  - `EDGELAB_USD_DIARIO_DESDE_20210901.csv.gz` (principal) y `EDGELAB_USD_DIARIO.csv.gz` (con historia desde 2020-06);
  - `RESULTADO.json`, `COMPARACION_14_MODULOS.png`, `VECTORIZACION_SUPERPUESTA.png`;
  - la imagen: `vendedor_20261130.webp`.
- Antecedentes: `fundedsyncstack_20261115/paridad_vendedor/` (Antigravity, 21-nov) y `verif_vendedor_20261120/`.

## 1. Vectorización: sólo tramos claros y sin superposición
- **Color de cada línea** muestreado en el gráfico, no en la leyenda. La leyenda sale lavada por la compresión (T: `#74a89e` en la
  leyenda contra `#85cdbf` en la línea).
- **Criterio de asignación de un píxel:** se proyecta sobre la mezcla fondo→color de cada módulo, para contemplar el antialiasing.
  Se asigna sólo si se cumplen las tres condiciones:
  - el ajuste es bueno;
  - el píxel es opaco;
  - el módulo gana por margen al segundo.
- **Criterio de una columna:** cuenta para un módulo si tiene una sola corrida de ese color de ≤ 5 px y ningún otro módulo a ±3 px.
- **Continuidad:** se descarta el punto que se aparta más de 6 px de la mediana móvil.
- **Diferencia con la vectorización del 21-nov:** aquella asignaba con reglas de fecha y nivel ajustadas a la imagen. Ésta no usa
  ninguna regla por módulo.
- **Resultado:** 5.091 puntos.
  - 13 módulos con 190 a 770 puntos cada uno y 40 a 53 meses cubiertos.
  - **C** sólo tiene 21 puntos: va casi siempre tapada y no se puede medir.
  - Ruido de la vectorización por debajo de 0,5 px. La imagen no es lo que limita la paridad.

## 2. Eje temporal: las etiquetas marcan el 1-ene; la curva empieza en septiembre de 2021
| Lectura | Valor |
|---|---|
| Etiquetas anuales | x = 88, 365, 642, 920, 1.197 px (277,25 px por año) |
| Barrido de desfase común (−180 … +180 días, r medio de incrementos mensuales) | máximo en **0 días** (0,35; a ±30 días cae a 0,15) |
| Primera columna con curvas | **2021-09-13** |
| Borde derecho de la imagen | **2026-04-19**: la imagen está recortada, no llega a septiembre de 2026 |

- **El «1 de septiembre» es el arranque del backtest del vendedor, no el final.**
- **Lo muestra V:** necesita 252 sesiones de ATR diario antes de operar, y en la imagen queda plana hasta mediados de 2022.
- **Barrido del arranque, 8 fechas** (V, T y O, los módulos con calentamiento):

  | Arranque | Error de V (unidades de grilla) |
  |---|---|
  | 2021-06-01 | 0,155 |
  | 2021-08-01 | 0,094 |
  | 2021-08-16 a 2021-10-01 | 0,078–0,082 |
  | 2021-11-01 | 0,074, pero T empeora |

  Se toma **2021-09-01**. Es la pista de Nico y cae dentro del tramo plano.
- **Con historia previa desde 2020-06**, V da error 0,22 y coincidencia mensual 0,51. **Arrancando el 2021-09-01** da 0,078 y 0,69.

## 3. Escala: la imagen no tiene una escala común
- **Escala común:** una sola escala USD → grilla para los 14 módulos explica R² = 0,23.
- **Escala por módulo:** va de 9.000 (Q) a 1,2 millones (S) USD por unidad de grilla.
- **Ninguna normalización simple la explica:** no es proporcional al desvío mensual, ni al riesgo por operación, ni al total.
- **Decisión:** la paridad se mide con **una sola escala libre por módulo**, porque el gráfico la tiene, y sin ningún otro ajuste.
  - Tamaño: el que trae cada módulo del vendedor (`edgelab.research.fundedsyncstack`, perfil `il_fabrica`).
  - Ejemplos: P y Q con tamaño dinámico (mediana 6 y 7 contratos), T y V 3, A20 y Z 2.
- **Por qué no usar 1 contrato:** medir a 1 contrato (`FS_OPS_NQ_IL`) empeora A1 (nivel 0,62 contra 0,95), W (0,50 contra 0,93),
  P y Q. La imagen está en el tamaño del vendedor.

## 4. Paridad por módulo (arranque 2021-09-01, tamaño del vendedor)
**Cómo leer la tabla:**
- **r nivel:** correlación de la curva.
- **r Δmes:** correlación de los incrementos mensuales. Es la medida exigente.
- **Nulo p95:** el r Δmes de la imagen de ese módulo contra las curvas de EdgeLab de los otros 13. Mide lo que se explica sólo porque
  todas siguen al Nasdaq.
- **Techo:** la misma medida con la curva de EdgeLab rasterizada a 1 px en las mismas columnas. Da 0,95–1,00 en todos.

| Módulo | Puntos | r nivel | r Δmes | Nulo p95 | Lectura |
|---|---|---|---|---|---|
| **A20** | 346 | 0,98 | **0,74** | 0,35 | Coincide |
| **R** | 382 | 0,97 | **0,73** | 0,36 | Coincide; en 2022 la imagen sube antes (≈ +0,2 unidades) |
| **V** | 620 | 0,99 | **0,69** | 0,24 | Coincide, con arranque 2021-09 |
| **T** | 348 | 0,98 | 0,56 | 0,50 | Coincide en forma; los incrementos sólo apenas sobre el nulo |
| **P** | 407 | 0,99 | 0,38 | 0,16 | Coincide en forma |
| **A1** | 772 | 0,95 | 0,34 | 0,52 | Coincide en forma; incrementos chicos y ruidosos |
| F | 460 | 0,76 | 0,43 | 0,31 | Parcial: la imagen sube antes, en 2022–2023 |
| Q | 228 | 0,96 | 0,12 | 0,55 | Forma general sí; mes a mes no |
| O | 191 | 0,89 | 0,61 | 0,17 | **No coincide en nivel** (error 1,27 unidades) |
| S | 237 | 0,79 | 0,25 | 0,14 | **No coincide** |
| W | 541 | 0,93 | 0,17 | 0,42 | **No coincide en el recorrido** (EdgeLab sube antes) |
| E | 290 | 0,72 | 0,27 | 0,41 | No coincide mes a mes |
| Z | 448 | 0,87 | 0,14 | 0,27 | Nivel sí; incrementos no (opera ≈ 2 veces por mes) |
| C | 21 | — | — | — | No medible (tapada) |

**Detalle de los que no coinciden:**
- **O:** la imagen es una escalera estable. EdgeLab baja hasta −1,5 unidades en 2023 y recupera en 2025.
- **S:** la imagen baja a −0,3 en 2023. EdgeLab queda plana.

**Tres maneras de leer la paridad:**
- **Paridad lograda (6):** A20, R, V, T, P y A1. La curva de EdgeLab con el tamaño del vendedor, arrancando el 2021-09-01, se
  superpone a la imagen.
  - Entre ellas están las tres con evidencia propia en EdgeLab: T, R y A20.
  - Z es parcial: nivel bien, operaciones mes a mes no.
- **Paridad no lograda (6):** O, S, W, Q, E y Z. La diferencia no es de vectorización (el techo es ≈ 1). La imagen no alcanza para
  decir cuál de estas causas es:
  1. el código (traducción del IL);
  2. los datos (el vendedor usa su propio feed y su propio empalme de contratos);
  3. la configuración que usó el vendedor para el gráfico.
- **Lo que NO se hizo, a propósito:** ajustar parámetros por módulo para pegar la curva a la imagen. Con 1 imagen y 50 meses, eso
  produce paridad de ruido, que es el riesgo del perfil `vendedor_calibrado` del 21-nov.

## 5. Qué hace falta para la paridad total
- **Paso decisivo:** que Nico corra FundedSync original (licenciado) en el Strategy Analyzer de NT8, 2021-09-01 → 2026-09-01, cada módulo
  con su configuración por defecto, y exporte las operaciones.
  - Con la lista de operaciones del producto real, la comparación es operación por operación: entrada, salida, tamaño.
  - Eso separa código de datos.
  - Es el único camino que no ajusta a una imagen.
- **Prioridad:**
  1. O, S y W: son las curvas más distintas;
  2. después Q, E y Z.

Diagnóstico de grilla: sin grilla de estrategias. Un parámetro calibrado contra la imagen (la fecha de arranque, 8 valores, sólo con V, T
y O, y con la pista previa de Nico) y una escala libre por módulo, que la imagen exige. Nada más se ajustó.
Episodios:
- V plana hasta 2022-08 (calentamiento de 252 sesiones);
- R sube antes en 2022;
- S baja en 2023 sólo en la imagen;
- O cae en 2023 sólo en EdgeLab;
- W diverge en 2023–2024.

Aporte al referente:
- Se sabe qué traducciones de FundedSync reproducen al vendedor (T, R, A20, V, P, A1) y cuáles no (O, S, W, Q, E, Z), con una medida
  que no se ajusta a la imagen.
- Las conclusiones de evidencia sobre T, R y A20 descansan en traducciones que coinciden con el producto.
