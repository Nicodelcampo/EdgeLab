# NYO_RUPTURA: la ruptura comprada en la apertura de Nueva York, como una sola hipótesis, en ES y YM (pre-registro, 2026-12-03)

Estado: PRE-REGISTRO — EF2 exploratorio, sólo meses DESC de A5 (M1 de NT8 2008–2026-09, cortado antes de la apertura del holdout).
Familia nueva `NYO_RUPTURA` (padre `MINI_BUILDER`). **Pruebas:** 2 (ES, YM), familia BH q 0,10.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-03): pasos 1–5 tras el Mini-Builder v2; éste es el paso 2.
- Módulo: `tools/nyo_ruptura_20261203.py`.

Cambio respecto a falla previa: el Mini-Builder v2 (F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO) no rechazó esta regla; la ahogó la
corrección por 6.930 pruebas. Acá es una sola regla congelada, en dos activos que la grilla no minó, contra un control que quita la tendencia
del índice. Las familias de ruptura previas (HFT_RUPTURA, ORB, PRERANGE) usan otro rango (de la sesión o del rango previo a la apertura) y
otra ejecución.

Antecedentes:
- `python tools/antecedentes.py "ruptura de rango comprada apertura de Nueva York barras horarias breakout ES YM"`: familias de ruptura
  intradía (HFT_RUPTURA, PRERANGE_ZONAS_ES, ORB) con otra definición del rango; T de FundedSync (apertura) con su propio mecanismo.
- Origen: `docs/research/mini_builder_m1nt8_nq_v2/MINI_BUILDER_RESULTADOS.md` (mejor celda en NQ, t 4,62 contra la media del placebo con
  tendencia, q 0,50 tras BH sobre 6.930).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K27: potencia declarada abajo; K34: costos canónicos de `edgelab/costos.py`; K40: stop al nivel; K58: hora de Nueva York;
- holdout A5 y TERMINAL sin leer; NQ sólo como referencia descriptiva (ya minado), fuera de la familia BH.

Potencia previa: OPS_NQ_REFERENCIA.csv: 2.9 ops/mes, R/op +0.095, sd 1.42, n para decidir 1380, 482.5 meses → NO: tarda 482.5 meses en
decidir (> 60): opera demasiado poco para su efecto (información por mes 0.0128); subir frecuencia (canasta, más instrumentos, otra
temporalidad) antes de abrir (K27).
- Frecuencia sin retornos (`FRECUENCIA.json`): ≈ 960 señales en 144 meses DESC por activo (6,7/mes) antes de quitar solapadas; en NQ
  quedaron 704 operaciones no solapadas.
- Con n ≈ 700 por activo, sd 1,4 y el efecto absoluto de NQ (+0,095 R), la potencia de la media sola es ≈ 0,45 por activo; la del contraste
  es menor. Es EF2: un nulo no mata la familia, y la regla no va a forward sin canasta (el plazo de decisión de 480 meses lo descarta sola).

Diagnóstico de mecanismo: sin grilla; una celda congelada (lookback 24 barras H1, horas 9–11, stop 1,5 × ATR20, objetivo 3 × ATR20,
24 barras). Episodios: R por mes y por año, meses positivos y peor mes.

## Prueba (una por activo, ES y YM)
- Barras H1 en hora de Nueva York (todas las horas de Globex), sello = apertura de la barra.
- Señal: al cierre de una barra que abre a las 9, 10 u 11, cierre > máximo de las 24 barras H1 previas.
- Entrada a la apertura de la barra siguiente; stop 1,5 × ATR20 (media simple del rango verdadero H1), objetivo 3 × ATR20, salida al cierre
  de la barra 24. Stop primero si ambos caen en la misma barra. Una posición a la vez.
- R neto = (salida − entrada − fricción canónica) / (1,5 × ATR20).
- Control: las barras 9–11 que NO rompen, con la misma ejecución, una posición a la vez.
- Estadístico: media(R señal) − media(R control), una cola; errores estándar agrupados por día. BH q 0,10 sobre ES y YM.

## Cómo se lee
- **Pasa BH y la media de la señal es > 0** → candidata: va a la réplica (REP de A5) con la regla congelada, una lectura por familia.
- **No pasa** → la ventaja de NQ no transfiere como regla sola; queda registrada sin potencia para cerrar la familia.
- Pase lo que pase, no se ajusta ningún parámetro mirando estos resultados.

## Justificación económica
En la primera hora y media de la sesión regular entra el flujo institucional del día (órdenes de apertura, cobertura de opciones de 0DTE,
fondos que ejecutan con VWAP). Una ruptura del rango del último día en ese momento indica demanda nueva que tarda en absorberse: el precio
sigue en la dirección de la ruptura durante horas (momentum intradía de Gao, Han, Li y Zhou 2018; Baltussen, Da y Soebhag 2021 sobre la
cobertura gamma).

## Cómo podría refutarse
- Contraste ≤ 0 en ES y YM: la ruptura no aporta sobre comprar a la misma hora (lo de NQ era la tendencia del índice o selección).
- Contraste > 0 pero media neta ≤ 0: la información existe y la fricción se la come.
