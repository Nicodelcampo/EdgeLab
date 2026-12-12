# Generador de EdgeLab, segunda ronda: qué cambia y en qué orden (2026-12-11)

Estado: PROPUESTA APLICADA EN RAMA `claude/generador-ronda2-20261211` (PR borrador hacia `foundation/f0b-compatibility-probe`).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Ninguna corrida de esta ronda mira
resultados de estrategias: son calibraciones del proceso (no cuentan en el registro global, como el banco plantado del PR 210).
Sólo meses DESC de A5; nada desde la sesión 2026-10-01; REP intacta.

## El diagnóstico en una línea

El generador no falla por falta de ideas: falla porque (1) gasta pruebas en fuentes con tasa base baja, (2) prueba con potencia
insuficiente y lo descubre después, y (3) las ideas con mejor prior ya usaron sus datos limpios y esperan el forward.

Evidencia: 0 promovidos en ≈ 539 M pruebas registradas; la cadena estándar confirma una ventaja de 0,10 R con potencia 0,16 (PR 210);
las hipótesis con mecanismo económico siguen vivas 0,40 contra 0,15 de las reglas técnicas (`TASA_BASE_V2.md`); transferir a la misma
clase sobrevive 5/12 y a otra clase 0/6 (PR 205).

## Acciones, por beneficio esperado sobre esfuerzo y cómputo

| # | Acción | Estado | Beneficio | Costo |
|---|---|---|---|---|
| 1 | Asignador de presupuesto: π (tasa base por tipo u origen) × β (potencia medida antes) → CORRER / VALOR_ESPERADO / BAJA_PRIOR / COSTO_ALTO, FDR de una confirmación | hecho: `edgelab/generador_prior/presupuesto.py` + tests | alto: no gasta REP en confirmaciones que no pueden ganar; lo sin potencia va a la cartera de ventajas débiles en vez de descartarse | nulo en cómputo |
| 2 | Tasa base v2 por tipo de hipótesis; descarta la «tasa de observaciones de Nico» (artefacto de regex) | hecho: `TASA_BASE_V2.md`, `tools/tasa_base_v2.py` | alto: corrige el reparto del presupuesto | nulo |
| 3 | Mapa de potencia y N efectivo por clase con los 14 futuros (sólo DESC) | corriendo en Kaggle (`edgelab-mapa-potencia-20261211`) | alto: dice qué canasta y qué frecuencia pueden confirmar algo | 1 corrida |
| 4 | Estadístico de la pregunta 1 elegido antes de la REP por la forma de los pagos (media recortada contra control recortado si hay colas o días de noticia); concentración publicada en la pregunta 2 | hecho: `concentracion.py`, `EVALUADOR_NULLIUS.md` | medio: +7 a +13 puntos de potencia con colas, mismo falso | nulo |
| 5 | Puerta MDE80 de la cadena de tablas → potencia antes de gastar la REP | decidido (abajo) | alto: potencia 0,16 → 0,38 a 0,10 R en la cadena | nulo |
| 6 | Primas en canastas de 2+ prespecificadas | decidido (abajo) | medio: detección 0,34 → 0,59 a Sharpe 0,5 | nulo |
| 7 | Metamodelo como orden de congelamiento | decidido con condición (abajo) | medio: +0,04 a 0,07 de AUC fuera de familia | reentrenar sin fricción |
| 8 | Motor de hipótesis: mecanismo económico vivo × dominio no usado (mercado de la misma clase, pre-muestra, frecuencia mayor), pasado por el asignador | especificado (abajo) | alto | bajo |
| 9 | Potencia planeada al nivel LORD++ real; presupuesto de falsos entre familias | lo primero hecho; lo segundo, borrador de enmienda (abajo) | medio | bajo |

## Decisiones (tomadas según el referente, con lo que las cambiaría)

**Puerta MDE80 ≤ 0,1 R.** La enmienda LECTURA-A1, firmada el 2026-12-08, ya define la pregunta 1: `GANA` = pasa BH sobre la familia;
el MDE se publica y sólo separa `NO_GANA` de `NO_CONCLUYENTE`. La puerta de `analizar_tabla.confirmar` es anterior y frena después
de ver un resultado significativo, que es justo cuando no sirve: el banco mide que corta la potencia de 0,38 a 0,16 y el falso del
mundo realista sólo baja de 0,015 a 0. Decisión: las campañas nuevas leen con LECTURA-A1 y ponen la potencia ANTES de gastar la REP
(asignador: con β < 0,5 la clasifica `VALOR_ESPERADO`, no la descarta). Las campañas ya pre-registradas se leen con su regla declarada (LECTURA-A1 no reabre veredictos).
Aplicado como enmienda MDE-A1 (aprobada por Nico el 2026-12-12, `docs/incidents/AMENDMENT_MDE-A1_2026-12-12.md`). Cambiaría si el banco con REP real (2/7) mide un falso por familia > 0,05 en el mundo realista sin la puerta.

**Metamodelo.** Sólo ordena qué k candidatas se congelan; k y el conteo no cambian, y se entrenó sólo con el banco (DESC). Pero pesa
`fric_r` con signo positivo, que el propio PR 210 marca como artefacto del mundo realista. Decisión: se adopta como orden en
exploraciones nuevas cuando se reentrene sin `fric_r` y mantenga ≥ 0,02 de AUC fuera de familia sobre ordenar por t; se declara en
el pre-registro con el hash de los coeficientes. Hasta entonces, t. El reentreno corresponde al hilo del banco (lee las tablas; esta
tarea no las lee porque contienen filas fuera de DESC). Cambiaría si sin `fric_r` la ganancia cae por debajo de 0,02.

**Canastas de primas.** Con sólo DESC, una prima suelta no llega a 0,5 de detección a Sharpe 0,5 (0,34); una canasta de 2
prespecificada sí (0,59), con el mismo falso (0,050). Decisión: toda familia de primas se pre-registra como canasta de 2 o más,
de la misma fuente de mecanismo, con signo declarado; nunca elegir miembros con los datos. Cambiaría si los miembros resultan muy
correlacionados (N efectivo < 1,3): entonces la canasta no suma potencia y hay que sumar historia o frecuencia.

**Transferencia, siguiente paso.** Misma clase 5/12, otra clase 0/6 → el asignador pone otra clase en `BAJA_PRIOR` y la misma clase
corre. La composición de la canasta sale del mapa (acción 3): se suma un mercado sólo si agrega N efectivo. Como no quedan
transferencias limpias del libro actual, el insumo pasa a ser el motor de hipótesis (acción 8). Ver sección del mapa.

**Nullius.** Las 7 que pasaron ya están en el registro (`F-CONNORS-INDICES-SQX`, RQ5, `orb_5min`, sweep): no se prueban de nuevo en
datos ya mirados. La reversión corta diaria en índices va al forward como una hipótesis de familia con canasta. Lo que sí se suma es
al evaluador (acción 4). Detalle en `EVALUADOR_NULLIUS.md`.

## Motor de hipótesis (acción 8)

Combina lo que ya existe en vez de buscar a ciegas:
- **Mecanismos**: filas de `FACTORES.jsonl` en PISTA_VIVA o EN_SEGUIMIENTO de tipo económico o mixto (≈ 70 filas hoy); el
  catálogo de mecanismos v5; los papers del cortex (SSRN); fuentes externas (literatura, terceros como Nullius) con su tasa propia.
- **Dominios**: mercados de la misma clase donde el mecanismo no se miró; pre-muestra (2002–2007) donde haya datos; la misma
  idea a frecuencia mayor si conserva el mecanismo; datos nuevos del frente de fuentes crudas.
- **Filtro**: `no_repetir.json`, registro global (familia ya cobrada), y contaminación (si el mecanismo ya leyó holdout en ese
  dominio, sólo forward).
- **Reparto**: cada combinación pasa por el asignador con β del mapa o del banco; corre sólo `CORRER`, en orden de valor, hasta el
  presupuesto k declarado. Cada una cuenta en el registro antes de correr y se pre-registra con canasta de la misma clase.

Coordinación: la tarea de transferencia (PR 205) ya pre-registra cada mecanismo nuevo con canasta de la misma clase; el motor le pasa la
cola ordenada y no corre lotes propios del mismo mecanismo.

## Contabilidad global (acción 9)

Ya existe LORD++ por familia (`edgelab/funnel/libro_lord.py`, `LIBRO_LORD.json`): cada réplica u holdout de una familia gasta un paso
de su libro. Dos huecos:

1. **La potencia se planea a 0,05 y se confirma al nivel LORD++.** El banco y el mapa miden a 0,05; las aperturas de 2026 se
   decidieron a 0,004–0,011. Una potencia de 0,80 a 0,05 es 0,43 a 0,004. El asignador ya traslada la potencia al nivel real
   (`potencia_a_alfa`) y la clasificación por potencia (`VALOR_ESPERADO`) se aplica ahí. Hecho en esta rama.
2. **No hay presupuesto entre familias.** Cada familia empieza su propio LORD++ con α 0,05: con cientos de familias, alguna
   confirmación es esperable por azar. Cerrar eso cambia cómo se lee un veredicto, así que es una enmienda y necesita la firma de
   Nico: borrador en `ENMIENDA_MULTIPLICIDAD_GLOBAL_BORRADOR.md`. Nada de esta ronda depende de que se firme.

## Mapa de potencia (acción 3), resultado

Detalle en `RESULTADO_MAPA.md`. Lo que cambia en las decisiones:
- **La palanca es la frecuencia.** 1 evento/mes con efecto 0,10 desvíos: potencia 0,25 en un mercado; 4/mes: 0,65; 20/mes: 0,99.
- **Las canastas de Equity_US (N efectivo 1,28) y Rates (1,07) casi no suman potencia;** Metals (1,90) y Energy (1,96) sí.
- **Juntar clases diluye** cuando el mecanismo vive en una sola: Equity 0,26 → 0,15 en la canasta de 14.
- **Transferencia, siguiente paso (decidido):** (a) sólo dentro de la clase; (b) una transferencia dentro de Equity_US o Rates cuenta
  como robustez, no como réplica, porque es casi el mismo dato; (c) el motor de hipótesis prioriza mecanismos de 4 o más eventos por
  mes, o los de baja frecuencia en Metals/Energy; (d) los de ≤ 1 evento/mes no gastan REP: forward con e-proceso o pre-muestra.

## Lotes de mecanismos nuevos (2026-12-11), resultado y lo que cambió en el motor

| Lote | Lectura | Qué aprendió el motor |
|---|---|---|
| Subastas del Tesoro (ZN/ZB) | sin forward propio (ver `docs/research/subastas_tesoro_20261211/`) | — |
| COT liquidez, 14 futuros | V1 FORWARD_LO_MAS_SIMPLE, V2 DESCARTAR | datos con rezago de publicación necesitan un prior de que el efecto dura más que el rezago; señales semanales piden 10 o más mercados |
| Volumen anormal y reversión, 9 futuros | NO_GANA en las dos canastas, DESCARTAR | **puerta de costo**: el bruto esperado por evento tiene que llegar al doble del costo ida y vuelta |
| Anuncios macro (CPI, PPI, empleo), ES y RTY, 2026-12-12 | NO_GANA (Sharpe −0,16, IC90 hasta 0,26), DESCARTAR, NO_REPETIR | el bruto publicado (0,10 por evento, muestra pre-2009) se midió en 0 y el costo en ES salió 0,053 contra 0,032 declarado: la puerta tiene que usar el efecto encogido (aviso del PR 217) y el costo con el desvío medido, y contar eventos con el lector calibrado |

**Puerta de costo (`COSTO_ALTO`), hecha en esta rama.** La candidata declara su bruto esperado por evento (del paper o de una
medición previa, en desvíos del horizonte) y el costo por evento sale de `edgelab/costos.py` (`costo_evento_desvios`, que respeta K33:
un spread estimado sólo vale dentro de un pre-registro que lo declare). Si el bruto no llega a `MULT_COSTO` = 2 veces el costo, el
asignador no gasta la prueba y pide alargar la tenencia o abaratar la ejecución primero. Se aplica antes que la puerta de potencia,
porque es más barata y no necesita el mapa. Con esta puerta, la canasta de tasas del lote de volumen no se habría corrido.

**Quinto lote, carry por saltos de roll (14 futuros, mensual).** Pre-registrado en `docs/research/carry_futuros_20261212/`; con el
efecto publicado pasa la puerta (β 0,58, FDR 0,44, costo ≈ 0,02 por mes contra bruto ≈ 0,35); con el efecto encogido quedaría en
VALOR_ESPERADO. Es de baja rotación, así que el costo no lo mata como a los dos lotes anteriores.
Resultado (2026-12-12, `carry_futuros_20261212/RESULTADO.md`): **NO_GANA** (−0,19 desvíos/mes, Sharpe −0,27, IC 90 −0,71 a 0,18). El
bruto medido fue 0,052 por mercado y mes contra 0,041 de costo, no los 0,35 esperados: el salto del empalme de M1 mide mal el carry.
Lección para la puerta de costo: el bruto esperado que se declara tiene que salir de la señal construida con nuestro dato (un año de
desarrollo alcanza), no del paper; con el bruto del paper la puerta dejó pasar una candidata que con el bruto propio no pasaba. Hecho en esta rama: `Candidata.bruto_calibracion`
(`presupuesto.bruto_puerta`) toma el menor entre el bruto declarado y el medido con nuestro dato en meses de calibración que el
pre-registro saca de la muestra de prueba y cuenta en sus k pruebas; sólo endurece la puerta.

**Sexto lote, ideas baratas T1/T2 sobre 14 futuros (DESC).** Resultado (2026-12-12, `ideas_baratas_20261212/RESULTADO_LOTE6_DESC.md`):
1 GANA de 32 celdas (IBS__ES), 25 NO_CONCLUYENTE y 6 NO_GANA; media igual peso −0,058 R/op. Lo que gana es la transferencia de una regla ya
replicada (IBS de NQ), no una idea nueva; las reversiones de shock en metales y energía pierden con t < −2. Lección para el generador: el
prior que más pagó fue «regla ya replicada en un mercado, llevada a su clase», y el que menos, «reversión que funciona en índices, llevada a
commodities». El banco de ideas baratas debería ordenar por esa distancia al antecedente antes de gastar pruebas.

**Séptimo lote, REP de las mismas 32 celdas (lectura única).** Resultado (2026-12-12, `ideas_baratas_20261212/RESULTADO_LOTE7_REP.md`):
1 GANA (TEMPORADA_RESULTADOS__RTY), 25 NO_CONCLUYENTE, 4 NO_GANA; 18 de 30 celdas conservan el signo y 10 de las 15 positivas en DESC
siguen positivas. IBS replica en signo en los cuatro índices. La cartera débil con DESC+REP queda en 3 celdas (IBS__ES, IBS__RTY y un
peso mínimo en la temporada de resultados de RTY); la refutación por placebo tumba al lote B de commodities. Confirma la lección del lote 6:
lo que sobrevive es lo que tenía antecedente replicado. Para el generador, el embudo de ideas baratas costó 0 pruebas nuevas en REP y dejó
una cartera operable en el forward; falta el lector de operaciones del forward por celda para congelarla.
