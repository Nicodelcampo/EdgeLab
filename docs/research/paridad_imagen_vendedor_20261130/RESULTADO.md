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
- **Resultado:** 5.291 puntos.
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

## 6. Contra el producto original en NT8, operación por operación (agregado el 2026-11-30)
- **Datos:** tres grillas del Strategy Analyzer del FUNDEDSYNCSTACK original, exportadas por Nico el 2026-11-20.
  - Período: 2024-01-01 → 2026-09-30, modo cartera, `NQ DEC26` ajustado hacia atrás.
  - Copias en `grillas_nt8/`. Resultado en `RESULTADO_GRILLAS_NT8.json`, generado con `python tools/paridad_imagen_vendedor_20261130.py grillas`.
  - Sin T, Q ni N.
  - Las tres corridas difieren en configuración: 10a98cc0 y c92ab1d1 cambian C, R, S y V respecto de 18317f22.
- **Uso:** es una verificación de paridad, el uso permitido del firewall. No se mide rentabilidad: en modo cartera NT8 empareja entradas
  de un módulo con salidas de otro (55–59 % de las filas), así que el P&L por módulo de la grilla no vale.
- **Qué se compara:** las órdenes de entrada de cada módulo (hora y sentido, tolerancia 1 min) contra EdgeLab.
  - EdgeLab corre igual que NT8: desde 2024-01-01 sin historia y sobre la misma serie ajustada.
  - La serie ajustada se reconstruye con los 11 escalones del ajuste por vencimiento (de 2.731,5 a 0 puntos), medidos en las operaciones
    emparejadas. Con ella los precios de entrada coinciden al tick.
- **Confirmaciones:**
  - V hace su primera operación el 2024-12-20: el Strategy Analyzer arranca sin historia, igual que lo que mostró la imagen (§2).
  - El ajuste de precios no cambia la coincidencia: la diferencia que queda no son los datos.

| Módulo | Misma entrada (±1 min), 18317f22 | Mismo día y sentido | Precio igual al tick | Lectura |
|---|---|---|---|---|
| **E** | 0,98 | 0,99 | 1,00 | Paridad |
| **R** | 0,96 | 0,98 | 1,00 | Paridad |
| **C** | 0,96 | 0,98 | 0,77 | Paridad (sólo con la configuración de 18317f22) |
| **S** | 0,76 | 0,86 | 1,00 | Casi |
| **V** | 0,55 | 0,95 | 1,00 | Mismos días; la entrada exacta difiere |
| **A20** | 0,32 | 0,85 | 1,00 | Mismos días; corrida en múltiplos de 20 min (vela de 20 min distinta) |
| **A1** | 0,25 | 0,88 | 0,94 | Mismos días; la entrada exacta difiere |
| **O** | 0,86 | 0,87 | 0,01 | Misma hora *de reloj* leída en hora de Chicago, otra vela: **hora local** |
| **Z** | 0,41 | 0,41 | 0 | **Hora local**, más otros días |
| **W** | 0,19 | 0,97 | 0,67 | Mismos días; NT8 con 43 % más de entradas |
| **P** | 0,04 | 0,53 | 0,71 | Distinta (NT8 610 entradas, EdgeLab 363) |
| **F** | 0,03 | 0,34 | 0 | Distinta y en hora local |

- **Hallazgo operativo: Z, O y F del producto siguen el reloj de la PC.**
  - La grilla está en hora de Buenos Aires. Z entra a las 08:32 locales: son las 06:32 ET en invierno.
  - EdgeLab y el diseño (inicio de la sesión regular) la ponen a las 08:32 de **Chicago**.
  - O entra a las 17:02 locales en vez de las 17:02 de Chicago.
  - Por eso coinciden en el número de la hora y no en el precio: en una PC con hora de Argentina operan en otra vela.
  - R, A20, E, S, V y A1 sí convierten bien.
  - **T no está en las grillas:** hay que verificar que entre a la apertura regular de Nueva York antes de operarlo en esa PC.
- **Comparación con la paridad contra la imagen (§4):**
  - Coinciden en los dos lados: R, V y, en días, A20.
  - E y C coinciden operación por operación pero no contra la imagen. La imagen es de otra configuración o la lectura de esas dos curvas,
    tapadas, es débil.
  - W y P no coinciden en ninguno.
  - O: la imagen no coincide; la grilla de Nico tiene la hora corrida.

## 7. ¿Cambia alguna conclusión?
- **La evidencia sobre R y V no cambia:** sus traducciones reproducen al producto operación por operación.
- **A20 y Z no cambian; T queda sin verificar:**
  - A20 reproduce las curvas (§4) y los mismos días, pero no la entrada exacta.
  - Z en la grilla está afectado por la hora local.
  - T no está en las grillas.
  - La evidencia de EdgeLab sobre T, Z y A20 es sobre **la traducción de EdgeLab**. Su transferencia al producto es por la curva (§4),
    no por las operaciones.
- **Cómo aplicarlas:**
  - En el producto original, la PC (o la opción de huso horario de NT8) tiene que estar en hora de Chicago o de Nueva York. Si no, Z, O y F
    operan a otra hora.
  - Toda corrida de prueba en el Strategy Analyzer tiene que cargar al menos un año de historia antes del inicio (V y otros calientan
    252 sesiones).
- **Nivel de confirmación:** no cambia.
  - Todo lo medido hasta 2026-09 está dentro de la muestra del vendedor, que vende desde el 2026-09-01.
  - Lo que confirma sin sobreajuste del vendedor es el forward desde esa fecha. Para nosotros es el TERMINAL, sellado, con la apertura
    `FUNDEDSYNC::holdout_TZR_20261116` ya registrada.
  - Sobre la idea de Nico: es correcta en el principio, con tres condiciones:
    1. **Potencia:** hacen falta ≈ 13–15 meses con el efecto de desarrollo para T. Uno a tres meses no distinguen nada.
    2. **La elección es nuestra:** T, R, Z y A20 se eligieron entre 15 módulos mirando 2022–2026. El forward cuenta esas 4, ya registradas.
    3. **Se mide la configuración congelada,** en hora correcta.
  - Septiembre de 2026 (fuera de la muestra del vendedor) ya está en nuestro desarrollo y es mes HOLDOUT A5. No suma como confirmación.

Episodios (§6):
- primera operación de V el 2024-12-20;
- 11 escalones de vencimiento;
- Z, O y F en hora local;
- C, R, S y V cambian con la configuración entre corridas.

Aporte al referente:
- R, E, C y S de EdgeLab reproducen al producto operación por operación, con precio igual al tick.
- Se encontró que Z, O y F del producto operan a otra hora en una PC con hora de Argentina: es un riesgo operativo directo sobre Z.

## 8. Con la hora correcta la réplica coincide en 12 módulos (agregado el 2026-12-22; reemplaza la lectura por módulo de §6)
- **Corrida:** el mismo producto (1.0.0.5, build 2026-10-29.1), 2024-01-01 → 2026-09-30, NQ DEC26 sin ajustar, modo cartera, perfil
  Lucid50K, bloqueo de noticias apagado. Windows, NinjaTrader **y los datos guardados** en hora de Chicago.
- **Qué fallaba en noviembre:** la hora, no la traducción. Además de Windows y NT8, el historial M1 de NQ estaba grabado en hora de Buenos
  Aires y NT8 lo leía como hora local; hubo que volver a bajarlo. ES y MNQ muestran las mismas horas en sus archivos.
- **Uso:** paridad. No se midió rentabilidad ni se eligió ninguna regla.

| Módulo | Entradas NT8 / EdgeLab | Misma entrada (±1 min) | Mismo precio | Misma salida (±1 min) | Mismo precio de salida |
|---|---|---|---|---|---|
| **R** | 92 / 90 | 0,967 | 1,000 | 1,000 | 1,000 |
| **Z** | 73 / 73 | 1,000 | 1,000 | 0,986 | 0,986 |
| **A20** | 634 / 630 | 0,989 | 0,997 | 0,960 | 0,995 |
| **V** | 403 / 404 | 0,938 | 1,000 | 0,965 | 0,990 |
| **S** | 1183 / 1189 | 0,986 | 1,000 | 0,988 | 0,889 |
| **E** | 634 / 624 | 0,975 | 1,000 | 0,982 | 0,997 |
| **C** | 179 / 176 | 0,966 | 0,827 | 0,955 | 0,899 |
| **O** | 182 / 188 | 0,923 | 1,000 | 0,884 | 1,000 |
| **W** | 3360 / 3340 | 0,992 | 0,999 | 0,998 | 0,998 |
| **P** | 365 / 363 | 0,992 | 1,000 | 0,972 | 0,994 |
| **F** | 223 / 223 | 0,996 | 1,000 | 0,991 | 1,000 |
| **A1** | 2547 / 2543 | 0,993 | 1,000 | 0,994 | 0,998 |

- **Diferencias que quedan:** O (parte de los días), V (una vela de 5 min de diferencia), C (minutos y precio) y precio de salida de S.
  En E, varias caen en lunes de cambio de contrato.
- **Sin comparar:** T, Q y N vienen apagados y el panel no permite prenderlos.
- Salida completa: `RESULTADO_ORIGINAL_CT.json`. Comando: `python tools/paridad_imagen_vendedor_20261130.py originales <carpeta>`.

## 9. Diferencias resueltas (2026-12-22)

Paridad con `cartera_CT2.csv` (2024-01-01 a 2026-09-30, Chicago). Mide si copiamos el producto, no si gana.

| Módulo | Producto en réplica | Réplica en producto | Mismo precio | Misma salida | Mismo precio de salida |
|---|---|---|---|---|---|
| Z | 1,000 | 1,000 | 1,000 | 1,000 | 0,986 |
| F | 0,996 | 0,996 | 1,000 | 1,000 | 1,000 |
| O | 0,995 | 0,995 | 1,000 | 0,995 | 1,000 |
| C | 0,994 | 1,000 | 1,000 | 0,983 | 1,000 |
| A1 | 0,993 | 0,994 | 1,000 | 0,994 | 0,998 |
| W | 0,992 | 0,998 | 0,999 | 0,998 | 0,998 |
| P | 0,992 | 0,997 | 1,000 | 1,000 | 0,997 |
| A20 | 0,991 | 0,997 | 0,997 | 0,997 | 0,995 |
| V | 0,988 | 0,990 | 1,000 | 0,993 | 1,000 |
| S | 0,986 | 0,981 | 1,000 | 0,988 | 1,000 |
| E | 0,975 | 0,990 | 1,000 | 0,990 | 0,998 |
| R | 0,967 | 0,989 | 1,000 | 1,000 | 1,000 |

Causas corregidas:
- la sesión RTH de NT8 cierra 16:00 CT, no 15:15 (V);
- a las 15:00 la última vela diaria cerrada es la de ayer; la vela diaria se arma con el día ETH y cierre de las 15:00 (O);
- las limitadas exigen atravesar el precio y llenan al límite; el medio tick sube en C;
- el cierre diario se evalúa en cada vela de un minuto (A1, A20, S);
- en C, stop y objetivo actúan desde la vela siguiente a la entrada: deducido de las operaciones, no documentado;
- en P, un stop nacido del lado equivocado no se coloca: evidencia de una sola operación.

Lo que queda viene, probablemente, de nuestro M1: falta 2025-06-30, 2025-07-01 y 2026-01-26 están incompletos, y en los cambios de
contrato faltan las velas del domingo de 17:00 a unas 22:00 CT. Unas 10 diferencias siguen sin explicación.
**Las series anteriores de estos módulos se calcularon con las reglas viejas: hay que rehacerlas antes de usarlas (sobre todo O).**

**T, Q y N siguen sin verificar.** Una plantilla con sus interruptores prendidos corrió con los valores de fábrica. No se forzó el producto.
Q cambió además porque comparte ejecutor con R, Z y E.

## 10. La curva publicada parece una cuenta común, no cada módulo por separado (2026-12-22)
**Qué se comparó:** los mismos puntos vectorizados de §1 contra la réplica corregida, de septiembre de 2021 a abril de 2026, en dólares brutos (sin costos)
y con una escala libre por módulo. La imagen que pasó Nico el 2026-12-22 es el mismo archivo (mismo sha256).

**Idea:** NT8 empareja entradas y salidas por orden de llegada (FIFO). Con todos los módulos en una estrategia, la salida de uno cierra la entrada de otro.
En `cartera_CT2.csv`, el 60 % de las filas del producto tiene la salida de otro módulo; en la réplica mezclada, el 63 %.

| Módulo | r mensual por separado | r mensual cuenta común | Otro módulo (p95) | r nivel cuenta común | USD propio | USD cuenta común |
|---|---|---|---|---|---|---|
| R | 0,73 | 0,87 | 0,50 | 0,99 | 171.235 | 91.445 |
| W | 0,17 | 0,85 | 0,32 | 0,99 | 202.325 | 583.305 |
| A20 | 0,73 | 0,85 | 0,33 | 0,98 | 457.300 | 319.560 |
| F | 0,42 | 0,84 | 0,18 | 0,29 | 77.205 | 7.485 |
| A1 | 0,34 | 0,83 | 0,51 | 0,96 | 148.705 | 304.840 |
| Q | 0,16 | 0,83 | 0,47 | 0,99 | 332.010 | 768.380 |
| V | 0,66 | 0,80 | 0,31 | 0,99 | 266.640 | 282.925 |
| T | 0,56 | 0,77 | 0,42 | 0,97 | 1.094.190 | 570.665 |
| O | 0,63 | 0,57 | 0,23 | 0,99 | 174.700 | 189.885 |
| E | 0,31 | 0,56 | 0,33 | 0,83 | 39.710 | 58.275 |
| P | 0,38 | 0,56 | 0,16 | 0,99 | 407.250 | 485.545 |
| S | 0,25 | 0,28 | 0,13 | 0,86 | 273.950 | 122.640 |
| Z | 0,14 | −0,04 | 0,15 | 0,84 | 129.950 | 13.655 |
| **Media** | **0,42** | **0,66** | | | | |

C no se mide (21 puntos). Suma de los 14: 3,82 millones por separado y 3,83 en cuenta común: cambia el reparto, no el total.

- **Controles:** separar en dos cuentas por bundle (A y B) da 0,58; 20 particiones al azar dan 0,48 a 0,60. No hay señal de que se haya corrido por bundle.
  Se miraron cinco armados: separado, cuenta común, por bundle, por bundle a 1 contrato y sin T ni Q.
- **Es una inferencia.** El vendedor no dice cómo armó el gráfico. La mezcla del export sí está medida; la de la imagen se deduce del ajuste.
- **T y Q:** sus curvas superan a las de otros módulos. Es el primer apoyo externo a esas dos réplicas, pero no es paridad por operación. N no está en la imagen.
- **Sin resolver:** Z y S no ajustan; F acierta los meses pero no el nivel (cae donde la imagen sube). El reparto depende del orden exacto de cada llenado
  y del tamaño, que en la réplica no coincide del todo (§9).
- **Lectura:** las curvas publicadas no sirven para juzgar un módulo suelto. Para eso, `docs/research/fundedsync_modulos_desc_20261222/EXPLORACION.md`.

Gráfico: `COMPARACION_CUENTA_COMUN.png`. Guiones: `cuenta_comun_1_operaciones.py`, `cuenta_comun_2_reparto.py`, `cuenta_comun_3_controles.py`.
