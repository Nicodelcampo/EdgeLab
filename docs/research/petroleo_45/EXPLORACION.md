# Tanda 45 · Datos, crudo y binarias

Estado: EXPLORACION. Sólo DESC, sin propuesta de operación real. [Plan](IDEAS.md) y [guía de sanidad](../../SANIDAD_DATOS.md).

## Datos y crudo

El control del 30/12 de Claude ya estaba en su rama y en la de Antigravity. La rama de Codex carecía de la última versión. La tanda 44 leyó precios directamente y asumió sellado al cierre. Esta tanda usa los lectores del SDK en apertura, controla el cambio de hora de octubre de 2020 y excluye marcas específicas de cambio de contrato.

[16 controles locales](SALUD45.csv). De las filas DESC, 87.304 requirieron mover el reloj, 2.150 cayeron en sesiones no hábiles y NKD tuvo un duplicado y una fila con cero. Los contadores se pueden superponer. En CL hay 2.657 sesiones, 188 marcadas por empalme, 12 cortas y una ventana sin marca. Los controles no detectaron fallas remanentes en los 16 futuros. El archivo local es una copia histórica, no se descargó una nueva versión de Kaggle. En RTY la prueba de reloj local cuenta 1.091 días con más de mil minutos, inferior al requisito de 1.500 del test de histórico completo. El control adaptado exige cobertura de 2017 a 2026 y al menos mil días para esa copia DESC y comprueba todas sus fechas.

[6J](YEN45.csv). El lector sí marca 09/03 y 07/12 de 2023. Coser y excluir las sesiones marcadas deja +4.372 USD adversos en 583 operaciones comunes de la fila 697, pero −5.287 sin los cinco mejores días. Esto corrige el diagnóstico anterior que excluía ventanas enteras. No incorporar.

[16 reglas de crudo](CL45.csv) y [operaciones](CL_OPS45.csv.gz). Reloj 0 es el del SDK y 1 adelanta las barras un minuto para aproximar el convenio anterior. El calendario se descubrió en la 44 y hay selección previa. Cada cifra siguiente promedia las medias de las 16 reglas, sin tratarlas como independientes. CL con multiplicador y costo MCL es una aproximación, no una ejecución histórica del micro.

| Días calendario | USD adversos por operación | Desde 2023 | Desde 2023 desplazando 1 min |
|---|---:|---:|---:|
| 1 a 4 | 5,62 | 10,04 | 9,40 |
| 5 a 25 | −7,13 | −11,92 | −12,23 |
| 26 a fin | 0,98 | −5,48 | −6,40 |

En ambos extremos juntos sólo 5 de 16 cubren doble fricción al reloj del SDK y una conserva neto adverso positivo desde 2023 al quitar cinco mejores operaciones. [Control diario](PARES45.csv) con cero cuando no se activa una variante y media sobre las 16 en fechas con alguna operación. [Diferencia con el centro del mismo mes y día de semana](CALENDARIO45.csv) desde 2023, en 61 fechas de inicio +26,96 USD por día comparable con intervalo descriptivo por meses de +7,26 a +45,89. Dos fechas sin par. En 91 días de fin +5,38 con intervalo de −8,54 a +19,96. Una fecha sin par. No son ganancias adicionales ejecutables. Investigar el principio de mes con un mecanismo previo y cotizaciones del micro, sin sumar una pata todavía.

## Binarias

Antigravity [respondió](../../transferencias/RESPUESTA_ANTIGRAVITY_2026-12-31.md). El [estudio posterior de seis pares](https://github.com/Nicodelcampo/EdgeLab/blob/00a9e52f15b78bf5afc0aa1d00c2581f47dc4485/docs/research/binarias_flujos_alta_frecuencia_20261231/EXPLORACION.md) informa 1.312 eventos y 62,6% para Londres y 744 y 64,1% para Tokio en DESC, y descarta NY10. Son 144 celdas primarias, con observaciones coincidentes. Su código agrupa por segundo y toma el último tick del segundo. Puede incluir una cotización posterior al instante solicitado. Además usa ajustes de fin de semana en Japón. El índice antiguo quedó desactualizado sobre las reservas de M2. No volver a abrirlas.

[Comparaciones](FX45.csv) y [eventos](FX_OPS45.csv.gz). En USDJPY a 00:55:01 UTC y 300 s, calendario nominal y 420 fechas disponibles, tomar el último tick de ese segundo da 64,29% y tomar el último ya conocido da 67,62% con tolerancia 120 s. En el calendario japonés del SDK, que también usa feriados y último hábil, quedan 407 fechas a tolerancia 5 s y 67,32% de acierto. Las fechas de Tokio proceden de recortes de la tanda 41, no de todos los ticks de Antigravity. Por ello no se atribuye la diferencia total al reloj.

[Prueba de demoras](ESTRES45.csv). Un evento por fecha y par. Promedio uniforme de demoras adicionales 0, 1, 2 y 5 s con vencimiento relativo de cinco minutos. Puntas válidas de antigüedad máxima 5 s, empates perdidos, retorno por unidad a pago hipotético de 80%. Intervalos de 10.000 remuestreos por mes, descriptivos sin ajuste por búsqueda. Se comparan fechas con las cuatro demoras.

| Caso | n | Acierto | Retorno | Intervalo 95% | Con 0,5 pip adverso |
|---|---:|---:|---:|---:|---:|
| USDJPY pago SDK | 404 | 63,12% | 13,61% | 5,33 a 21,74% | 3,03% |
| USDJPY control | 1.015 | 50,05% | −9,91% | −15,38 a −4,52% | Ver tabla |
| EURUSD fuerte | 115 | 60,65% | 9,17% | −3,29 a 23,24% | 0,17% |
| GBPUSD fuerte | 76 | 60,86% | 9,54% | −7,95 a 28,72% | 1,84% |

Londres es una variante. Falta el inicio de la ventana original a las 15:45 UK en los recortes. Se mide el cambio de 6E o 6B desde esa hora hasta las 15:59, antes de una reversión a las 16:01 liquidada en Dukascopy. Señal fuerte si la magnitud supera el percentil 75 de hasta 60 ruedas previas, mínimo 20. En días débiles los retornos son −4,79% y −7,76%. Ninguna simulación observa una plataforma de binarias. En Tokio con 0,5 pip adverso, contar además 13 faltantes como pérdidas da −0,18%. El siguiente paso es contrastar el reloj y cotizaciones en demo, guardando ausencias, precio, pago y vencimiento de todos los avisos.

## Reproducir

En la raíz definir M1_DIR con los parquet NT8, EDGELAB_DATOS con un directorio nuevo y TICKS45 con los recortes DESC de la 41. Ejecutar en esta carpeta, por orden, preparar.py, crudo.py, yen.py, binarias.py y estres.py. Conservar los archivos de la 44 en su ruta. No usar los registros de REP o HOLDOUT de otras ramas.
