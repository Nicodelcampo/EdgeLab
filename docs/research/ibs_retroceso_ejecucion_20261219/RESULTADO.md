# El retroceso de 0,25 U del IBS de sesión siguiente sobrevive al fill límite realista: casi no pierde operaciones (resultado, 2026-12-19)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IBS_RETROCESO_EJECUCION_20261219`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/ibs_retroceso_ejecucion_20261219.py`.

**Veredicto: REPLICA: con fill «atraviesa» (límite al tick, un tick más allá) el neto queda en 0,2193 R en DESC (contra 0,2273 con «toca») y 0,215 R en REP (t 1,49, p 0,0523).**

Lectura en dos preguntas: ¿gana? Sí, igual que con el fill optimista: bruto 0,278 R contra costo 0,0587 de micros, neto adverso 0,1999, 4,41 operaciones por mes, plana de noche. En REP, neto 0,215 R con 177 operaciones. ¿De dónde? De la señal IBS, no del fill: la misma compra en días sin señal deja −0,1046 R (p de placebo 0,0025). El fill realista sólo saca 9 de 631 operaciones en DESC (a 1,1 R cada una: hay selección adversa, pero chica) y 0 de 177 en REP: un retroceso de 0,25 U es profundo y, cuando llega, casi siempre atraviesa el límite por más de un tick.

## R por operación (1 R = desvío de 120 sesiones 09:30–15:55)
| Fill | Bloque | Ops | Bruto | Costo | Neto | Neto adverso | t mensual | p | p placebo |
|---|---|---|---|---|---|---|---|---|---|
| atraviesa | DESC | 622 | 0,278 | 0,0587 | 0,2193 | 0,1999 | 2,9 | 0,0035 | 0,0025 |
| toca (lente) | DESC | 631 | 0,2865 | 0,0592 | 0,2273 | 0,2077 | 3,06 | 0,0026 | 0,0025 |
| atraviesa | REP | 177 | 0,2677 | 0,0528 | 0,215 | 0,1978 | 1,49 | 0,0523 | 0,0025 |
| toca (lente) | REP | 177 | 0,2637 | 0,0528 | 0,2109 | 0,1938 | 1,46 | 0,0552 | 0,0025 |

## Qué se aprendió
- La entrada RETROCESO_025U de la lente IBS no vivía del fill optimista: con «atraviesa» pierde 1,4 % de las operaciones en DESC y ninguna en REP.
- La selección adversa existe (las operaciones perdidas son de las mejores) pero cuesta ≈ 0,008 R por operación.
- Queda como la pata intradía apta para props con mejor evidencia del repo: plana de noche, ≈ 4,5 operaciones por mes, REP con el tamaño de DESC.

## Límites
- Fill con velas M1: el «atraviesa» usa el mínimo de la vela, no ticks; la cola dentro del tick no se modela.
- REP ya se había leído con «toca» (lente): esta es una re-medición de ejecución de la misma regla, sin elección.
- El HOLDOUT A5 de Carril 2 contiene estos días: no es una muestra limpia; la confirmación es forward.
- Sin stop: el riesgo intradía de cola en una cuenta prop se mide aparte (límite diario).

## Sin medir
- Fill con ticks reales (cola dentro del tick).
- Efecto en la probabilidad de pasar una evaluación prop con límite diario.

Frecuencia: 4,41 operaciones por mes en cuatro índices (micros), una sesión cada una, plana de noche.
Diagnóstico de grilla: una regla congelada en dos ejecuciones, sin grilla.
Episodios: RETROCESO_025U_ATRAVIESA: media +0.218 (n 799); sin los 3 peores meses +0.278; sin los 3 mejores +0.167; peores {'201802': -17.94, '200712': -10.65, '201803': -8.47}; mejores {'201106': 10.62, '200708': 13.02, '201108': 24.03}.
K68: excluye — sesión con empalme o par de sesiones no contiguas afuera (como la lente).
