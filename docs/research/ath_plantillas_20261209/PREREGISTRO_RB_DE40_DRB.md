# RB-DE40 y Daily Range Breakout USDJPY — reglas congeladas (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO. 2 pruebas nuevas. Familia `ATH_PLANTILLAS`. Etapa EF2 (DESC nomina, REP confirma; HOLDOUT A5 no se toca).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Las dos últimas plantillas oficiales de AlgoTradingHub sin medir (texto leído hoy: ids 26280 y 26269, cuenta nueva de Nico).
- Ya medida en esta familia: RB-USDJPY (rango 03–06 servidor) REFUTADA por placebo de hora (+0,071 vs +0,069 R).

Antecedentes: «ruptura de rango intradía OCO» — RB-USDJPY (RESULTADO_RB_USDJPY.md, 2026-12-11), F-REELS-20261108 (rango de Londres en oro −0,05 R).
Cambio respecto a falla previa: DE40 es otro activo (nunca medido); DRB-USDJPY usa rango de 6 h y hora de Bucarest. Como RB-USDJPY
mostró que la hora no importa, el placebo de hora al azar es la prueba central: la regla tiene que superarlo.
Potencia previa: ~20 ops/mes → ≈ 1.500 en DESC 2016–2026-09 con sd ≈ 1 R → MDE ≈ 0,07 R.
Diagnóstico de mecanismo: placebo de hora (300 réplicas, mismo esquema con la hora del rango al azar).
Frecuencia: ~20 ops/mes cada una.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4 sin selección; K60 sólo meses DESC y REP.
- Costos de CFD sin fuente canónica: ESTIMADOS declarados (abajo); spread medido en el dato (bid/ask).
K68: excluye — no se usa código de Carril 2.
Pregunta 1: ¿gana en REP (meses no usados para elegir) con LECTURA-A1?
Pregunta 2: placebo de hora (la ventana de la plantilla vs cualquier ventana de igual largo).

## Reglas (texto fuente traducido)
- **RB-DE40 (DEUIDXEUR CFD Dukascopy, 2016–2026-09):** hora servidor = NY + 7 h. Rango = máximo/mínimo bid de las velas M1 08:00–10:59
  servidor (180 velas). A las 11:00 buy stop en el máximo (llena con ask ≥ máximo), sell stop en el mínimo (bid ≤ mínimo), OCO, stop en el
  lado opuesto, sin objetivo; órdenes vencen y posición se cierra a las 18:00 servidor. R = ancho del rango.
  Costos estimados: base 1,0 punto por viaje (slippage 0,5 por pata, comisión 0), adverso 2,0.
- **DRB-USDJPY (CFD Dukascopy bid/ask, 2016–2026-09):** hora Europe/Bucharest. Rango = máximo/mínimo bid de las 6 velas H1 que abren
  00:00–05:00 (lectura declarada de `priceRange(6)[1]` al cierre de la vela de las 05:00). Órdenes desde 06:00 hasta 21:00 Bucarest,
  OCO, stop en el lado opuesto, cierre a las 21:00. Una operación por día. R = ancho del rango. Costos: los de RB-USDJPY (1,1 / 1,8 pip).
- Llenados en M1: con hueco a la apertura; ambos lados en la misma vela = pérdida; stop tocado en la vela de entrada = stop (conservador).
- Nominación: BH q 0,10 sobre las 2 en DESC; REP sólo para las nominadas y que superen al placebo.

## Justificación económica
Las rupturas de rango tras un período de acumulación (pre-apertura europea en el DAX; sesión asiática en USDJPY) capturan el flujo de
la apertura siguiente; la ganancia viene de la asimetría stop = rango vs. tendencia de la sesión.

## Cómo podría refutarse
R neto ≤ 0 o p ≥ BH en DESC; placebo de hora igual o mejor (la ventana no importa); en REP NO_GANA.
