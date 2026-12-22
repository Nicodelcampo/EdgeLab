# IBS con entrada en giro: en REP no conserva ni el retorno ni la ventaja de riesgo (resultado, 2026-12-21)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IBS_GIRO_REP_20261222`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `edgelab/sdk/fichas.py`, `edgelab/sdk/disparadores.py`.

**Veredicto: SIN_POTENCIA. La primaria pasa de 0,1532 R (Sharpe 0,95) en DESC a 0,0368 R (Sharpe 0,13, p 0,4253) en REP; LORD++ no rechaza (nivel 0,003607974489558189). La mejora de riesgo tampoco se sostiene: su caída máxima en REP no es menor que la de una sola entrada.**

Lectura en dos preguntas: ¿gana? No se puede afirmar. En REP queda en 0,0368 R netos por operación, indistinguible de cero. Entrar a ciegas rinde más en esos mismos meses (0,1381 R, Sharpe 0,55). ¿De dónde? Los días de IBS siguen siendo mejores que los demás (p placebo 0,0798 con giro, 0,0075 a ciegas): lo poco que queda viene de la señal IBS, no del giro. Esperar el giro deja afuera los días que suben sin caer antes y no evitó agosto de 2015.

## DESC y REP
| Regla | DESC neto R | DESC Sharpe | REP ops | REP neto R | REP Sharpe | REP p | REP p placebo |
|---|---|---|---|---|---|---|---|
| Giro (primaria) | 0,1532 | 0,95 | 142 | 0,0368 | 0,13 | 0,4253 | 0,0798 |
| Reentrada ciega | 0,1242 | 0,73 | 224 | 0,1381 | 0,55 | 0,1457 | 0,0075 |
| Una entrada, stop 1,5 ATR | 0,0708 | 0,62 | 224 | 0,0822 | 0,53 | 0,1598 | 0,0075 |

## Riesgo, 1 R por día entre los 4 índices (RIESGO.json)
| Regla | DESC caída máx | REP caída máx | REP peor mes | REP total R |
|---|---|---|---|---|
| Giro (primaria) | 2.53 | 5.12 | -3.73 | 1.31 |
| Reentrada ciega | 8.9 | 5.85 | -4.86 | 7.73 |
| Una entrada, stop 1,5 ATR | 7.26 | 3.91 | -2.04 | 4.6 |

## Qué se aprendió
- Los 704 ensayos con q casi cero de DESC no protegieron: la meseta de vecinos comparte los mismos días y no es evidencia independiente.
- El peor mes es agosto de 2015 en las dos reglas con reentradas: tres stops por día en los cuatro índices a la vez.
- La señal IBS por sesión sigue a favor en REP con entrada simple, como en las lecturas anteriores; no es evidencia nueva.

## Límites
- 42 meses de REP; la potencia era 0,73 con el efecto de DESC y 0,37 con la mitad: no descarta un efecto chico.
- Los cuatro índices son casi una sola apuesta.
- REP ya estaba leído para la señal base.

## Sin medir
- Los otros disparadores de Antigravity (VWAP, falla de rango, mezcla de tres).
- HOLDOUT (sellado).

Frecuencia: 4,15 operaciones por mes en DESC y 3,46 en REP, sumando los 4 índices.
Diagnóstico de grilla: tres reglas fijas declaradas; sin elección de parámetros en esta campaña.
K68: excluye — la sesión con empalme y la siguiente quedan afuera.
