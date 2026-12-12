# E0 por clase sobre las canastas multi-día de la tanda 2 — lote A (metales y energía): resultado (2026-12-12)

Estado: RESULTADO PARCIAL (lote A, 5 de las 29 canastas; la multiplicidad definitiva espera al lote B). Sólo DESC. No promueve nada.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pre-registro: `docs/research/e0_canastas_t2_20261212/PREREGISTRO.md` (commit fd90e38f, publicado antes de correr), contado en el registro
global (`E0_CANASTAS_T2_20261212`, 29 pruebas, familia `IDEAS_BARATAS_T2`, commit e9c6821a).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2, §3, §6, §10, §11 (las mismas del pre-registro).
Corrida: cuaderno privado de Kaggle `nicolasbuttaro/edgelab-e0-canastas-t2-20261212` (versión 1, sin internet, sin GPU), script generado
por `tools/kaggle_e0_canastas_t2_20261212.py` en el commit 33e39bae (sha256 del script `f3b293f0bf2c4051296b08e4462daa1d1eb52437cd98110d075ff0edba12e7f9`),
sobre `nicolasbuttaro/edgelab-nt8-m1-futuros`. Tardó 109 s. Los números salen del log del cuaderno (bloques `===RESULTADO===`,
`===DATOS===` y `===PANEL===`), copiados sin cambios a `resultado_lote_a.csv` y `datos_lote_a.csv`.

## En una línea
Ninguna de las 5 canastas de metales y energía pasa E0 (la mejor, `SHOCK_REV_K10__METALES`, le gana al placebo de momento, p 0,038,
pero su neto mensual no es significativo, p 0,138). Con las 24 del lote B en p = 1, BH q 0,10 no deja ninguna. Es un nulo sin potencia:
no refuta ninguna regla, pero acota el tamaño a menos de ≈ 0,1–0,2 desvíos netos por operación en metales.

## Panel
2.735 sesiones DESC entre 2008-02-01 y 2026-07-31, 130 meses DESC, 5 contratos (GC, SI, HG, CL, NG). Costos canónicos en puntos:
GC 0,605; SI 0,02092; HG 0,002184; CL 0,03402; NG 0,0044 (`edgelab/costos.py`, escenario base, los mismos del banco de tenencia).

| mercado | sesiones DESC | rolls ajustados | primera | última | señales ESTIRADO | señales EXTREMO10 | señales SHOCK |
|---|---|---|---|---|---|---|---|
| GC | 2.704 | 61 | 2008-02-01 | 2026-07-31 | 366 | 772 | 119 |
| SI | 2.708 | 49 | 2008-02-01 | 2026-07-31 | 332 | 747 | 129 |
| HG | 2.119 | 38 | 2012-01-30 | 2026-07-31 | 237 | 579 | 85 |
| CL | 2.657 | 126 | 2008-07-21 | 2026-07-31 | 347 | 783 | 81 |
| NG | 2.671 | 125 | 2008-07-02 | 2026-07-31 | 338 | 805 | 82 |

Las señales de las 7 reglas por mercado están en `datos_lote_a.csv`. Ninguna sesión fuera de DESC entró al panel (el cuaderno lo
verifica con `assert` en cada mercado y `armar_panel` levanta un error si llega otra).

## Resultado por canasta (unidad: desvíos del horizonte; R = ATR20 conocido a la apertura)

| canasta | ops | ops/mes | p momento | p neto | E0 | bruto/op | neto/op | IC 95 % neto/op | MDE neto/op (potencia 0,5 / 0,8) | R neto/op | R neto/mes | % meses + |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ESTIRADO_REV_K10__METALES | 131 | 1,01 | 0,920 | 0,874 | no | −0,105 | −0,123 | [−0,33, +0,09] | 0,18 / 0,27 | −0,250 | −0,251 | 41 % |
| EXTREMO10_TEND_K10__METALES | 263 | 2,02 | 0,635 | 0,689 | no | −0,015 | −0,033 | [−0,16, +0,10] | 0,11 / 0,17 | −0,085 | −0,172 | 46 % |
| SHOCK_REV_K5__METALES | 187 | 1,44 | 0,797 | 0,794 | no | −0,054 | −0,078 | [−0,27, +0,11] | 0,16 / 0,24 | −0,121 | −0,175 | 49 % |
| SHOCK_REV_K10__METALES | 119 | 0,92 | **0,038** | 0,138 | no | +0,150 | +0,133 | [−0,11, +0,37] | 0,20 / 0,31 | +0,281 | +0,258 | 47 % |
| SHOCK_REV_K10__ENERGIA | 37 | 0,28 | 0,368 | 0,451 | no | +0,048 | +0,034 | [−0,50, +0,57] | 0,45 / 0,68 | +0,078 | +0,022 | 44 % |

El IC y el MDE por operación se derivan de la serie mensual neta (t de `p neto` con 129 grados de libertad, dividido por las operaciones
por mes): son una aproximación, porque la serie mensual no es una suma de operaciones independientes. El % de meses positivos es sobre
los meses con alguna operación.

Operaciones por contrato: ESTIRADO metales GC 48, SI 54, HG 29; EXTREMO10 metales 92, 101, 70; SHOCK K5 metales 62, 74, 51; SHOCK K10
metales 34, 51, 34; SHOCK K10 energía CL 12, NG 25. Las 5 canastas tienen n ≥ 30 y entran a la familia de BH.

## Decisión pre-registrada
- E0: ninguna gana (gana exige p momento ≤ 0,05 y p neto ≤ 0,05).
- BH q 0,10 sobre las 29 (las 24 del lote B con p = 1 hasta que haya datos): el menor p_e0 es 0,138, contra un umbral de 0,0034 para
  la primera. Ninguna pasa, y ninguna de estas 5 puede pasar en el BH definitivo pase lo que pase en el lote B: el umbral más alto
  posible de BH sobre 29 es q = 0,10, y el menor p_e0 de este lote es 0,138. Además ninguna gana E0, que es la otra condición.
- Ninguna queda pre-registrada para REP (no hay `PREREGISTRO_REP.md`).
- Refutación por IC (pre-registrada: IC 95 % del neto por operación por debajo de +0,02): ninguna canasta queda refutada; los cinco IC
  cruzan cero y llegan por encima de +0,09.
- Calibración del placebo (pre-registrada: más de 3 de 29 con p momento ≤ 0,05 y neto ≤ 0 pondría en duda el protocolo): 0 de 5.
  La única con p momento ≤ 0,05 tiene neto positivo. Con 5 canastas se esperan 0,25 así por azar.

## Lectura en dos preguntas
Lectura en dos preguntas: ESTIRADO_REV_K10__METALES NO_GANA / EXPOSICION → DESCARTAR; EXTREMO10_TEND_K10__METALES NO_CONCLUYENTE /
EXPOSICION → FORWARD_LO_MAS_SIMPLE; SHOCK_REV_K5__METALES NO_GANA / EXPOSICION → DESCARTAR; SHOCK_REV_K10__METALES NO_CONCLUYENTE /
ACIERTO → FORWARD_REGLA; SHOCK_REV_K10__ENERGIA NO_CONCLUYENTE / LADO → FORWARD_LO_MAS_SIMPLE (`lectura_dos_preguntas.decidir`,
prior económico sí, meses no usados para elegir: las canastas y sus tenencias salieron de la puerta de costo con un bruto de
literatura, no de datos).

- Pregunta 1, ¿gana? Sharpe anual de la serie mensual neta (130 meses) e IC 90 % aproximado por la normal (± 1,645 × √(12/130); no se
  corrió el bootstrap porque el cuaderno no publica la serie mensual): ESTIRADO −0,35 [−0,85, +0,15], EXTREMO10 −0,15 [−0,65, +0,35],
  SHOCK K5 −0,25 [−0,75, +0,25], SHOCK K10 metales +0,33 [−0,17, +0,83], SHOCK K10 energía +0,04 [−0,46, +0,54]. Dos quedan con el IC
  por debajo del Sharpe útil (0,30): NO_GANA con potencia. MDE de Sharpe con 130 meses: 0,76 a 0,05 y 1,08 al nivel de BH sobre 29.
- Pregunta 2, ¿de dónde? Placebo de momento (mismas operaciones corridas en el calendario), placebo de dirección (mismo calendario con el
  lado invertido: −bruto − costo) y exposición equivalente (largo los mismos días):

| canasta | p momento | placebo dirección/op | exposición larga/op | fuente |
|---|---|---|---|---|
| ESTIRADO_REV_K10__METALES | 0,920 | +0,087 | +0,074 | EXPOSICION |
| EXTREMO10_TEND_K10__METALES | 0,635 | −0,002 | −0,066 | EXPOSICION |
| SHOCK_REV_K5__METALES | 0,797 | +0,030 | −0,028 | EXPOSICION |
| SHOCK_REV_K10__METALES | 0,038 | −0,166 | +0,031 | ACIERTO |
| SHOCK_REV_K10__ENERGIA | 0,368 | −0,063 | −0,330 | LADO |

- Lo que sigue de la decisión: las dos `FORWARD_LO_MAS_SIMPLE` no tienen nada que seguir, porque su forma más simple (estar largo los
  mismos días) también pierde (−0,07 y −0,33 desvíos por operación). `SHOCK_REV_K10__METALES` queda como `FORWARD_REGLA`: la regla
  congelada en papel, sin tamaño. Desde el 2026-12-12 está en las reglas nuevas de `tools/forward_mensual.py`
  (`E0_T2_SHOCK_REV_K10_METALES`, nivel PISTA), así que la primera foto mensual que se tome la congela; todavía no tiene runner con
  e-proceso que la mida (se agrega al del forward cuando haya meses nuevos que leer). Con 0,9 operaciones por mes y un efecto del tamaño medido (+0,13
  desvíos netos), harían falta varios años para decidir; un p momento de 0,038 en una de cinco canastas es lo que se espera por azar
  una vez de cada cuatro tandas así. No se abre nada por esto.

Frecuencia: ESTIRADO_REV_K10__METALES 1,01 ops/mes, −0,251 R/mes (−0,250 R/op), t mensual −1,15, 41 % de meses positivos, 130 meses;
EXTREMO10_TEND_K10__METALES 2,02 ops/mes, −0,172 R/mes (−0,085 R/op), t mensual −0,50, 46 %; SHOCK_REV_K5__METALES 1,44 ops/mes,
−0,175 R/mes (−0,121 R/op), t mensual −0,82, 49 %; SHOCK_REV_K10__METALES 0,92 ops/mes, +0,258 R/mes (+0,281 R/op), t mensual +1,09,
47 %; SHOCK_REV_K10__ENERGIA 0,28 ops/mes, +0,022 R/mes (+0,078 R/op), t mensual +0,12, 44 %. El t mensual es el de la serie neta en
desvíos (la de la decisión); R/mes y R/op son descriptivos. La tenencia de 5 sesiones de SHOCK en metales (1,44 ops/mes) rinde peor por
mes que la de 10 (0,92 ops/mes): acá operar más no mejora el resultado por mes.

## Qué queda
- Lote B (24 canastas de yen y Europa): espera los datos de los cruces del yen y del CAC 40 (PR 214, cuadernos `edgelab-m1-cruces-yen-hf`
  y `edgelab-m1-indice-fra`, todavía corriendo al cerrar este lote) y una extensión del lector (minutos de Dukascopy, fronteras locales
  de Berlín y París para DAX y CAC, costos de contado). El BH definitivo se hace con las 29.
- No medido acá: las celdas por mercado de GC, SI y CL de la tanda 2 (las lee el hilo de fuentes de datos, PR 211, ronda 2); otras
  tenencias o reglas fuera de las 29 declaradas; REP (no se leyó).
