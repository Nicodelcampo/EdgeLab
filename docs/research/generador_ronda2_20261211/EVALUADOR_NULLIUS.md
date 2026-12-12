# Protocolo de Nullius contra el de EdgeLab, y qué se suma (2026-12-11)

Fuente: resumen de un tercero sobre los «Null Tests» de Nullius Research, pegado por Nico el 2026-12-11. Fuente no verificada: se usa
como lista de ideas y de controles, no como evidencia.

## Qué ya tiene EdgeLab y qué no

| Control de Nullius | En EdgeLab | Estado |
|---|---|---|
| Reglas antes de los datos | pre-registro con hash, registro global | ya está (más estricto) |
| Costos en cada operación | `costos.py`, R neto | ya está |
| 10.000 corridas al azar con los mismos stops y objetivos, percentil 95 | placebo de dirección y de momento con el mismo lado (LECTURA-A1, pregunta 2) | ya está; EdgeLab además separa «¿gana?» de «¿de dónde?» |
| Control correcto (largo al azar en mercado alcista) | placebo de momento con el mismo lado | ya está |
| N ≥ 100 | MDE publicado; ahora potencia antes de gastar la REP (asignador) | ya está, y sube con este trabajo |
| Fuera de muestra / pre-período | A5 intercalado, REP, forward; 4/5 sub-bloques | ya está (más estricto que un pre-período) |
| Slippage doble | escenario «adverso» de `costos.py` (2 ticks por pata), G3 «sin colapso en adverso» | ya está |
| Contra comprar y mantener | exposición equivalente más simple (LECTURA-A1) | ya está |
| **Concentración: sin el 5 % mejor, sin los 5 mejores días** | no está en la lectura | **medido abajo** |

## Concentración, medida (`tools/sim_concentracion_20261211.py`, `sim_concentracion.json`)

Simulación sintética, 600 operaciones, 1.000 réplicas por celda, cuatro formas de pago (normal, colas t3, stop 1 R / objetivo 3 R,
stop 1 R / objetivo 1 R) y un mundo con días de noticia (1 % de los días con salto de ±6 R que pega a todas las operaciones del día).
No usa datos de mercado y no cuenta en el registro. No usé las tablas del banco plantado porque contienen filas fuera de DESC y la
regla de esta tarea es no leerlas; el hilo del banco puede repetirlo sobre sus tablas filtradas.

Potencia a 0,10 R por operación (falso con efecto 0 entre paréntesis):

| forma | media vs control p95 (Nullius y EdgeLab) | + «sin el 5 % mejor > 0» (Nullius) | media recortada vs control recortado |
|---|---|---|---|
| normal | 0,75 (0,054) | 0,41 (0,008) | 0,73 (0,053) |
| normal con noticias | 0,53 (0,039) | 0,26 (0,003) | **0,60** (0,039) |
| colas t3 | 0,79 (0,049) | 0,34 (0,000) | **0,86** (0,051) |
| t3 con noticias | 0,63 (0,051) | 0,20 (0,000) | **0,76** (0,040) |
| stop 1 / objetivo 3 | 0,37 (0,040) | 0,21 (0,018) | 0,37 (0,040) |
| stop 1 / objetivo 1 | 0,78 (0,043) | 0,78 (0,043) | 0,74 (0,043) |

«Sin los 5 mejores días > 0» no cambia nada con 600 operaciones (igual a la media en todas las celdas).

Lectura:
- La regla de Nullius tal cual («si sin el 5 % mejor pierde, es frágil») **corta la potencia a la mitad** y no hace falta para el
  falso, que ya está en 5 % con el control correcto. Penaliza justo a las reglas de objetivo amplio, donde el 5 % mejor ES la ventaja.
- Lo que sí sirve es la misma idea comparada con el control: la **media sin el 5 % mejor contra el control recortado igual**. Mantiene
  el falso en el nivel y gana 7 a 13 puntos de potencia cuando hay colas o días de noticia; pierde 2 a 4 puntos con pagos acotados.

## Decisión (aplicada en esta rama como regla del pre-registro, no como enmienda)

1. La concentración se publica siempre en la pregunta 2 («¿de dónde?»): fracción del neto en el 5 % mejor y en los 5 mejores días.
   No mata: clasifica.
2. El estadístico de la pregunta 1 se declara en el pre-registro, antes de la REP, según la forma medida en DESC: si la curtosis en
   exceso de los pagos en DESC supera 3 o hay días de noticia en el calendario de la familia, media recortada al 5 % contra el placebo
   recortado igual; si no, la media. Es una sola prueba por familia: no suma multiplicidad.
3. No se adopta «sin el 5 % mejor > 0» como compuerta.

Por qué no hace falta enmienda: LECTURA-A1 fija «GANA = pasa BH» sobre la familia y deja el estadístico al pre-registro; esto elige el
estadístico antes de mirar y con la misma tasa de falsos.

Qué cambiaría esto: si en el banco plantado con tablas reales (sólo DESC) la recortada pierde potencia frente a la media en la mayoría
de las familias, vuelve a ser la media por defecto.

## Las estrategias que pasaron en Nullius, contra el registro

| Nullius | En EdgeLab | Decisión |
|---|---|---|
| Cutler RSI(3) QQQ, RSI(2) pullback SPX, Triple RSI SPY, 3 días rojos | misma familia que `F-CONNORS-INDICES-SQX` (PISTA_VIVA: reversión corta D1 en índices, mirada en 2012 → 2026-09) | No se prueba otra vez en datos ya mirados: una copia no confirmaría nada. Va al forward como UNA hipótesis de familia con canasta de índices (ES, NQ, YM, RTY) y variantes prespecificadas. |
| Noise-Area Momentum NQ | `F-RQ5-REGIMEN-*` y `F-ROBOQUANT-BRUTO-SIN-NETO` (banda de ruido de Zarattini, ya medida) | Nada nuevo; Nullius es una confirmación externa del bruto y de su fragilidad. |
| NASDAQ 5 min breakout | `orb_5min` en `no_repetir.json` | No repetir. |
| Previous-Day Sweep NQ | `ruptura_dia_previo`, `F-PRERANGO-0812`, `F-ATH-LOTE2-REFUTADAS` (TJR sweep) | No repetir. |

Lo único que la lista de Nullius aporta como hipótesis es reforzar el prior de la reversión corta diaria en índices, que ya está viva
y espera el forward. Su aporte real es al evaluador (arriba).
