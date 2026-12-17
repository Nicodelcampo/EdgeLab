# Pre-registro: cripto_s3_rep_20261217 (`CRIPTO_S3_REP_20261217`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF3 (réplica de una pista de DESC). `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados; no se abren en este trabajo.
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`
Pedido: Nico, 2026-12-17 — «Armá el pre-registro de la canasta cripto con S3, si es posible dale mas meses a la replica».

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar HOLDOUT ni TERMINAL; §3 costos `binance_taker` del
DESC, sin cambios; §4/#11 lectura en dos preguntas).
Antecedentes: `memoria_activa`: NO_REPETIR=[ninguno directo]; pista `F-CRIPTO-LIQUIDACION-REBOTE-1H` (PISTA_VIVA, DESC t 1,0);
`F-MESETAS-DECORRELACIONADAS-NO-RINDEN` y `F-N-DILUYE-SOLO-CON-MECANISMOS-DISTINTOS` (una canasta no agrega potencia a una pata);
`muestra_confirmacion_20261212` (más meses de réplica es la fuente de muestra que más detecta). nodos_invalidados=[ninguna].
Cambio respecto a falla previa: no es una relectura de DESC. Es la primera lectura de la réplica de S3, con la regla congelada.
Potencia previa: (`python -m edgelab potencia`) t DESC 1,0 en 39 meses, Sharpe implícito 0,55): con 19 meses, t esperado 0,70, potencia
**28 %** con el efecto entero y **18 %** con la mitad; Sharpe mínimo detectable 1,69. Con sólo los 12 meses de REP sería 23 % y 16 %.
La potencia es baja y está declarada: un nulo no refuta la pista (MDE-A1 no bloquea correr).

## Justificación económica y cómo podría refutarse

- **Mecanismo:** liquidez forzada (Brunnermeier y Pedersen 2009). En perpetuos cripto, las cascadas de liquidaciones venden a cualquier
  precio y el premio revierte en horas. S3 compra la vela de 1 h que cae más de 4 desvíos (desvío de las 72 h previas) con volumen
  3 veces la media de 72 h, en monedas del top 20 por volumen, y sale a las 6 h.
- **Cómo podría refutarse:** neto ≤ 0 en la réplica ampliada; bruto que no supera 2 × costo; o placebo de momento (misma moneda y hora,
  sin señal) que explica el bruto.

## Réplica ampliada (los meses de más)
- S3 se eligió con DESC de 2021-01 a 2026-09. Los meses de 2020 nunca entraron a su elección: los días DESC y REP de 2020 se usan como
  réplica. Antes de 2020-03 hay menos de 3 perpetuos USDT-M en el universo y no hay eventos útiles.
- Días: REP de 2021-01 a 2026-09 (12 meses) + DESC y REP de 2020-03 a 2020-10 (7 meses; 2020-04, 2020-11 y 2020-12 son HOLDOUT y el
  embargo de sus vecinos queda afuera por `a5_bloque`). Total 571 días, 19 meses. 2020-03 tiene 3 monedas; desde 2020-05, 20.
- Universo: top 20 por volumen de 30 días previos, `cripto_pit_20261127/UNIVERSO_PIT.csv` desde 2020-09 y
  `cripto_v3_2019_20261127/UNIVERSO_PIT_2019_2020.csv` antes (mismo criterio; esos meses ya se miraron para la canasta v3, no para S3).
- Riesgo declarado: 2020 tuvo el desplome de marzo y menos monedas; la lectura se reporta también por tramo (2020 y 2021–2026).

## Definición congelada
- `tools/kaggle_cripto_s3_rep_20261217.py` (VERSION `cripto_s3_rep_20261217_v1`): reusa sin cambios el cuerpo de
  `tools/kaggle_cripto_intradia.py` (VERSION `cripto_intradia_20261212_v1`) cortado a S3. No calcula ni imprime S4–S9 ni las carteras,
  así que no se mira la réplica de ninguna otra estrategia.
- Costo `binance_taker` (5 pb por lado + medio spread por ADV + impacto), nocional 10.000 USD por evento, funding incluido.
  Corre en Kaggle (klines 1 h y funding de data.binance.vision), como el DESC; cada fila se filtra por la lista de días y un assert corta
  si entra otra.

## Pruebas (2), en secuencia fija
Procedimiento de secuencia fija: P2 sólo se prueba si P1 pasa; cada una a nivel unilateral 0,10. Controla el error de familia sin
partir el nivel, así P1 conserva toda su potencia.
- **P1 — S3 en la réplica ampliada.** t de la serie diaria neta (el mismo estimador del DESC) > 1,2816 (p unilateral ≤ 0,10) y
  bruto ≥ 2 × costo. Si pasa: `REPLICA`. Si no: `NO_REPLICA` (con potencia 28 %, no refuta; la pista queda viva sin confirmar).
- **P2 — aporte al combo cripto (la canasta).** Sólo en días REP de 2021–2026 (donde hay series publicadas del combo). Alfa de S3
  sobre una aproximación del combo: regresión diaria de S3 neto sobre 0,5 × `V2_ENS_FAMILIA_NET_taker`
  (`cripto_builder_v2_20261205/SERIES_DESC_REP.csv.gz`) + 0,5 × `H4_ENS_FAMILIA_NET_taker` (`cripto_builder_4h_20261205/SERIES_DESC_REP.csv.gz`).
  Pasa si el t del intercepto > 1,2816. Declarado: la pata 4 h del combo congelado es `H4_ENS_SQUEEZE_CTRL`, cuya serie de DESC/REP
  no está publicada; la aproximación usa la familia 4 h sin control de squeeze. Esas series ya se habían visto: no es evidencia nueva
  del combo, sólo de S3.
- Si P1 y P2 pasan: `CANDIDATA_CANASTA` (S3 pasa a evaluarse como pata del combo en cuenta, con `python -m edgelab cuenta`). No se abre
  el HOLDOUT ni se toca el bloque terminal del combo en este trabajo.

K68: no aplica — perpetuos cripto, sin empalme de vencimientos.
Diagnóstico de mecanismo: no aplica — regla congelada del DESC, sin grilla.
Pregunta 1: ¿gana? t de la serie diaria neta en la réplica ampliada (P1), una cola, 0,10; y alfa sobre el combo (P2) en secuencia fija.
Pregunta 2: ¿de dónde? Bruto contra placebo de momento (misma moneda, misma hora, sin señal, 20 sorteos por evento, primeros 400
eventos, como en el DESC) y desglose por tramo 2020 / 2021–2026.
Frecuencia: en DESC fueron 36,3 eventos por mes (+29,9 pb netos por evento, +1.113 pb por mes sobre el nocional). Se esperan ~30–36 por
mes en 2021–2026 y menos en 2020 (menos monedas); unos 600 eventos en total.
Episodios: se reporta el número de eventos por tramo y por mes; un mes sin eventos cuenta como cero.

## Nota antes de correr (2026-12-17)
Corregido en la herramienta, antes de lanzar y sin ningún resultado visto: el resumen final se recalculaba después del bucle del DESC y
perdía el placebo de momento y el número de símbolos; ahora se conservan, y el desglose por tramo informa sus meses. No cambia la regla,
los días, el universo ni el costo.

## Corrida (2026-12-17)
Autorizada por Nico en chat («Si, lanzala en Kaggle»). Cuaderno `nicobuttaro/edgelab-cripto-s3-rep-20261217` v1 (kernel 152906530),
con internet, texto generado por `python tools/kaggle_cripto_s3_rep_20261217.py` en el commit 12437b227. Se lee una sola vez.
