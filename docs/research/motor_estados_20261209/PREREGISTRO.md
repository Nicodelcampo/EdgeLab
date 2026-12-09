# MOTOR_ESTADOS: regla por estado de los dos días anteriores en índices D1 (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO — EF3 (descubrimiento en DESC A5, réplica en REP A5; HOLDOUT A5 sin tocar, se pre-registra aparte sólo si REP confirma).
Familia `MOTOR_ESTADOS` (padre `CARRIL2_A5`: el IBS del día es un estado de un día de Carril 2). **Pruebas: 2** (H9 y H18 en REP, BH
q 0,10); la nominación por estado en DESC es exploratoria con BH q 0,10 dentro de cada hipótesis.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `tools/motor_estados.py` (`correr` → `desc` → commit → `rep`).
Pedido de Nico (2026-12-09): «un motor que genere estrategias cada día según el comportamiento del día anterior… combinación de dos o
más días… catalogando según criterios (aa ab … cc)», y «bajemos la frecuencia dejando sólo las reglas de mejor calidad».

Cambio respecto a falla previa: frente al Mini-Builder y SQX/hobbiecode (miles de firmas sin mecanismo), acá hay 9 o 18 estados
declarados con razón económica, sin barrido de parámetros, la acción se nomina con BH y la prueba es contra el placebo de etiquetas. Frente a
F-SELECTIVIDAD-INVERSA (continuación tras día limpio, refutada), la acción por estado no se fija de antemano: sale de DESC y se confirma en
REP. Frente a F-ORB-EMA20 (stop opuesto intradía), no hay stop técnico intradía: salida al cierre con stop de 1 ATR.

## Por qué no se usa el Mini-Builder filtrado
El HOLDOUT A5 de las firmas v2 ya se leyó (−0,107 R/mes). Elegir ahora «las mejores» de ese conjunto usaría lo visto: se descarta. La
calidad se pide al motor de estados: opera sólo en los estados nominados.

## Población y espacio de eventos
- Instrumentos: ES, NQ, YM y RTY, barras D1 de sesión CME, M1 de NT8 con roll ajustado por razón (`datos_fut.barras_futuro`), 2008–2025-07.
- Evento: cada cierre de sesión con estado definido. Se consideraron y se descartan para esta versión: tres o más días (celdas con pocos
  casos), gap de apertura (no se conoce al cierre de t), volumen (no comparable entre contratos).
- Estados (causales al cierre de t):
  - IBS = (c − l)/(h − l) en tercios fijos: `a` (< 1/3, cierre abajo), `b` (medio), `c` (> 2/3, cierre arriba).
  - Expansión: rango de t > 1,2 × ATR20(t−1) → `X`; si no, `N`.
  - **H9**: IBS(t−1)·IBS(t) — 9 estados (aa … cc).
  - **H18**: H9 × expansión(t) — 18 estados.
- Acción por estado: largo, corto o sin operar. Entrada a mercado en la apertura de t+1, salida al cierre de t+1, stop 1 × ATR20(t).
  Costos canónicos (`fric_rt_pct`). R = neto / riesgo inicial.

## Qué se lee
- DESC (exploratorio): R medio del largo por estado (bootstrap por sesión), z de dos colas; nominado por BH q 0,10 con el lado del signo.
- REP (confirmatorio, una vez): canasta de los estados nominados, R por mes.
  - Pregunta 1: t unilateral de la media mensual > 0, BH q 0,10 sobre H9 y H18.
  - Pregunta 2: placebo de etiquetas, 1.000 barajados del estado dentro de cada instrumento y lado (mismo número de operaciones y mismo
    lado, otro momento); p del placebo < 0,05.
- Si una hipótesis confirma las dos preguntas: pre-registro aparte de su HOLDOUT A5 con plan de potencia.

Antecedentes: «estado de dos días / IBS» — Carril 2 (IBS, Double Seven, Turnaround Tuesday: REP t ≈ 6, robusto al roll,
`carril2_20261119/K68_SENSIBILIDAD_20261209.md`); F-SELECTIVIDAD-INVERSA (NO_REPETIR: continuación tras día limpio); F-CATALOGO-MECANISMOS-V5
(NO_REPETIR la combinación sin mecanismo); Mini-Builder (NO_REPETIR la búsqueda masiva de firmas).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §2 (A5, embargo), §3 (K68/K72 roll ajustado; K34 costos canónicos), §4, §10, §11.
Diagnóstico de mecanismo: 2 perillas fijas de antemano (tercios del IBS, umbral 1,2 de expansión), sin barrido. Número efectivo de variantes:
9 o 18 estados × 2 lados por hipótesis; se publican todos los estados de DESC, nominados o no, con su n.
Frecuencia: ≈ 21 sesiones × 4 índices = 84 operaciones posibles por mes; con 2 a 4 estados nominados de 9, ≈ 20–35 por mes. Se compara
contra la variante de 18 estados (más fina, menos operaciones) por R neto por mes y meses positivos.
Pregunta 1: ¿gana? Media mensual de la canasta en REP > 0 (meses no usados para elegir), BH sobre H9 y H18.
Pregunta 2: ¿de dónde? Placebo de etiquetas (mismo lado y número de operaciones, otro momento); la exposición larga de los índices queda
controlada porque el placebo conserva el lado.
Potencia previa: se calcula con `tools/potencia_previa.py` sobre las operaciones nominadas en DESC antes de correr `rep`, y se escribe en
`DESC.json`; si no llega a 0,8, `rep` se lee como informativa.

## Justificación económica
Un cierre en el extremo del rango deja inventario desbalanceado en los intermediarios: tras un cierre abajo (a), al día siguiente hay
reposición (reversión, el IBS de Carril 2). Dos días seguidos en el mismo extremo (aa, cc) separan agotamiento de flujo persistente. Un día
de expansión mezcla noticias con liquidaciones forzadas, que revierten distinto que un día normal.

## Cómo podría refutarse
Ningún estado nominado en DESC, o canasta REP ≤ 0, o no mejor que el placebo de etiquetas. En ese caso, la información de dos días no
agrega nada a la regla de un día (IBS) de Carril 2.
