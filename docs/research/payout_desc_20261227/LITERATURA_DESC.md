# ¿Alcanza el impulso del cierre para pagar un micro?
Estado: EXPLORACION. Sólo DESC. Plan 87eadda0. Doce conteos previos, once pruebas de rentabilidad, cero candidatas.

**Decisión.** Descartar las entradas independientes de 15:30 a 16:00 NY en estos cuatro índices con el modelo de costos de EdgeLab. El movimiento del día describe mejor el cierre que la primera media hora en los cuatro, pero ni la mejor relación bruto/costo llega a 0,46. Incluso reduciendo la fricción a la mitad y manteniendo iguales los fills, todas seguirían perdiendo en promedio. No se simularon payouts ni se leyó REP, HOLDOUT o terminal.

## Qué aportó la investigación

**Internet.** Se contrastaron preguntas y resultados publicados con los antecedentes del repo. Son adaptaciones a futuros y ejecución en micros, sin pretender reproducir los estudios.

- [Gao, Han, Li y Zhou (2018), Market intraday momentum](https://doi.org/10.1016/j.jfineco.2018.05.009). En SPY entre 1993 y 2013 el rendimiento del cierre previo hasta las 10:00 anticipa la última media hora. Incluye la noche, a diferencia del movimiento 09:30–10:00 de la tanda 6. Motiva A.
- [Baltussen, Da, Lammers y Martens (2021), Hedging demand and market intraday momentum](https://doi.org/10.1016/j.jfineco.2021.04.029). En más de 60 futuros entre 1974 y 2020 estudian el rendimiento desde el cierre anterior hasta antes de la última media hora. Su explicación de cobertura de gamma corta motiva B. EdgeLab no observa el inventario de opciones del intermediario, así que una asociación de precios no demuestra esa causa.
- [Białkowski, Darolles y Le Fol, Improving VWAP strategies](https://ir.canterbury.ac.nz/bitstream/handle/10092/4534/12624569_VWAP_2310_2006_for_JBF.pdf). Modelar la distribución intradía del volumen puede reducir el error al ejecutar contra una referencia. El estudio trata de ejecución en acciones del CAC 40. No implica que una distancia al VWAP prediga retornos.
- [Out-of-Sample Evaluation of an Intraday Momentum Strategy for the S&P 500 ETF](https://papers.ssrn.com/sol3/Delivery.cfm?abstractid=7290621). El resumen reporta deterioro fuera de muestra de otra estrategia en SPY. Se tomó como advertencia metodológica para informar épocas separadas. No se trasladó su rentabilidad a estas reglas.

**Corpus del repo.** Se buscaron términos en los 407 TXT de corpus/ssrn/Normalizado/documentos. Hay 385 contenidos distintos por SHA-256 y 42 archivos mencionan VWAP, 41 con contenido distinto. Se revisaron pasajes relevantes de los siguientes trabajos. La búsqueda textual no equivale a una revisión integral de los 407 documentos.

| Identificador | Lectura y decisión |
|---|---|
| 0004 Cartea y Jaimungal, [ejecución contra VWAP](https://ssrn.com/abstract=2542314) y 0101 Dang y Chen, [participación dinámica](https://ssrn.com/abstract=2366177) | Separar el problema de ejecución de la señal direccional. Incluir una fricción completa por operación. |
| 0183 Białkowski et al. | Coincide con la fuente externa de volumen. Una sola evidencia. |
| 0372 Lee Chong Yul, VWAP-Based Regime Classification Model | Propone distancia normalizada al VWAP y deja la validación empírica como trabajo futuro. C prueba una versión propia con una desviación de los cierres ponderados. |
| 0022 y 0400 Bhatti, oro con VWAP y EMA | Son idénticos byte por byte. El autor informa 247 operaciones simuladas de XAU/USD en 2024. No se traslada esa cifra a MGC. Además, la exploración de metales del repo ya documenta problemas de transferencia. |
| 0195 Yuferova, Algorithmic Trading and Market Efficiency | El título dentro del archivo difiere del nombre. Estudia flujo de órdenes y cambios de microestructura en NYSE. No inferir órdenes limitadas ni agresión a partir de volumen M1. |

Antecedentes internos revisados en docs/research/literatura/momentum_intradia.md, metales_literatura_20261225/EXPLORACION.md y las pruebas anteriores de réplica ETF y reversión de inventario. El buscador de EdgeLab también marcó antecedentes negativos de reversión de bandas VWAP. Por eso C usa la distancia como confirmación del sentido del día.

## Protocolo

Cada señal parte del cierre de la barra de las 15:59 NY de la rueda NYSE inmediatamente anterior. Se exigen ambas ruedas completas de calendario, en DESC y fuera de la ventana potencial de roll. No se salta un día reservado ni un cierre anticipado. A toma el signo del cambio hasta la apertura de las 10:00. B lo mide hasta la apertura de las 15:29. C exige además que el precio de las 15:29 se aparte, en ese sentido, al menos una desviación ponderada del VWAP aproximado con cierres y volumen M1 de 09:30 a 15:28. Se excluyen empates.

Un contrato micro a las 15:30 NY, salida a las 16:00 NY o stop de hasta USD 240 antes de huecos incluida fricción base. Datos M1 del futuro de referencia y multiplicador del micro. La ventana de acciones de EE. UU. es una referencia común, no el cierre de negociación del futuro. Se requieren los 31 precios de minuto para evaluar la ejecución. Faltaron de cero a cuatro sesiones por variante, excluidas sólo al comprobar disponibilidad. Esta exclusión posterior puede sesgar las cifras. Las operaciones comparten fechas y condiciones. Las 16.584 filas corresponden a 2.022 fechas distintas.

**Frecuencia previa.** Desde enero de 2008 para NQ, ES e YM y enero de 2018 para RTY hasta septiembre de 2026, y de nuevo desde enero de 2020. Por regla y en ambos períodos se exigieron 4 operaciones mensuales incluyendo meses inactivos, 100 proyectadas por calendario REP y 0,60 desvíos como máximo para cubrir dos veces el costo. No se presumió potencia alternativa. RTY C proyectó sólo 99,22 en el recorte reciente a partir de 326 señales en 46 meses DESC y 14 meses REP. Se descartó antes de calcular su rentabilidad.

## Resultados netos en USD por operación

| Índice | A apertura | B día | C día y VWAP |
|---|---:|---:|---:|
| Nasdaq 100 | −4,75 | −2,79 | −2,47 |
| S&P 500 | −5,37 | −3,43 | −3,51 |
| Dow | −3,77 | −2,85 | −2,05 |
| Russell 2000 | −3,83 | −1,77 | Sin medir |

**Pregunta 1.** Todas las medias netas fueron negativas antes de 2020 y desde 2020. En el conjunto completo se operó de 6,58 a 15,60 veces por mes, con 23,85 % a 36,67 % de meses positivos. Se aplicó bootstrap mensual del SDK y BH al 10 % sobre doce pruebas, asignando p igual a 1 a la descartada. Todas las q fueron 1.

**Pregunta 2.** El placebo redistribuyó direcciones 10.000 veces dentro de cada año y regla manteniendo fechas, largos, cortos, stop y fricción. En ES B, neto de −3,43 frente a −6,17 del placebo, p unilateral 0,0036 sin corrección. La dirección contiene información relativa al placebo, insuficiente para cubrir los costos. El sorteo no preserva persistencia temporal de las direcciones.

| Regla | Operaciones | Costo actual | Máximo para equilibrio | R/mes | t mensual |
|---|---:|---:|---:|---:|---:|
| ES B | 2.001 | 5,78 | 2,34 | −0,221 | −3,25 |
| YM C | 856 | 3,75 | 1,70 | −0,056 | −1,59 |
| RTY B | 936 | 2,88 | 1,11 | −0,115 | −1,46 |

El máximo es el bruto medio en USD manteniendo tamaño, stop y ejecuciones originales. No supone que exista un proveedor a ese costo. La próxima pregunta útil es si la información del cierre mejora la salida de posiciones ya abiertas sin pagar otra ida y vuelta. Como control posterior, conté entradas anteriores a las 15:29 NY con salida posterior a esa hora en la base de cuatro estrategias desde 2020. Quedaron 206 de ORB_NQ y 14 de TESTIMONIO en índices, además de 11 en divisas que no corresponden a estas señales. Las 220 de índices, aun sin filtrar por dirección, proyectan sólo 66,96 en REP (220 × 14 / 46). No se ensayó el cambio de salida. No se modificaron reglas ni órdenes.

## Reproducción

Desde esta carpeta con el repo y los cuatro M1 de las tandas anteriores.

```bash
export M1_DIR=/tmp/m1
python cierre7.py
python medir7.py
python -m pytest -q test*.py
```

CONTEO7.csv guarda los 24 controles previos. MEDICION7.csv incluye los once resultados, costos adversos y épocas. OPS7.csv.gz conserva operaciones y resultados contrafactuales de ambos lados para el placebo.
