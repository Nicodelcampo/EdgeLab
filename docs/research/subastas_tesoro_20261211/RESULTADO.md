# SUBASTAS-TESORO, resultado en DESC (2026-12-11)

Pre-registro: `PREREGISTRO.md` (commit 50b166ea4, contado en `TRIAL_REGISTRY_GLOBAL.jsonl`: 2 pruebas).
Corrida: Kaggle `nicolasbuttaro/edgelab-subastas-tesoro-20261211` v1, script generado por `tools/kaggle_subastas_tesoro_20261211.py`
en 67ca4c9ed (md5 1de133d9d5262d17e1b64a0e49a6909b). El calendario lo bajó la propia corrida de la API del Tesoro y el script exigió el
mismo sha256 que el CSV commiteado (el `assert` pasó). Desvío del pre-registro: el notebook corrió con internet (decía «sin
internet») sólo para bajar ese calendario; las fechas son las mismas, byte a byte. Sólo meses DESC: 2.160 días, 109 meses, 2011-01-25 a 2026-07-31
(los futuros de tasas del dataset empiezan a fines de 2010). Números crudos en `RESULTADO.json`.

## Pregunta 1, ¿gana? (LECTURA-A1)

Serie neta mensual de la canasta ZN+ZB en desvíos (r / vol20 previa), costo base.

| Variante | Neto por mes | t | p bootstrap | BH q 0,10 | Costo adverso | MDE80 | Sharpe anual (IC 90 % aprox.) | Lectura |
|---|---|---|---|---|---|---|---|---|
| V1 (corto antes, largo después) | +0,37 | 1,09 | 0,136 | no | +0,08 | 0,85 | 0,36 (−0,19 a 0,91) | NO_CONCLUYENTE |
| V2 (sólo corto antes) | +0,04 | 0,17 | 0,427 | no | −0,14 | 0,60 | 0,06 (−0,49 a 0,60) | NO_CONCLUYENTE |

Ninguna pasa BH. NO_GANA exige que el extremo superior del IC 90 % del Sharpe anual quede debajo de 0,30; ambos superiores están muy
arriba, así que no hay potencia para descartar. El IC es la aproximación normal del Sharpe con 109 meses, no el bootstrap estacionario
de bloque 3 que pide la enmienda (la corrida no devolvió la serie mensual); el veredicto no cambia, el margen es de más de 0,3.
ZN y ZB dan casi lo mismo (+0,37 y +0,37 en V1), así que no es un mercado solo.

## Pregunta 2, ¿de dónde? (no mata)

| Variante | Placebo de momento ±10 hábiles | Dirección al azar (500, por tramo) | Corto siempre, misma fracción | Sin los 3 últimos hábiles del mes |
|---|---|---|---|---|
| V1 | −0,42 / −0,11 | media −0,18, p 0,048 | −0,16 | +0,12 |
| V2 | −0,21 / −0,10 | media −0,09, p 0,26 | −0,07 | +0,06 |

- V1 le gana a la dirección al azar (p 0,048) y a los dos corrimientos del calendario: el momento y el lado importan. Lo clasifico
  ACIERTO, débil, porque el placebo de momento son dos corrimientos y no da p.
- **Dos tercios de V1 vienen del fin de mes.** Sin los 3 últimos hábiles del mes, V1 cae de +0,37 a +0,12. Las subastas de 2, 5 y 7
  años caen la última semana del mes, así que la pata larga posterior a la subasta se superpone con la compra de fin de mes de Tesoros,
  que ya es `PISTA_VIVA` (F-FIN-DE-MES-TESOROS-TRES-SENALES, F-TESOROS-FIN-DE-MES-PREMUESTRA) y ya tiene forward propio.
- V2 no se distingue de la dirección al azar (p 0,26) y con costo adverso pierde.

Curva de evento (descriptiva, 321 subastas con los 13 días en DESC, desvíos diarios, día −6 a +6): en ZN y ZB los días −2 y −1 son los
más negativos (ZN −0,12 y −0,08; ZB −0,14 y −0,11), el día de la subasta queda en cero y el +1 sube (+0,04). Tiene el signo de Lou, Yan
y Zhang (2013), pero chico: unos 0,2 desvíos en el ciclo, y la vuelta posterior no se sostiene después del día +1.

## Nota de costos (encontrada después de correr)

El pre-registro fijó costos propios (base: medio tick + 2,5 USD por pata; adverso: 1,5 ticks + 2,5 USD), más livianos que los
canónicos de `edgelab/costos.py`. Con los canónicos (spreads de ZN y ZB todavía ESTIMADOS, K33) la fricción ida y vuelta es 3,17 ticks
en ZN y 3,09 en ZB, unos 0,025 puntos por pata en ZN: equivale a nuestro escenario adverso. Con costo canónico base, V1 queda cerca de
+0,08 desvíos por mes, no +0,37. El veredicto no cambia (NO_CONCLUYENTE), pero el forward de V1 se mide con costo canónico, y la parte
fuera de fin de mes (+0,12 con costo liviano) probablemente no paga el canónico. Los lotes siguientes usan `edgelab/costos.py`.

## Decisión (tabla `decidir` de LECTURA-A1)

- V1: NO_CONCLUYENTE con prior económico + ACIERTO → `FORWARD_REGLA`. Recomendación al hilo del forward: seguir la regla V1 congelada
  y leer aparte su parte fuera de fin de mes (+0,12 en DESC), porque la parte de fin de mes ya está en el forward de Tesoros y contarla
  dos veces sería multiplicidad escondida.
- V2: NO_CONCLUYENTE, estimación cercana a cero y negativa con costo adverso. No se sigue; queda registrada con su MDE (0,60 por mes).
- Pre-muestra: el pre-registro nombraba 2002–2007, pero 2006–2007 ya están dentro de A5. Lo limpio es sólo 2002–2005 (unos 42 meses con
  IEF/TLT diarios), con MDE mayor que el de DESC. No vale la pena para V1 sola.
- No se mira REP ni HOLDOUT de esta familia: nada pasó Pregunta 1.

## Qué aprende el generador

El mapa de potencia predijo bien: con unos 6 cambios por mes y 109 meses, el MDE80 quedó en 0,85 desvíos por mes, y un efecto
económico real del tamaño publicado (≈0,2 desvíos por ciclo) no alcanza a verse en DESC solo. Para eventos de calendario de tasas, la
palanca es sumar mercados con el mismo mecanismo (ZT, ZF, y bonos de otros países con sus propias subastas) en una canasta
pre-especificada, no más ventanas sobre ZN/ZB.

## Revisión de la decisión (2026-12-11, después de la medición independiente del PR 205)

La misma idea se midió dos veces el mismo día: esta familia (`SUBASTAS_TESORO`, 2 pruebas) y `SUBASTA_TESORO` del hilo de
transferencia (rama `claude/generador-transferencia-20261211`, 2 pruebas, ventanas de 24 h a las 13:00, costos canónicos). Son
**4 pruebas para una sola idea**: cualquier lectura futura del ciclo de subastas aplica BH sobre las 4.

Lo que agrega esa medición: con costos canónicos la venta previa pierde (−6,7 pb, t −2,50) y la compra posterior queda en +1,0 pb
neto, pero fuera de fin de mes pierde (ZN −2,6 pb, ZB −0,7 pb). Coincide con lo de acá: con costo canónico (≈ nuestro adverso) V1
queda en +0,08 desvíos/mes, y la parte fuera de fin de mes (+0,12 con costo liviano) no paga el canónico.

Releída con LECTURA-A1:
- Pregunta 1: sigue NO_CONCLUYENTE (con +0,08 y sd 3,56 el Sharpe anual es ≈ 0,08; el IC 90 % sigue pasando 0,30 por arriba).
- Pregunta 2: lo que le gana a los placebos de momento y de dirección es el fin de mes; lo propio de la subasta, separado del fin
  de mes, no le gana a nada con costo canónico. Para el mecanismo de subastas la fuente es **EXPOSICION** (de fin de mes), no ACIERTO.
- Tabla `decidir`: NO_CONCLUYENTE con prior + EXPOSICION → `FORWARD_LO_MAS_SIMPLE`. Lo más simple es la compra de Tesoros de fin
  de mes, que **ya está en forward** con su familia. Así que V1 **no pasa a forward como regla propia**: queda subsumida, y seguirla
  aparte sería contar el fin de mes dos veces.
Frecuencia: V1 6,37 cambios de posición/mes (11,7 días con posición por mes), +0,370 desvíos/mes, t mensual 1,09, 56 % de meses positivos, 109 meses; V2 4,23 cambios/mes, +0,041 desvíos/mes, t mensual 0,17, 52 % de meses positivos. Unidad: desvíos del retorno diario, no R (cartera de futuros, sin stop).

Lectura en dos preguntas: V1 = NO_CONCLUYENTE + EXPOSICION (fin de mes) + prior económico → FORWARD_LO_MAS_SIMPLE, subsumida en el forward de fin de mes que ya existe; V2 = NO_CONCLUYENTE con estimación cercana a cero → no se sigue.

- V2 sigue descartada. F-SUBASTAS-TESORO-CICLO pasa a `NO_REPETIR` en FACTORES (igual que F-SUBASTA-TESORO-24H del PR 205).
