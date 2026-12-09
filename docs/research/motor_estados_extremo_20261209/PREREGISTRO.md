# MOTOR_ESTADOS_EXTREMO: ¿la expansión o un segundo cierre extremo agregan a la reversión tras un cierre en el mínimo? (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO — EF4 de réplica (REP A5, sin leer, decide; DESC sólo descriptivo porque la pista salió de él). Familia
`MOTOR_ESTADOS_EXTREMO` (padres `MOTOR_ESTADOS_SALIDA`, `CARRIL2_A5`). **Pruebas: 2** (D1 y D2 en REP, BH q 0,10).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `tools/motor_estados_extremo.py correr → desc → commit → rep`. Pedido de Nico (2026-12-09): «sí, dale» (estados extremos con
expansión).
Cambio respecto a falla previa: MOTOR_ESTADOS y MOTOR_ESTADOS_SALIDA usaban tercios del IBS (estados diluidos) y buscaban el lado por
estado con BH sobre 18–36 celdas: nada nominado. Acá hay dos hipótesis con lado y mecanismo fijados de antemano, y se prueba sólo lo que
agregan sobre la reversión tras un cierre en el mínimo (la regla IBS de Carril 2, cuyo REP ya se vio): una diferencia dentro del mismo
evento, no un nivel. La pista (baX +0,147 R, aaX +0,104 en DESC de MOTOR_ESTADOS_SALIDA) se declara: DESC no confirma nada.

## Evento y regla
- Evento: cierre de la sesión t con IBS(t) < 0,2 en ES, NQ, YM o RTY (D1 de sesión, M1 de NT8 con roll ajustado por razón, 2008–2025-07).
- Largo a mercado en la apertura de t+1; salida al cierre cuando c > máximo previo o IBS > 0,8, tope 10 sesiones; stop 1,5 × ATR20(t);
  costos canónicos; R = neto / riesgo inicial. Sin filtro de VIX (a diferencia del IBS de Carril 2).
- Grupos: X (rango de t > 1,2 × ATR20(t−1)) contra N; LL (IBS(t−1) < 0,2) contra L1.

## Qué se lee (REP, una vez)
Pregunta 1: ¿gana? D1 = R(X) − R(N) > 0 y D2 = R(LL) − R(L1) > 0, una cola, bootstrap por sesión, BH q 0,10 sobre las dos (meses REP no
usados para elegir). Se informan también R(X) y R(LL) en nivel.
Pregunta 2: ¿de dónde? La comparación ya es contra el mismo evento (mismo lado, mismo cierre en el mínimo, otro rango o otro día previo):
controla la exposición larga y la reversión común del IBS.
Potencia previa: se calcula con `tools/potencia_previa.py` sobre las operaciones de DESC antes de `rep` y se escribe en `DESC.json`; con ≈
300–500 operaciones X en REP la diferencia detectable es ≈ 0,15 R, del orden de la pista; si la potencia no llega a 0,8, REP es informativa.

## Si confirma
- La regla «IBS < 0,2 con expansión → largo con salida de Carril 2» es candidata a pieza nueva del pozo del motor V3 y de la canasta de
  Carril 2, con pre-registro propio de su HOLDOUT A5.

Antecedentes: MOTOR_ESTADOS_SALIDA (`motor_estados_salida_20261209/RESULTADO.md`: sin nominados; pista expansión → largo +0,09 a +0,15 R);
Carril 2 (IBS: REP +0,19 R, t ≈ 1,5; DESC +0,01 a +0,02); Connors (IBS, reversión de corto plazo en índices).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §2 (A5, embargo), §3 (K68/K72 roll ajustado; K34 costos canónicos), §4, §10, §11.
Diagnóstico de mecanismo: tres perillas fijas (IBS < 0,2, expansión 1,2 ATR, stop 1,5 ATR), las de las familias previas, sin barrido; una
regla, dos cortes del mismo evento.
Frecuencia: IBS < 0,2 ocurre ≈ 15 % de las sesiones; con expansión ≈ 4–5 %: ≈ 4 operaciones X por mes en los 4 índices, ≈ 12 del evento
completo. Menos frecuencia y más calidad, por pedido de Nico. Se compara contra la regla completa (todo IBS < 0,2) por R neto por mes.

## Justificación económica
Un cierre en el mínimo de un día de rango anormalmente grande suele ser venta forzada (márgenes, rebalanceo, coberturas de opciones): los
proveedores de liquidez cobran una prima mayor por absorberla, y la reversión es más grande que tras un cierre bajo en un día normal. Dos
cierres seguidos en el mínimo acumulan inventario desbalanceado, con el mismo efecto.

## Cómo podría refutarse
D1 y D2 ≤ 0 en REP, o sin significancia tras BH: la expansión y el segundo día no agregan a la reversión del IBS. Se publica el MDE.
