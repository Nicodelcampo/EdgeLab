# E0 por clase sobre las canastas multi-día de la tanda 2 — lote B (yen y Europa) y decisión final de las 29 (2026-12-12)

Estado: RESULTADO (cierra la campaña: lote B, 24 de las 29 canastas, y el BH definitivo sobre las 29). Sólo DESC. No promueve nada.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pre-registro: `docs/research/e0_canastas_t2_20261212/PREREGISTRO.md` (commit fd90e38f) y su `ADENDA_LOTE_B.md` (commit a189c2b1, escrita
antes de correr el lote B), contado en el registro global (`E0_CANASTAS_T2_20261212`, 29 pruebas, familia `IDEAS_BARATAS_T2`,
commit e9c6821a). Lote A: `RESULTADO_LOTE_A.md`.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2, §3, §6, §10, §11 (las mismas del pre-registro).
Corrida: cuaderno privado de Kaggle `nicolasbuttaro/edgelab-e0-canastas-t2-lote-b-20261212` (versión 1, sin internet, sin GPU), script
generado por `python tools/kaggle_e0_canastas_t2_20261212.py --lote-b` (sha256 del generador en este commit
`10113b2912475bdfa3af4c6e2d852f02d9ba8fd21c3d3eaa5cb022f23b92e3d3`; el único cambio frente al commit de la adenda es que el lector de
parquet acepta `ts_utc` con o sin zona horaria, siempre como UTC), sobre `nicolasbuttaro/edgelab-sqx-m1` (USDJPY y DAX) y las salidas
de los cuadernos `edgelab-m1-cruces-yen-hf` (EURJPY, GBPJPY, AUDJPY) y `edgelab-m1-indice-fra` (CAC 40), sólo filas `particion = DESC`.
Tardó 58 s. Los números salen del log del cuaderno (bloques `===RESULTADO===`, `===DATOS===` y `===PANEL===`), copiados sin cambios a
`resultado_lote_b.csv` y `datos_lote_b.csv`.

## En una línea
Ninguna de las 29 canastas pasa. Una sola gana E0 por sí misma (`SHOCK_REV_K3__YEN`, reversión a 3 sesiones tras una sesión de rango
expandido en el yen: p momento 0,002, p neto 0,026), pero no sobrevive a BH q 0,10 sobre 29 (umbral 0,0034) y estar largo los mismos días
rinde igual o más. No hay `PREREGISTRO_REP.md`. El placebo de momento del lote B rechaza demasiado (7 de 24 con p ≤ 0,05, todas con neto
positivo), por una causa mecánica identificada (ver abajo): la pregunta 2 del lote B no es confiable; la decisión no depende de él.

## Panel
3.060 sesiones DESC entre 2006-01-03 y 2026-07-31, 144 meses DESC, 6 mercados. Costos K33 declarados en la adenda, en puntos: USDJPY
0,009, EURJPY 0,0198, GBPJPY 0,0351, AUDJPY 0,01568, DAX 1,5, CAC 1,5. Sin swap (la adenda lo declara: la tenencia de 3 a 10 sesiones en
contado del yen tiene costo de financiación que no se resta).

| mercado | sesiones DESC | primera | última | señales ESTIRADO | señales RACHA | señales EXTREMO10 | señales SHOCK | señales CIERRE | señales GAP | señales FUERA_RANGO |
|---|---|---|---|---|---|---|---|---|---|---|
| USDJPY | 3.060 | 2006-01-03 | 2026-07-31 | 364 | 634 | 860 | 143 | 471 | 899 | 1.276 |
| EURJPY | 648 | 2020-05-04 | 2026-02-27 | 67 | 140 | 177 | 30 | 115 | 200 | 263 |
| AUDJPY | 648 | 2020-05-04 | 2026-02-27 | 70 | 146 | 163 | 27 | 111 | 197 | 265 |
| GBPJPY | 645 | 2020-05-04 | 2026-02-27 | 62 | 139 | 184 | 37 | 109 | 201 | 260 |
| DAX | 1.884 | 2013-09-30 | 2026-07-31 | 277 | 412 | 518 | 66 | 413 | 710 | 947 |
| CAC | 1.544 | 2016-01-04 | 2026-07-31 | 201 | 337 | 410 | 43 | 332 | 597 | 775 |

Los cruces del yen tienen 648 sesiones en el panel contra 686 sesiones DESC en su dataset: las que faltan no llegan a la ventana de
volatilidad previa (60 sesiones) que exige `armar_panel`. Ninguna sesión fuera de DESC entró (el cuaderno lo verifica con `assert` por
mercado y `armar_panel` levanta un error si llega otra). Spot de divisas y contado de índices: no hay rolls.

## Resultado por canasta (unidad: desvíos del horizonte; R = ATR20 conocido a la apertura)

| canasta | ops | ops/mes | p momento | p neto | E0 | bruto/op | neto/op | placebo dirección/op | exposición larga/op | R neto/op | R neto/mes | % meses + |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ESTIRADO_REV_K5__YEN | 183 | 1,27 | 0,418 | 0,458 | no | +0,021 | +0,012 | −0,030 | −0,001 | +0,063 | +0,080 | 60 % |
| ESTIRADO_REV_K10__YEN | 122 | 0,85 | 0,365 | 0,411 | no | +0,032 | +0,026 | −0,038 | +0,018 | +0,097 | +0,082 | 58 % |
| ESTIRADO_REV_K3__EUROPA | 225 | 1,56 | 0,031 | 0,119 | no | +0,117 | +0,106 | −0,128 | +0,023 | +0,125 | +0,195 | 63 % |
| ESTIRADO_REV_K5__EUROPA | 158 | 1,10 | 0,704 | 0,617 | no | −0,021 | −0,030 | +0,013 | −0,059 | −0,016 | −0,017 | 50 % |
| ESTIRADO_REV_K10__EUROPA | 102 | 0,71 | 0,868 | 0,680 | no | −0,061 | −0,067 | +0,055 | −0,086 | −0,202 | −0,143 | 49 % |
| RACHA_REV_K10__YEN | 241 | 1,67 | 0,027 | 0,078 | no | +0,104 | +0,097 | −0,110 | +0,032 | +0,246 | +0,412 | 54 % |
| RACHA_REV_K5__EUROPA | 316 | 2,19 | 0,534 | 0,534 | no | +0,002 | −0,007 | −0,010 | −0,028 | −0,005 | −0,011 | 50 % |
| RACHA_REV_K10__EUROPA | 176 | 1,22 | 0,835 | 0,727 | no | −0,044 | −0,049 | +0,038 | +0,026 | −0,109 | −0,133 | 51 % |
| EXTREMO10_TEND_K5__YEN | 444 | 3,08 | 0,051 | 0,142 | no | +0,073 | +0,064 | −0,082 | +0,026 | +0,079 | +0,245 | 50 % |
| EXTREMO10_TEND_K10__YEN | 236 | 1,64 | 0,042 | 0,168 | no | +0,085 | +0,079 | −0,092 | +0,059 | +0,152 | +0,250 | 52 % |
| EXTREMO10_TEND_K3__EUROPA | 460 | 3,19 | 0,554 | 0,592 | no | +0,000 | −0,011 | −0,011 | −0,059 | −0,011 | −0,036 | 38 % |
| EXTREMO10_TEND_K5__EUROPA | 322 | 2,24 | 0,913 | 0,880 | no | −0,061 | −0,070 | +0,053 | −0,070 | −0,141 | −0,316 | 41 % |
| EXTREMO10_TEND_K10__EUROPA | 174 | 1,21 | 0,976 | 0,835 | no | −0,102 | −0,108 | +0,096 | −0,110 | −0,232 | −0,281 | 42 % |
| SHOCK_REV_K3__YEN | 155 | 1,08 | **0,002** | **0,026** | **sí** | +0,226 | +0,214 | −0,238 | +0,250 | +0,237 | +0,255 | 56 % |
| SHOCK_REV_K5__YEN | 125 | 0,87 | 0,470 | 0,479 | no | +0,018 | +0,009 | −0,028 | +0,045 | +0,032 | +0,028 | 55 % |
| SHOCK_REV_K10__YEN | 96 | 0,67 | 0,863 | 0,720 | no | −0,068 | −0,074 | +0,061 | +0,042 | −0,198 | −0,132 | 49 % |
| SHOCK_REV_K3__EUROPA | 82 | 0,57 | 0,865 | 0,670 | no | −0,091 | −0,102 | +0,080 | +0,221 | −0,122 | −0,069 | 50 % |
| SHOCK_REV_K5__EUROPA | 72 | 0,50 | 0,816 | 0,612 | no | −0,070 | −0,078 | +0,061 | +0,073 | −0,111 | −0,056 | 55 % |
| SHOCK_REV_K10__EUROPA | 52 | 0,36 | 0,749 | 0,571 | no | −0,050 | −0,056 | +0,044 | +0,141 | −0,242 | −0,087 | 60 % |
| CIERRE_EXTREMO_CONT_K10__YEN | 246 | 1,71 | 0,030 | 0,156 | no | +0,090 | +0,084 | −0,096 | −0,103 | +0,215 | +0,368 | 52 % |
| CIERRE_EXTREMO_CONT_K5__EUROPA | 350 | 2,43 | 0,035 | 0,098 | no | +0,086 | +0,078 | −0,094 | −0,029 | +0,155 | +0,377 | 52 % |
| CIERRE_EXTREMO_CONT_K10__EUROPA | 188 | 1,31 | 0,013 | 0,096 | no | +0,137 | +0,131 | −0,142 | −0,042 | +0,305 | +0,399 | 56 % |
| GAP_CONT_K10__YEN | 302 | 2,10 | 0,740 | 0,673 | no | −0,021 | −0,028 | +0,015 | +0,024 | −0,046 | −0,096 | 50 % |
| FUERA_RANGO_CONT_K10__YEN | 337 | 2,34 | 0,856 | 0,769 | no | −0,040 | −0,047 | +0,033 | +0,015 | −0,083 | −0,195 | 48 % |

Operaciones por contrato (USDJPY / EURJPY / AUDJPY / GBPJPY o DAX / CAC) en `resultado_lote_b.csv`. En las canastas del yen, USDJPY pone
dos tercios de las operaciones: es el único mercado del yen con los 20 años. Las 24 canastas tienen n ≥ 30 y entran a la familia de BH.

## Decisión pre-registrada (las 29)
- E0: gana una, `SHOCK_REV_K3__YEN` (p momento 0,002 ≤ 0,05 y p neto 0,026 ≤ 0,05).
- BH q 0,10 sobre las 29 con n ≥ 30 (las 5 del lote A y las 24 del lote B, ninguna sin datos): los menores p_e0 son 0,026
  (`SHOCK_REV_K3__YEN`), 0,078 (`RACHA_REV_K10__YEN`), 0,096 y 0,098 (`CIERRE_EXTREMO_CONT` K10 y K5 en Europa), 0,119
  (`ESTIRADO_REV_K3__EUROPA`) y 0,138 (`SHOCK_REV_K10__METALES`), contra umbrales 0,0034, 0,0069, 0,0103, 0,0138, 0,0172 y 0,0207.
  **Ninguna pasa.** La campaña es nula.
- Ninguna queda pre-registrada para REP (no hay `PREREGISTRO_REP.md`). La REP no se leyó.
- Refutación por IC (pre-registrada: IC 95 % del neto por operación por debajo de +0,02): ninguna de las 24 queda refutada por IC; todas
  cruzan cero (aproximación desde la serie mensual, como en el lote A).
- Calibración del placebo (pre-registrada: más de 3 de 29 con p momento ≤ 0,05 y neto ≤ 0 pondría en duda el protocolo): 0 de 29. El
  criterio pre-registrado se cumple, pero el placebo **sí** está descalibrado del otro lado en el lote B: 7 de 24 tienen p momento
  ≤ 0,05 (se esperan 1,2) y 8 de 24 ≤ 0,10, todas con neto positivo. Causa mecánica: el panel va de 2006 a 2026 porque USDJPY tiene los
  20 años, pero los cruces del yen sólo tienen 2020-2026, el DAX desde 2013 y el CAC desde 2016. El placebo corre las operaciones en el
  calendario circular; las que caen en años sin datos de su mercado se pierden (`rendimiento` las descarta por hueco). Los placebos
  quedan con menos operaciones y una distribución más angosta alrededor de cero, así que un neto positivo parece raro con más facilidad.
  En el lote A esto pasaba poco (HG desde 2012 en un panel desde 2008). **La decisión no depende de esto**: el p neto, que es un t de la
  serie mensual y no usa el placebo, ya deja fuera de BH a todas las canastas (el menor es 0,026 contra 0,0034).

## Lectura en dos preguntas
Lectura en dos preguntas: ninguna canasta del lote B GANA (BH sobre 29 no nomina ninguna). NO_GANA con potencia (IC 90 % del Sharpe por
debajo de 0,30): EXTREMO10_TEND K5 y K10 en Europa y FUERA_RANGO_CONT_K10 en el yen → DESCARTAR. Las otras 21 son NO_CONCLUYENTE. Con la
regla de `lectura_dos_preguntas.decidir` aplicada como en el lote A, 8 saldrían FORWARD_REGLA por la fuente ACIERTO (p momento ≤ 0,10) y
13 FORWARD_LO_MAS_SIMPLE; **no se aplica ese paso al lote B**, porque su fuente ACIERTO sale del placebo descalibrado de arriba. Ninguna
del lote B va al forward por esta campaña (ver «Qué queda»).

- Pregunta 1, ¿gana? Sharpe anual de la serie mensual neta (144 meses, t del p neto × √(12/144)) e IC 90 % por la normal (± 0,47; no se
  corrió el bootstrap porque el cuaderno no publica la serie mensual). Las cinco mayores: SHOCK_REV_K3__YEN +0,56 [+0,09, +1,04];
  RACHA_REV_K10__YEN +0,41 [−0,07, +0,88]; CIERRE_EXTREMO_CONT_K10__EUROPA +0,38 [−0,10, +0,85]; CIERRE_EXTREMO_CONT_K5__EUROPA +0,37
  [−0,10, +0,85]; ESTIRADO_REV_K3__EUROPA +0,34 [−0,13, +0,82]. Las tres NO_GANA: EXTREMO10 K5 Europa −0,34 [−0,81, +0,13], EXTREMO10 K10
  Europa −0,28 [−0,76, +0,19], FUERA_RANGO K10 yen −0,21 [−0,69, +0,26]. MDE de Sharpe con 144 meses: ≈ 0,72 a 0,05 y ≈ 1,03 al nivel de
  BH sobre 29: sólo un efecto del tamaño de lo mejor de la literatura podía pasar.
- Pregunta 2, ¿de dónde? Placebo de momento (en duda en este lote), placebo de dirección (−bruto − costo) y exposición equivalente
  (largo los mismos días), en la tabla de arriba. El caso que importa es `SHOCK_REV_K3__YEN`: estar largo los mismos días rinde +0,250
  desvíos por operación contra +0,214 de la regla. Las sesiones de rango expandido en el yen son sobre todo caídas de USDJPY y los
  cruces (el yen se aprecia con el miedo), la reversión compra, y comprar esos mismos días rinde igual o más: lo que se ve es la
  recuperación tras los episodios de aversión al riesgo, más que una lectura de la dirección de cada vela. Además no resta el swap,
  que en una posición larga en el yen fue a favor desde 2022 y en contra antes: el costo real de financiación cambia de signo según la
  década.

Frecuencia: SHOCK_REV_K3__YEN 1,08 ops/mes, +0,255 R/mes (+0,237 R/op), t mensual +1,94, 56 % de meses positivos, 144 meses;
RACHA_REV_K10__YEN 1,67 ops/mes, +0,412 R/mes (+0,246 R/op), t +1,42, 54 %; CIERRE_EXTREMO_CONT_K10__EUROPA 1,31 ops/mes, +0,399 R/mes
(+0,305 R/op), t +1,30, 56 %; CIERRE_EXTREMO_CONT_K5__EUROPA 2,43 ops/mes, +0,377 R/mes (+0,155 R/op), t +1,29, 52 %;
ESTIRADO_REV_K3__EUROPA 1,56 ops/mes, +0,195 R/mes (+0,125 R/op), t +1,18, 63 %; el resto, en la tabla (t mensual entre −1,18 y +1,07).
El t mensual es el de la serie neta en desvíos (la de la decisión); R/mes y R/op son descriptivos. En el yen, operar más no mejora el
resultado por mes en SHOCK (K3 1,08 ops/mes > K5 y K10, que son menos y peores), y en Europa CIERRE K5 (2,43 ops/mes) rinde casi lo mismo
por mes que K10 (1,31): ahí la tenencia más corta da el doble de operaciones sin perder R por mes, a favor de la regla de frecuencia en
las prop si alguna vez pasara.

## Qué queda
- La campaña de las 29 está cerrada: nulo sin potencia. Acota el tamaño de estas reglas de la literatura a menos de ≈ 0,15–0,2 desvíos
  netos por operación en yen y Europa, y deja tres refutadas con potencia en lo útil (EXTREMO10 K5 y K10 en Europa, FUERA_RANGO K10 en el
  yen) que no se repiten.
- Lo único del lote B que valdría papel es `SHOCK_REV_K3__YEN`, y no como regla sino como su forma simple (comprar el yen-par los días
  siguientes a una sesión de rango expandido, con el swap restado). Antes de mandarlo al forward hace falta el placebo de momento
  recortado a los años con datos de cada mercado, como diagnóstico declarado y no como relectura de la decisión. No se hizo en esta
  campaña; la decisión de las 29 no cambia con él.
- `SHOCK_REV_K10__METALES` sigue en el forward en papel como PISTA, sin tamaño (lote A).
- No medido acá: REP de cualquier canasta (no se leyó), el swap del yen, otras tenencias o reglas fuera de las 29 declaradas, y
  EURUSD/GBPUSD/AUDUSD (el cuaderno de cruces no los guardó).
