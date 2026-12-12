# Revisión de conclusiones viejas con lo que se midió el 2026-12-11

Estado: PROPUESTA — revisión de lectura, no prueba: no lee precios, no suma ensayos al contador global y no cambia la semántica de
validación. Las cifras nuevas que usa vienen de PRs abiertos (210, 211, 213, 205, 207); hasta que se unan, esta revisión depende de ellos.
Fecha: 2026-12-11
Familia / módulo: research (FACTORES y resultados)
Procedencia: rama `claude/conclusiones-revisadas-20261211` desde la cabeza del PR 209 (`35eb38933`). Va después del PR 209 en el orden de
merge (`docs/research/ORDEN_MERGE_20261211.md`), y conviene después del 210, que trae el banco que la sostiene.

## La pregunta
Con lo que salió hoy, ¿qué conclusiones previas quedan refutadas o se apoyaban en supuestos que ya no se sostienen? En particular: «no hay
efecto» concluido con una cadena que no tenía potencia para verlo.

Lo nuevo de hoy que se usa:
- **Banco plantado (PR 210, `docs/research/BANCO_PLANTADO_RESULTADOS_20261211.md`).** La cadena estándar detecta una ventaja plantada de
  0,10 R por operación el 16 % de las veces. Por tamaño de la celda: con 60 a 400 operaciones, potencia ≈ 0; con más de 1.000, 0,54. La
  puerta «MDE80 ≤ 0,1 R» rechaza el 70 al 93 % de las celdas plantadas aun con 0,25 R. Una prima mensual prespecificada sola tiene 0,34
  de potencia a Sharpe 0,5; buscar entre 8 primas y replicar, 0,03.
- **Mapa de potencia de la ronda 2 (PR 211, `docs/research/generador_ronda2_20261211/RESULTADO_MAPA.md`).** N efectivo 1,28 para los 5
  índices de EE. UU.; pasar un mecanismo de ES a EMD o RTY es casi el mismo dato. Con 1 evento por mes, 0,10 desvíos tiene potencia 0,25.
- **Control de Nullius (PR 213).** No se adopta: sube los falsos en el nulo realista a 0,060. No hay nada en la base que lo proponga.
- **Subastas del Tesoro, COT financieros y volumen anormal (PR 211 y PR 205).** Las subastas se explican por el fin de mes (artefacto de
  calendario, bien en NO_REPETIR); el volumen da NO_GANA con IC bajo la utilidad (bien descartado); el COT financiero se dejó por falta de
  hipótesis previa, no por refutación (su entrada nueva está en EN_SEGUIMIENTO, coherente).
- **Transferencia entre clases, 0 de 7 (PR 205, `docs/research/transferencia_generador_20261211/TASA_BASE_TRANSFERENCIA.md`).**
- **Estrategia ES/oro sin ajuste de roll fuera del pozo 2027 (PR 207, `docs/forward/REGENERACION_MOTOR_20270101.md`).** Ninguna
  conclusión de la base la cita; no hay nada que marcar.

Se leyeron las 117 entradas vigentes de FACTORES en NO_REPETIR o SIN_FACTOR, las PISTA_VIVA y EN_SEGUIMIENTO que proponen transferir, y
los documentos rectores que resumen el estado (`docs/CURRENT.md`, `docs/PRODUCT.md`, `docs/cartera/*`).

## Resumen priorizado
| Prioridad | Qué | Qué se hizo |
|---|---|---|
| 1 | Todo NO_CONCLUYENTE o «0 nominadas» de la cadena estándar en celdas de menos de ≈ 600 operaciones en REP es casi ciego: no es evidencia de ausencia | Regla de lectura abajo; la puerta MDE es decisión de Nico (PR 210, decisión 1) y no se tocó |
| 2 | `F-GEX-DIA-TENDENCIA` estaba en NO_REPETIR sin estar refutado | Entrada nueva `F-GEX-DIA-TENDENCIA-REV` en PISTA_VIVA, con aviso en su RESULTADO |
| 3 | Dos pistas vivas proponían transferencias que el libro ya había medido o que el mapa da como casi el mismo dato | `F-ATH-DONCHIAN-ORO-ACIERTO-REV` y `F-ATH-IBS-NQ-REPLICA-REV`: mismo estado, siguiente paso corregido |
| 4 | Cuatro NO_REPETIR sin señal y sin potencia: se miró, no se refutó | Entradas nuevas en SIN_FACTOR, con aviso en cada RESULTADO |
| 5 | Descartes de buscadores y selectores: siguen en pie, pero dicen que el procedimiento falla, no que el mecanismo no exista | Sin cambio; nota de lectura abajo |
| 6 | La tasa 0 de 7 entre clases suma pruebas de potencia baja | Sin cambio; nota de lectura abajo |

### 1. Regla de lectura para NO_CONCLUYENTE (afecta a todo el libro)
La cadena estándar sólo puede confirmar celdas con más de ≈ 600 operaciones en REP. Un «0 de N nominadas» o un NO_CONCLUYENTE con MDE80
mayor a 0,10 R dice que la prueba no podía ver efectos de 0,10 R, no que no existan. Hasta que Nico decida la puerta MDE:
- No citar esos resultados como «no hay edge», «no filtra» o «no transfiere».
- Lo que sí descarta con fuerza: un efecto con IC entero bajo la utilidad, un neto negativo con potencia (la fricción se lo come), un
  artefacto (K48, roll sin ajustar, hora mal puesta) o una réplica que se da vuelta.
- «0 edges promovidos» (`docs/CURRENT.md`, `docs/PRODUCT.md`) sigue siendo un hecho; lo que el banco agrega es que en parte lo explica
  la puerta, no sólo el mercado.

### 2. GEX y días de tendencia: de NO_REPETIR a PISTA_VIVA
`F-GEX-DIA-TENDENCIA` (2026-11-18) dice en su propio texto que «no pasa BH sobre 21 por potencia». Además pasó LORD en la confirmación
única (p 0,0102 contra 0,0109) y cayó por la estabilidad por años (8 de 15). Tiene el mismo signo en 4 de 4 índices y dosis-respuesta en
DESC y REP. Por la definición del libro (NO_REPETIR = refutado con potencia o explicado por un artefacto) es una pista, no un descarte.
La entrada nueva mantiene lo que no hay que hacer: no re-probarlo sobre la canasta T+Franklin+SOM ni con datos ya usados.

### 3. Pistas vivas con un siguiente paso que choca con el libro
- `F-ATH-DONCHIAN-ORO-ACIERTO` proponía transferir a SI, HG y CL. `F-DONCH-SOLO-ORO`, del mismo día, ya midió 26 de 26 futuros fuera del
  oro sin efecto, y el mapa da que SI suma 0,06 de N efectivo al oro. Queda forward y paridad con el CFD, sin transferencia.
- `F-ATH-IBS-NQ-REPLICA` proponía transferir a ES, YM y RTY. Con N efectivo 1,28 eso es robustez, no réplica, y IBS-ES e IBS10-ES ya no
  replicaron en REP (`F-ATH-LOTE2-REFUTADAS`). Queda forward y pata de Carril 2.

### 4. NO_REPETIR que pasan a SIN_FACTOR (se miró sin potencia)
| Entrada vieja | Por qué no estaba refutada | Entrada nueva |
|---|---|---|
| `F-HFT-CONTEXTO-CLUSTERS-GRANDES` | 0 de 3 con MDE 0,11–0,16 y 0 eventos en las otras dos variables | `F-HFT-CONTEXTO-CLUSTERS-GRANDES-REV` |
| `F-ESTADO-APERTURA-20S-NO-FILTRA` | 0 de 24 con MDE 0,16–0,47 R/op; sólo la mejor celda se dio vuelta en REP (esa sí queda descartada) | `F-ESTADO-APERTURA-20S-NO-FILTRA-REV` |
| `F-FILTROS-CONTEXTO-SIN-FILTRO` | «planos» con MDE 0,24 (T) y 0,13 (RQ5); R y Z-banda ya decían «no concluye» | `F-FILTROS-CONTEXTO-SIN-FILTRO-REV` |
| `F-MOTOR-ESTADOS-DOS-DIAS-SIN-NOMINADOS` | z máx 1,67 en DESC, REP sin leer, dirección a favor del mecanismo | `F-MOTOR-ESTADOS-DOS-DIAS-SIN-NOMINADOS-REV` |
SIN_FACTOR no empuja a reabrirlas; sólo deja de decir que están refutadas. Lo que cada una dice que no hay que repetir sigue igual.

### 5. Buscadores y selectores: siguen en pie, leídos como lo que son
`F-SELECCION-EN-GRILLAS-GRANDES`, `F-MOTOR-MINI-BUILDER-INTRADIA-REFUTA`, `F-MOTOR-MINI-BUILDER-NO-TRANSFIERE`,
`F-MOTOR-MINI-BUILDER-MEJORAS-DESC`, `F-PROCESO-GENERADOR-V3-SIN-VENTAJA`, `F-CATALOGO-MECANISMOS-V5-D1-SIN-COMBINACION`,
`F-METODO-HOBBIECODE-*`, `F-MOTOR-BUILDER-REP-FX`, `F-MOTOR-SWING-PROP`, `F-FABRICA-PRIMAS-PROP-V3`. El banco los refuerza: buscar y
después replicar tiene potencia ≈ 0,03 aun con primas reales. Lo que no dicen es que los mecanismos que esos buscadores mezclaban no
existan; varios ya tienen su camino propio con hipótesis previa (IBS, PRE_FOMC, fin de mes de Tesoros, C2_VZ).

### 6. La tasa de transferencia «0 de 7 entre clases»
Es un conteo de resultados previos, y varios de esos «no» tenían poca potencia (`F-CARRIL2-ETF-NO-TRANSFIERE-DESDE-2009`: sectores
Sharpe 0,39, t 1,75, NO_CONFIRMA; `F-MOTOR-MINI-BUILDER-NO-TRANSFIERE`: es un procedimiento, no un mecanismo). La decisión que sacó el PR
205 (pre-registrar cada mecanismo con su canasta de la misma clase desde el primer día) no depende de la tasa y sigue en pie. Lo que no se
puede leer es «los mecanismos no viajan entre clases» como un hecho medido.

## Lo que sigue en pie (sin marca)
El resto de las 117: negativos con potencia (IC entero bajo cero o bajo la utilidad), fricción que se come un bruto real, artefactos
(K48, roll de Yahoo, hora mal puesta), réplicas que se dan vuelta y selección en grillas. Casos revisados que se dejan como están porque su
texto ya dice lo que no concluye: `F-SQX-CATALOGO-NO` (COT y reversión «sin potencia, no refutadas»), `F-TIER1A-RESCATE-A5` (1B «no
refutada»), `F-IBS-ORO-EURO-B` (oro «no muerto»), `F-DONCH-SOLO-ORO` (ETH con MDE 0,56), `F-REELS-20261116-NO` (VIERNES_LUNES con MDE
0,4–1,0; DOS_VELAS negativa en 2012–19 en los tres índices), `F-ASIA-NQ-NOCHE-MOVIDA` (la regla pierde en todos los estados; la noche
previa como variable quedó NO_CONFIRMADA por estabilidad, sin entrada propia).

## Cómo se marcó
Sin borrar ni editar líneas viejas: cada corrección es una entrada nueva en `docs/research/FACTORES.jsonl` con `reemplaza`, como manda
`edgelab/research/factores.py`, y cada RESULTADO afectado recibe un aviso insertado debajo de su `Estado:`, como los avisos del grafo de
integridad. Las entradas viejas siguen en el libro y la vista generada muestra las nuevas.

## MEDIDO / NO MEDIDO
MEDIDO: nada nuevo; es lectura de resultados existentes contra el banco y el mapa de hoy. NO MEDIDO: la potencia real de cada campaña
vieja (se usa el MDE que cada una reportó y la curva del banco por tamaño de celda); entradas de PRs abiertos que no están en la base.

Aporte al referente: separa lo refutado de lo no medido en el libro de factores, para que el generador no deje de lado pistas por
pruebas que no podían verlas ni reabra lo que sí está muerto.
