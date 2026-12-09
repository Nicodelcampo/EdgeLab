# MOTOR_ESTADOS_SALIDA: estado de dos días con salida por señal (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO — EF3 (descubrimiento en DESC A5, réplica en REP A5, todavía sin leer; HOLDOUT A5 aparte sólo si REP confirma).
Familia `MOTOR_ESTADOS_SALIDA` (padres `MOTOR_ESTADOS`, `CARRIL2_A5`). **Pruebas: 2** (H9 y H18 en REP, BH q 0,10); la nominación en
DESC es exploratoria, BH q 0,10 sobre estados × lados dentro de cada hipótesis.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `tools/motor_estados.py <correr|desc|rep> salida`. Pedido de Nico (2026-12-09): «dale con esa» (la salida por señal).
Cambio respecto a falla previa: MOTOR_ESTADOS (sin nominados en DESC, z máx 1,67) salía al cierre del día siguiente. La salida es la
de Carril 2, que sí replicó con el mismo tipo de estado: se mantiene hasta que el rebote se confirma. Cada estado se simula por separado
(una operación abierta de un estado no bloquea a otro) y el corto se mide con su propia salida. Frente al Mini-Builder y SQX (miles de firmas
sin mecanismo): 9 o 18 estados declarados, sin barrido. Frente a F-SELECTIVIDAD-INVERSA: la acción no se fija de antemano.

## Regla
- Datos, estados (H9: IBS(t−1)·IBS(t) en tercios; H18: × expansión del rango > 1,2 ATR20(t−1)) e instrumentos (ES, NQ, YM, RTY D1, roll
  ajustado por razón, costos canónicos): los de `motor_estados_20261209/PREREGISTRO.md`, sin cambios.
- Entrada: a mercado en la apertura de t+1. Stop 1,5 × ATR20(t) (el del IBS de Carril 2).
- Salida al cierre, la primera que ocurra: largo, cierre > máximo del día anterior o IBS > 0,8; corto, cierre < mínimo del día anterior o
  IBS < 0,2; tope 10 sesiones.
- Operaciones con salida en HOLDOUT o EMBARGO, o que cambian de bloque, se descartan.

## Qué se lee
- DESC: R medio por estado y lado (bootstrap por sesión), z de una cola; BH q 0,10 sobre estados × lados; si un estado nomina los dos lados,
  queda el de mayor z.
- REP (una vez): canasta de los estados nominados, R por mes.
Pregunta 1: ¿gana? Media mensual de la canasta en REP > 0, t de una cola, BH q 0,10 sobre H9 y H18 (meses no usados para elegir).
Pregunta 2: ¿de dónde? Placebo de etiquetas: 1.000 barajados del estado dentro de cada instrumento y lado (mismo lado y número de
operaciones, otro momento); p < 0,05. Controla la exposición larga de los índices.
Potencia previa: se calcula con `tools/potencia_previa.py` sobre las operaciones nominadas en DESC y se escribe en `DESC.json` antes de
`rep`; si no llega a 0,8, REP se lee como informativa.

Antecedentes: MOTOR_ESTADOS (`motor_estados_20261209/RESULTADO.md`: dirección coherente, aa +0,09 y bc +0,07 R con salida de un día, sin
nominados); Carril 2 (IBS y Turnaround Tuesday con salida por señal: REP t ≈ 6, robusto al roll).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §2 (A5, embargo), §3 (K68/K72 roll ajustado; K34 costos canónicos), §4, §10, §11.
Diagnóstico de mecanismo: perillas fijas de antemano (tercios del IBS, umbral 1,2, stop 1,5 ATR, salida de Carril 2, tope 10), sin barrido;
se publican todos los estados × lados de DESC con su n.
Frecuencia: tenencia media de 2 a 4 sesiones; con 2 a 4 estados nominados de 9 en 4 índices, ≈ 15–30 operaciones por mes. Se compara
contra H18 (más fina) por R neto por mes y meses positivos.

## Justificación económica
Un cierre en el extremo del rango deja inventario desbalanceado en los intermediarios; la reposición tarda más de un día y termina cuando el
precio supera el máximo previo (la salida de Carril 2). Dos días seguidos en un extremo distinguen agotamiento (reversión) de flujo
persistente (continuación); un día de expansión mezcla noticias con liquidaciones forzadas, que revierten distinto.

## Cómo podría refutarse
Ningún estado nominado en DESC, canasta REP ≤ 0, o no mejor que el placebo de etiquetas. En ese caso el estado de dos días no agrega a la
regla de un día de Carril 2.
