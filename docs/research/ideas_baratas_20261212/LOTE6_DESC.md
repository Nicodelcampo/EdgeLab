# Lote 6 de la ronda 2: lectura DESC de ideas baratas T1/T2 sobre futuros NT8 (2026-12-12)

Estado: PLAN DE CORRIDA. No agrega pruebas: las 32 celdas ya están contadas en `IDEAS_BARATAS_T1` (40) y `IDEAS_BARATAS_T2` (72).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Rama `claude/generador-ronda2-20261211` (PR 211). Pre-registros: `PREREGISTRO.md` y `PREREGISTRO_T2.md` de esta carpeta (PR 224).

## Qué mide y qué no

Script: `tools/kaggle_ideas_baratas_desc_20261212.py` (genera el notebook privado de Kaggle; dataset `edgelab-nt8-m1-futuros`).
Sólo meses DESC de A5 hasta el 2026-09-30, filtrados dentro de Kaggle con el lector del catálogo de condiciones (PR 216). REP no se
lee acá: queda para quien lea REP de toda la tanda, una vez por familia.

- 32 celdas: 16 de T1 (temporada de resultados en ES y RTY; rolo de índices en CL, NG, HG, GC y SI; IBS en ES, YM, RTY y EMD;
  ESTIRADO_REV, EXTREMO10_TEND y SHOCK_REV de 5 sesiones en GC, SI y CL según la lista) y 16 de T2 (reglas del catálogo v1 con 3 y
  10 sesiones en GC, SI y CL).
- Fuera, declaradas en `EXCLUIDAS`: PRE_FERIADO__ES_RTY (su DESC ya se miró; sólo REP), RUPTURA_SEMANAL__CANASTA9 (las posiciones
  semanales duran más que los tramos DESC), VIX_ALTO__ES y __RTY (sin VIX en el dataset de futuros). Las celdas de Dukascopy (yen,
  DAX, CAC) no están en el dataset NT8 y no entran.

## Cómo se implementa cada regla (fijado antes de correr)

- Reglas del catálogo v1: lado conocido al entrar (cierre de d-1 para las de apertura CME; 09:30 NY para GAP_CONT y
  FUERA_RANGO_CONT). Entrada a la apertura CME de d (o 09:30 NY), salida 16:00 NY de d+k-1. La ventana entera tiene que estar en un
  bloque de sesiones contiguas, sin empalme de contrato en ninguna sesión (K68) y sin superponerse con la operación anterior de la
  misma celda.
- Temporada de resultados: semanas de lunes (o martes si el lunes es feriado) a viernes (o jueves), compradas si el lunes cae 10 a 45
  días corridos después del cierre de trimestre. Se reporta el R neto de la compra (lo que cobra una cuenta) y el exceso sobre la
  media de las demás semanas completas (lo que dice el mecanismo).
- Rolo de índices: venta de la apertura CME del día hábil 5 al cierre 16:00 NY del día hábil 9. CL y NG todos los meses; GC en
  enero, marzo, mayo, julio y noviembre; SI y HG en febrero, abril, junio, agosto y noviembre (meses de rolo del GSCI y del BCOM). El
  control son las demás ventanas de 5 sesiones que no tocan una de rolo.
- IBS: compra a las 15:55 NY si (precio − mínimo) / (máximo − mínimo) de 09:31 a 15:55 es menor que 0,10; venta a las 15:55 del
  primer día con IBS mayor que 0,5, con tope de 10 sesiones (la regla de NQ no fijaba tope; se declara acá).
- R = ATR20 diario conocido al abrir d. x = R neto por operación con la fricción base; también con la adversa. Costos de
  `edgelab/costos.py` dentro de `estimados_permitidos(MOTIVO_K33)` de T1 (SI, HG, CL, NG y EMD con spread estimado declarado).

## Lectura

- Pregunta 1 (¿gana?): R neto por operación y por mes (meses DESC del mercado con al menos 10 sesiones, sin operar = 0), t, p de
  bootstrap, Sharpe anual con IC 90 % (estacionario, bloque 3) y `NO_GANA` si el techo del IC queda bajo 0,30 (LECTURA-A1). BH q 0,10
  sobre las celdas con eventos, descriptiva.
- Pregunta 2 (¿de dónde?): signo invertido, placebo de momento (misma regla en días sorteados del mismo mercado, misma cantidad y
  mismos lados, 400 sorteos), largo pasivo de la misma duración y exposición equivalente (lados por la deriva pasiva). Para T1 se
  agrega la misma regla con 1 sesión (descriptivo, como pide el pre-registro). No mata: describe.
- Decisión: las operaciones salen como `cartera_debil_uso.Medida` (celda, día, x, fric) para la cartera débil; decide el valor
  esperado con el freno del forward, no esta lectura sola.

Agregado antes de correr (2026-12-12, guía del banco de tenencia del PR 218): además de cada celda, cada regla con tenencia fija se lee por
clase de activo (metales GC/SI/HG, energía CL/NG, índices ES/YM/RTY/EMD) cuando tiene dos contratos o más de la clase: serie mensual con igual
peso por contrato, t unilateral 1,645; en las reglas de reversión se exige además neto mayor que el placebo de momento. Es descriptivo en DESC y
no agrega pruebas: la decisión sigue siendo de la cartera débil con DESC+REP.

Frecuencia: entre 0,4 y 4 operaciones por mes por celda (lo declarado en `IDEAS_T1.json` e `IDEAS_T2.json`).
Lectura en dos preguntas: se completa en el RESULTADO de esta corrida (`RESULTADO_LOTE6_DESC.md`, 2026-12-12: 1 GANA de 32, IBS__ES; IBS por clase t 3,07; reversión de shock en commodities pierde).
