# Revisión: salidas en EdgeLab y entradas que les corresponden (2026-12-05)

Estado: REVISIÓN — sin corrida ni pruebas contadas. Insumo para el pre-registro de la salida del Mini-Builder (MOTOR_PROP).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fuentes: `docs/research/FACTORES.jsonl`, `motor_mini_builder_20261204/v2/*.json`, `tools/kaggle_mini_builder/bloques_salida.py`, `FASE0.md`.

## 1. Lo que ya se sabe de las salidas (factores con evidencia)
| Factor | Estado | Qué dice | Entradas a las que aplica |
|---|---|---|---|
| F-SALIDA-TECNICA-REGALA-LA-GANANCIA | PALANCA, confirmada OOS | Salir por giro técnico (SuperTrend, recruce del VWAP, ruptura fallida) regala la ganancia; mantener hasta el cierre gana (S +0,046, W +0,121 ATR/día, 3/3 índices) | Tendencia y continuación intradía con sesgo direccional (SuperTrend, VWAP, preapertura NQ/ES). **No** en rupturas del rango nocturno (0/4 en NQ y ES) |
| F-STOP-GRANDE-FRENTE-A-FRICCION | PALANCA | Tercil de stop grande vs chico: +0,125 R neto, la mitad es fricción. Se aplica al diseñar, no como filtro después | Toda regla intradía; ORB con objetivos amplios 19/24 contra 5/18 con chicos |
| F-STOP-CORTO-ES-FRICCION | PALANCA, confirmada | Stop corto relativo a la propia regla: Δ neto −0,11 R con Δ bruto 0. Contrato fijo > riesgo constante (SOM, T, Franklin) | Todas; el sizing también es parte de la salida |
| F-VENTAJA-EN-PUNTOS-NO-ESCALA | PALANCA | Si el bruto en puntos es constante al ensanchar el stop, la ventaja es un monto fijo y ensanchar no ayuda | RQ5/RQ6: revisar antes de ensanchar |
| F-AJUSTE-FINO-NO-PAGA | PALANCA | Mover una perilla de salida a una regla que ya pasó no mejora fuera de muestra | SOM: 14 variantes, ninguna mejor que la base |
| F-R-SIN-STOP-EN-DLL | PALANCA | Sin stop la media es igual pero la cola llega a −1,6 ATR20: en prop hace falta stop de catástrofe | R AtrPhase y cualquier salida al cierre |
| F-LUCID-SIN-OVERNIGHT | PALANCA | Las props de futuros cierran a las 16:45 ET: nada multi-sesión | Todo lo de abajo que mantiene de noche |
| FASE0 de hoy | E0 | Salidas por tiempo de 2–3 h dejan un recorrido de ≈ 0,2 del stop de sesión: la fricción pesa 0,12–0,28 | Las 114 entradas externas |

Pistas vivas intradía que ya llevan su salida emparejada:
- **SOM NQ:** stop 8 × ATR14 M5, con y sin cierre a fin de día.
- **Franklin:** stop en el extremo.
- **T y R en NQ:** stop de catástrofe 0,25 × ATR20.
- **C2VZ en sesión CME:** 18:00 → 09:30, stop 0,5 ATR20.
- **RQ5 de régimen:** su banda de ruido.

En todas, la salida que funciona es **amplia y por tiempo o cierre**, no técnica.

## 2. Hallazgo sobre el Mini-Builder (corrige mi lectura de frecuencia)
Reviso las 30 firmas que eligió el motor en `motor_mini_builder_20261204/v2`.

| Índice | Compras | Salidas elegidas |
|---|---|---|
| NQ | 30/30 | 24 barras H1 (14), viernes (13), apertura del día siguiente (2), 4 barras (1) |
| ES | 28/30 | 24 barras (9), 4 barras (6), viernes (6), apertura siguiente (4), 8 barras (3), cierre del día (2) |
| YM | 29/30 | viernes (19), 24 barras (5), apertura siguiente (3), 8 barras (2), cierre del día (1) |

Lo que implica:
1. **El motor no elige reglas intradía.** Casi todo mantiene de noche: 24 barras H1 es un día entero; las otras salidas son el viernes o la
   apertura siguiente. Sólo 3 de 90 firmas cierran en el día. Además, la lectura en REP reemplazó las salidas por un trailing de 2 ATR con
   tope de 48 barras H1, también multi-sesión.
2. **Es casi todo compra.** Lo que el motor «encuentra» es exposición comprada a los índices con buen momento: TOM, Donchian, rupturas
   compradas, IBS. Las nulas (bloques de 5 días) conservan la deriva media, así que p 0,029 no es pura beta, pero sí es la misma familia
   que Carril 2 y la prima nocturna.
3. **La frecuencia de ≈ 220 operaciones por mes no es una palanca intradía.**
   - Son posiciones compradas de varios días que se superponen.
   - Expuesto a la vez, equivale a estar comprado casi siempre.
   - Mejorar cada operación un poco no se multiplica por 220. Se multiplica por la cantidad de exposiciones distintas, que es ≈ 1–3.
4. **No es operable en una prop de futuros tal como está** (F-LUCID-SIN-OVERNIGHT). En capital propio sí, pero ahí compite con Carril 2 y
   con comprar y mantener.

## 3. Entradas con su salida correspondiente (para el diseño)
| Familia de entrada | Salida que le corresponde según la evidencia | Intradía |
|---|---|---|
| Continuación o tendencia del día (SOM, SuperTrend, VWAP, preapertura, Franklin) | Mantener hasta el cierre plano, stop amplio (≥ 0,5 ATR diario u 8 ATR M5); nunca salida técnica | Sí |
| Ruptura del rango nocturno o de la apertura | Objetivo amplio y stop en el extremo opuesto; mantener al cierre **no** ayuda (0/4) | Sí |
| Reversión intradía (RQ2, fade LUXIMB) | Objetivo en el punto de reversión, stop amplio; el bruto existe pero la fricción lo come salvo stop grande | Sí, marginal |
| Calendario o estado diario (IBS, TOM, T, R, C2VZ) | De la señal al cierre de la sesión siguiente, o de las 18:00 a las 09:30 / 16:40 dentro de la sesión CME | Sólo como sesión CME |
| Momentum multi-día (Donchian, TSMOM, rupturas de 24 barras: lo que elige el Mini-Builder) | Viernes, N días | No |

## 4. Consecuencia para la prueba propuesta
La prueba que había propuesto («las mismas 30 reglas con salida de sesión») queda **mal planteada**. Esas 30 reglas son multi-día y
compradoras: forzarlas a cerrar a las 16:40 las convierte en «comprar el resto del día» y mide la deriva, no al motor.

Lo que sí tiene sentido, y lo propongo como pre-registro:
- **Mini-Builder intradía.**
  - La misma grilla de contextos y gatillos.
  - Las salidas restringidas a la sesión: cierre a las 15:55/16:40 ET y N barras sin cruzar el cierre plano.
  - Stop amplio (≥ 0,5 ATR diario) según F-STOP-GRANDE, y stop de catástrofe.
  - Elegir en DESC, evaluar en REP contra 39 nulas **y** contra «comprar a la misma hora y mantener hasta el cierre» con la misma proporción
    de compras.
- **Si no le gana a esa exposición, el motor no aporta nada intradía,** y lo intradía con evidencia queda en las piezas sueltas de §1:
  SOM, Franklin, T y R, RQ5.
