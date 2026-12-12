# Lote 8 de la ronda 2: celdas DAX de ideas baratas T1 (Dukascopy), lectura DESC (2026-12-12)

Estado: RESULTADO DESC (EF2). No agrega pruebas: las celdas ya están contadas en IDEAS_BARATAS_T1 e IDEAS_BARATAS_T2. REP no se leyó.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Plan: `LOTE8_DESC_DAX.md`. Script: `tools/kaggle_ideas_baratas_dax_desc_20261212.py`.

Celdas medidas: 5 (5 con 10 operaciones o más). Lecturas: GANA 1, NO_CONCLUYENTE 3, NO_GANA 1, sin eventos 0. BH q 0,10 (descriptiva): IBS__DAX.
Media igual peso de R neto por operación: +0,002 (IC 95 % -0,142 a +0,146).

| celda | ops | ops/mes | bruto R | fricción R | neto R/op | R/mes | t | IC90 Sharpe | lectura | placebo momento (media, p) | exceso |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ESTIRADO_REV__DAX | 74 | 1.00 | +0,118 | +0,008 | +0,110 | +0,110 | 0.56 | -0,43 a +0,86 | NO_CONCLUYENTE | -0,004, 0.26 | — |
| EXTREMO10_TEND__DAX | 142 | 1.92 | -0,199 | +0,008 | -0,207 | -0,398 | -1.58 | -1,45 a +0,11 | NO_GANA | -0,011, 0.93 | — |
| IBS__DAX | 114 | 1.54 | +0,223 | +0,007 | +0,216 | +0,333 | 2.60 | +0,40 a +1,69 | GANA | — | — |
| RACHA_REV__DAX | 147 | 1.99 | -0,038 | +0,008 | -0,046 | -0,091 | -0.28 | -0,74 a +0,53 | NO_CONCLUYENTE | -0,010, 0.60 | — |
| SHOCK_REV__DAX | 35 | 0.47 | -0,055 | +0,008 | -0,063 | -0,030 | -0.15 | -0,53 a +0,99 | NO_CONCLUYENTE | -0,010, 0.58 | — |

## Pregunta 2 y refutaciones del pre-registro (parte DESC)

- Celdas con placebo de momento: 4; media de (neto − placebo) = -0,043 R por operación.
- T2, tenencia 10 contra 3 en R por mes (pares con las dos): 0 pares, media —.

## Lectura por clase de activo (descriptiva, DESC)

- ninguna regla con dos contratos de la misma clase

Diagnóstico de grilla: no aplica — ningún par con dos tenencias medidas.

## Cartera débil provisional (sólo DESC)

`cartera_debil_uso.armar_cartera` con las 5 medidas: 1 celdas operarían, suma de pesos 0.245. Es provisional: la cartera que se congela para el forward usa DESC+REP.

- IBS__DAX: π 0.1071, n 114, media +0,216, P(real) 0.54, peso 0.245

Frecuencia: 6.9 operaciones por mes sumando las celdas con eventos; por celda entre 0.47 y 1.99.
Lectura en dos preguntas: ¿gana? 1 de 5 celdas con IC90 del Sharpe sobre 0,30 en DESC y 1 con el techo por debajo; ¿de dónde? neto menos placebo de momento -0,043 R por operación en la media. Decide la cartera débil con DESC+REP y el freno del forward, no esta lectura sola.

## Procedencia y lectura (agregado al commitear, 2026-12-12)

- Todo lo de arriba es el texto que escribió `leer` dentro de Kaggle, sin tocar: sha256 `a9595c88182c09bd763f0327a192d43f4bdd9c260e131c60c30c7f3a406a1109`, 2.512 bytes. La cartera provisional completa (cobertura, spread medido y las 5 filas) está en `RESULTADO_LOTE8_DESC_DAX_cartera.json` (sha256 `56789408e8b29ecd163cc9a38661ac56e1e578edd4eadc51d5b226b550febd8f`).
- Medición: cuaderno privado `nicolasbuttaro/edgelab-lote8-dax-desc`, kernel `tools/kaggle_grilla/` del commit `987900223`, bajado con verificación de sha256. Sólo meses DESC de A5; REP no se leyó.
- Lectura: cuaderno `nicolasbuttaro/edgelab-lector-lote8-dax-20261212` con `tools/kaggle_leer_salida.py --commit 884ae4e60`, sobre la salida del de medición. Entradas: `lote8_resultado.json` sha256 `f3edfcbcfc44c813b7277702fff7ab68a4b647560c099903cfd5c25134b92208` y `lote8_eventos.json` sha256 `b0abe4410d24bab28cebbfc47edaf915010774ef0f70d788bba142e58aa44c35`. El texto se copió del registro del cuaderno (el host de descarga de Kaggle está bloqueado en este entorno).
- IBS__DAX es una pata dependiente de la familia IBS (Carril 2 y sus hermanos en ES, YM, RTY y EMD); no es una regla nueva. Para el forward no tiene fuente Dukascopy versionada todavía: la cartera que la quiera tiene que resolver esa fuente antes.
- Nombre: este «lote 8» es el lote DAX de la ronda 2 del generador. El hilo de fuentes usa «lote 8» para sus 10 estrategias pre-registradas; son cosas distintas.
