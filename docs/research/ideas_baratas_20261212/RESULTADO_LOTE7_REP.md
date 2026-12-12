# Lote 7 de la ronda 2: lectura REP única de las ideas baratas T1/T2 y cartera débil con DESC+REP (2026-12-12)

Estado: RESULTADO REP (EF3), lectura única. No agrega pruebas: las celdas ya están contadas en IDEAS_BARATAS_T1 e IDEAS_BARATAS_T2.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Plan: `LOTE7_REP.md`. DESC: `RESULTADO_LOTE6_DESC.md`. Script: `tools/kaggle_ideas_baratas_desc_20261212.py --bloque REP`.

## REP, celda por celda

Celdas medidas: 32 (30 con 10 operaciones o más). Lecturas: GANA 1, NO_CONCLUYENTE 25, NO_GANA 4, sin eventos 2. BH q 0,10 (descriptiva): ninguna.
Media igual peso de R neto por operación: +0,014 (IC 95 % -0,130 a +0,158).

| celda | ops | ops/mes | bruto R | fricción R | neto R/op | R/mes | t | IC90 Sharpe | lectura | placebo momento (media, p) | exceso |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ESTIRADO_REV__GC | 30 | 0.81 | +0,299 | +0,027 | +0,272 | +0,220 | 1.01 | -0,14 a +1,36 | NO_CONCLUYENTE | -0,027, 0.17 | — |
| EXTREMO10_TEND__GC | 48 | 1.30 | +0,243 | +0,030 | +0,213 | +0,276 | 0.94 | -0,22 a +1,25 | NO_CONCLUYENTE | +0,011, 0.20 | — |
| IBS__EMD | 73 | 1.74 | +0,084 | +0,019 | +0,065 | +0,113 | 0.48 | -0,44 a +1,39 | NO_CONCLUYENTE | — | — |
| IBS__ES | 57 | 1.36 | +0,144 | +0,028 | +0,116 | +0,157 | 0.71 | -0,39 a +1,67 | NO_CONCLUYENTE | — | — |
| IBS__RTY | 35 | 1.84 | +0,141 | +0,012 | +0,129 | +0,237 | 0.68 | -0,53 a +2,63 | NO_CONCLUYENTE | — | — |
| IBS__YM | 61 | 1.45 | +0,080 | +0,018 | +0,062 | +0,090 | 0.42 | -0,46 a +1,32 | NO_CONCLUYENTE | — | — |
| ROLO_INDICES__CL | 29 | 0.78 | -0,165 | +0,019 | -0,184 | -0,144 | -0.59 | -1,54 a +0,51 | NO_CONCLUYENTE | — | -0,088 |
| ROLO_INDICES__GC | 12 | 0.32 | +0,214 | +0,030 | +0,184 | +0,060 | 0.43 | -0,89 a +0,83 | NO_CONCLUYENTE | — | +0,340 |
| ROLO_INDICES__HG | 15 | 0.50 | -0,010 | +0,037 | -0,046 | -0,023 | -0.22 | -1,14 a +0,97 | NO_CONCLUYENTE | — | +0,246 |
| ROLO_INDICES__NG | 34 | 0.92 | +0,115 | +0,034 | +0,081 | +0,075 | 0.39 | -0,69 a +1,25 | NO_CONCLUYENTE | — | -0,133 |
| ROLO_INDICES__SI | 18 | 0.49 | -0,185 | +0,040 | -0,225 | -0,110 | -0.53 | -1,60 a +0,47 | NO_CONCLUYENTE | — | +0,186 |
| SHOCK_REV__CL | 12 | 0.32 | -0,234 | +0,021 | -0,255 | -0,083 | -0.62 | -1,55 a +0,59 | NO_CONCLUYENTE | +0,001, 0.74 | — |
| SHOCK_REV__GC | 23 | 0.62 | -0,313 | +0,029 | -0,342 | -0,212 | -0.83 | -1,39 a +0,34 | NO_CONCLUYENTE | +0,024, 0.86 | — |
| SHOCK_REV__SI | 21 | 0.57 | -0,838 | +0,039 | -0,877 | -0,498 | -2.01 | -1,72 a -0,51 | NO_GANA | -0,003, 0.99 | — |
| TEMPORADA_RESULTADOS__ES | 75 | 1.79 | +0,340 | +0,032 | +0,308 | +0,550 | 1.51 | -0,22 a +2,19 | NO_CONCLUYENTE | — | +0,388 |
| TEMPORADA_RESULTADOS__RTY | 33 | 1.74 | +0,512 | +0,013 | +0,500 | +0,868 | 2.50 | +0,95 a +3,48 | GANA | — | +0,856 |
| CIERRE_EXTREMO_CONT_K10__GC | 28 | 0.76 | +0,837 | +0,027 | +0,810 | +0,613 | 1.40 | -0,00 a +1,55 | NO_CONCLUYENTE | +0,021, 0.05 | — |
| ESTIRADO_REV_K10__CL | 7 | — | — | — | — | — | — | — | SIN_EVENTOS | — | — |
| ESTIRADO_REV_K10__GC | 12 | 0.32 | +0,333 | +0,027 | +0,306 | +0,099 | 0.63 | -0,47 a +1,09 | NO_CONCLUYENTE | -0,024, 0.33 | — |
| ESTIRADO_REV_K10__SI | 11 | 0.30 | +0,165 | +0,042 | +0,123 | +0,037 | 0.13 | -0,76 a +1,04 | NO_CONCLUYENTE | +0,129, 0.47 | — |
| ESTIRADO_REV_K3__GC | 34 | 0.92 | -0,063 | +0,027 | -0,090 | -0,083 | -0.47 | -0,99 a +0,74 | NO_CONCLUYENTE | -0,030, 0.62 | — |
| EXTREMO10_TEND_K10__CL | 17 | 0.46 | -0,369 | +0,018 | -0,387 | -0,178 | -0.72 | -1,15 a +0,46 | NO_CONCLUYENTE | -0,048, 0.75 | — |
| EXTREMO10_TEND_K10__GC | 26 | 0.70 | -0,551 | +0,030 | -0,581 | -0,408 | -1.55 | -1,52 a -0,15 | NO_GANA | +0,003, 0.87 | — |
| EXTREMO10_TEND_K10__SI | 22 | 0.59 | +0,413 | +0,042 | +0,371 | +0,220 | 0.68 | -0,35 a +1,14 | NO_CONCLUYENTE | +0,027, 0.27 | — |
| EXTREMO10_TEND_K3__GC | 72 | 1.95 | +0,255 | +0,029 | +0,225 | +0,439 | 1.60 | +0,19 a +1,56 | NO_CONCLUYENTE | +0,006, 0.08 | — |
| FUERA_RANGO_CONT_K10__GC | 37 | 1.00 | +0,721 | +0,028 | +0,692 | +0,692 | 1.60 | +0,18 a +1,52 | NO_CONCLUYENTE | -0,023, 0.04 | — |
| GAP_CONT_K10__GC | 36 | 0.97 | +0,590 | +0,029 | +0,562 | +0,546 | 1.03 | -0,42 a +1,39 | NO_CONCLUYENTE | +0,030, 0.10 | — |
| RACHA_REV_K10__GC | 32 | 0.86 | -0,133 | +0,029 | -0,162 | -0,140 | -0.35 | -1,05 a +0,86 | NO_CONCLUYENTE | -0,039, 0.60 | — |
| SHOCK_REV_K10__CL | 5 | — | — | — | — | — | — | — | SIN_EVENTOS | — | — |
| SHOCK_REV_K10__GC | 15 | 0.41 | -0,752 | +0,029 | -0,781 | -0,317 | -1.57 | -1,37 a -0,38 | NO_GANA | +0,092, 0.90 | — |
| SHOCK_REV_K10__SI | 11 | 0.30 | -0,262 | +0,042 | -0,305 | -0,091 | -0.41 | -1,16 a +0,85 | NO_CONCLUYENTE | -0,067, 0.61 | — |
| SHOCK_REV_K3__GC | 26 | 0.70 | -0,330 | +0,028 | -0,358 | -0,251 | -0.91 | -1,68 a +0,23 | NO_GANA | -0,040, 0.89 | — |

## Pregunta 2 y refutaciones del pre-registro (parte REP)

- Celdas con placebo de momento: 19; media de (neto − placebo) = -0,032 R por operación.
- T2, tenencia 10 contra 3 en R por mes (pares con las dos): 3 pares, media -0,243.

## Lectura por clase de activo (descriptiva, REP)

- ESTIRADO_REV K10 metales (GC, SI): 13 meses, R/mes +0,039, t 0.07, neto − placebo +0,162; no pasa (reversión: exige neto y placebo)
- EXTREMO10_TEND K10 metales (GC, SI): 26 meses, R/mes +0,062, t 0.13, neto − placebo -0,120; no pasa
- IBS K5 índices (EMD, ES, RTY, YM): 38 meses, R/mes +0,196, t 0.81, neto − placebo —; no pasa
- ROLO_INDICES K5 energía (CL, NG): 35 meses, R/mes +0,026, t 0.13, neto − placebo —; no pasa
- ROLO_INDICES K5 metales (GC, HG, SI): 27 meses, R/mes -0,059, t -0.23, neto − placebo —; no pasa
- SHOCK_REV K5 metales (GC, SI): 23 meses, R/mes -0,459, t -1.18, neto − placebo -0,620; no pasa (reversión: exige neto y placebo)
- SHOCK_REV K10 metales (GC, SI): 18 meses, R/mes -0,459, t -1.00, neto − placebo -0,555; no pasa (reversión: exige neto y placebo)
- TEMPORADA_RESULTADOS K5 índices (ES, RTY): 32 meses, R/mes +0,578, t 1.34, neto − placebo —; no pasa

Diagnóstico de grilla: ESTIRADO_REV GC: 3 tenencias, número efectivo 1.8; EXTREMO10_TEND GC: 3 tenencias, número efectivo 1.7; SHOCK_REV GC: 3 tenencias, número efectivo 2.1; SHOCK_REV SI: 2 tenencias, número efectivo 1.8.

## DESC contra REP

- Celdas con eventos en los dos bloques: 30; conservan el signo del neto por operación: 18.
- Celdas positivas en DESC: 15; siguen positivas en REP: 10 (ESTIRADO_REV_K10__GC, EXTREMO10_TEND_K10__SI, EXTREMO10_TEND_K3__GC, EXTREMO10_TEND__GC, IBS__EMD, IBS__ES, IBS__RTY, IBS__YM, TEMPORADA_RESULTADOS__ES, TEMPORADA_RESULTADOS__RTY).

## Refutaciones del pre-registro, con DESC+REP

- Media igual peso por celda (32 celdas): -0,063 R por operación, IC 95 % -0,156 a +0,029: no refuta (refuta si es ≤ 0 con el IC por debajo de +0,02).
- Neto menos placebo de momento (19 celdas, promedio de los dos bloques): -0,038 R por operación: REFUTA.
- Celdas en la cartera: 3: no refuta.

## Cartera débil con DESC+REP

`cartera_debil_uso.armar_cartera` con las 32 medidas juntas: 3 celdas operarían, suma de pesos 0.351. Es la cartera que va al forward cuando cada celda tenga su lector de operaciones del forward.

- IBS__ES: π 0.1071, n 264, media +0,192, P(real) 0.97, peso 0.250
- IBS__RTY: π 0.1071, n 129, media +0,145, P(real) 0.34, peso 0.094
- TEMPORADA_RESULTADOS__RTY: π 0.1, n 131, media +0,138, P(real) 0.17, peso 0.008

Frecuencia: 26.8 operaciones por mes sumando las celdas con eventos en REP; en la cartera, 4.9.
Lectura en dos preguntas: ¿gana? 1 de 32 celdas con IC90 del Sharpe sobre 0,30 en REP y 4 con el techo por debajo; ¿de dónde? neto menos placebo de momento -0,032 R por operación en REP. Decide la cartera débil con DESC+REP y el freno del forward; ninguna celda se confirma (sin potencia por pre-registro).

## Procedencia y lectura (agregado al commitear, 2026-12-12)

REP medido en Kaggle por `nicolasbuttaro/edgelab-ideas-baratas-rep-20261212` con el script generado `LOTE7_REP_generado.py.txt`
(md5 `81bfb013…`, bajado de GitHub en el commit `562ee6c4` y verificado antes de correr), sobre 887 sesiones REP; salidas
`lote7_resultado.json` sha256 `550de606…a151` y `lote7_eventos.json` sha256 `48e074ed…5ecd0`. Este archivo y la cartera los escribió
`nicolasbuttaro/edgelab-lector-lote7-rep-20261212` (versión 2; la 1 falló por un archivo del repo que faltaba en el lector, sin leer nada)
con `tools/kaggle_leer_salida.py` en el commit `e79a6265`, juntando las salidas del lote 6 (sha256 `4376b54c…`, `917552e8…`) y del lote 7.
Coinciden con el volcado del log: este archivo sha256 `37621cde…` (7.916 bytes, hasta «Lectura en dos preguntas») y
`RESULTADO_LOTE7_REP_cartera.json` sha256 `f1b032f0…` (12.684 bytes). REP se leyó una sola vez, como dice `LOTE7_REP.md`.

Lo que replica es IBS en los cuatro índices: positivo en REP en ES, YM, RTY y EMD (+0,06 a +0,13 R/op) después de serlo en DESC, sin
llegar a GANA en ninguno. Cuenta como pata dependiente de Carril 2 (misma regla que NQ, mismo mecanismo), no como evidencia nueva. Con
DESC+REP la cartera débil se queda con IBS__ES (P(real) 0,97, peso 0,25) e IBS__RTY (0,34, peso 0,09), más una posición mínima en
TEMPORADA_RESULTADOS__RTY (GANA en REP con 33 operaciones, P(real) 0,17, peso 0,008).

La refutación por placebo se cumple y es del lote B, no de IBS: las reversiones y continuaciones en metales y energía no le ganan a su
placebo de momento en el promedio de los dos bloques (−0,038 R/op), y SHOCK_REV vuelve a perder en GC y SI. Esa familia queda refutada en
su forma de pre-registro; IBS y la temporada de resultados no tienen placebo de momento y no las toca. La media igual peso (−0,063, IC
cruza cero) no refuta, y la cartera no está vacía.

Siguiente: la cartera va a `CARTERA_DEBIL.json` del forward cuando cada una de sus 3 celdas tenga lector de operaciones del forward
(`cartera_debil_uso.congelar` lo exige). Ninguna celda se confirma: no hay potencia para eso y decide el freno en vivo.
