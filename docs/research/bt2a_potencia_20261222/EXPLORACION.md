# BigTrap2Absorption en el borde del área de valor, con más potencia

Estado: CERRADO (exploración, sólo DESC; REP y HOLDOUT sin leer)
Fecha: 2026-12-22

Pista de origen: +0,19 y +0,18 ATR netos a 60 min en el borde (`../value_area_absorcion_20261222/`). Venía casi toda del NQ.

## Cómo se sumó potencia
- 10 mercados de futuros con ticks (NQ, ES, YM, RTY, GC, 6E, 6J, 6B, ZB, MBT), con la vela ajustada por geometría, sin mirar retornos.
- Una versión "núcleo" sin la exigencia de 3 a 1 apilado: fuera del NQ el indicador original casi no da señales.
- Control más fino: todas las velas M1 en el mismo borde, lado y distancia, con o sin señal.
- El borde solo, sin señal, en M1 desde 2008 (NQ, ES, YM, RTY).

Cuenta: 4 configuraciones por 2 ventanas (día y noche), a 60 min; los otros horizontes y grupos son descriptivos. El núcleo se agregó tras ver la cantidad de señales y un resultado de GC con 27 casos.

## Qué dio (60 min, 9:31-15:00, ATR de 5 min)
| Configuración 90/200 | señales | neto | exceso sobre estar en el borde sin señal |
|---|---|---|---|
| Original, NQ | 1.383 | +0,37 (t 2,0) | +0,02 (t 0,1) |
| Original, sin NQ | 288 | -0,15 | -0,02 (t -0,1) |
| Núcleo, NQ | 2.908 | +0,28 (t 1,8) | 0,00 (t 0,0) |
| Núcleo, sin NQ | 902 | -0,09 | +0,07 (t 0,5) |

- **La señal no agrega nada.** Lo que ganaba en NQ era estar en el borde en esos meses.
- **El borde tampoco gana.** NQ sin señal, bruto: +0,005 (2008-17), +0,023 (2018-21), +0,010 (2022 a julio de 2025), +0,121 (julio de 2025 a julio de 2026, t neto 0,6). Neto negativo salvo el último año.
- ES 2022 a julio de 2025 da bruto +0,22 y neto +0,03 (t 0,4); no se repite en los otros períodos ni índices.

## Límites
- El efecto mínimo detectable del exceso es 0,36 ATR en el núcleo sin NQ y 0,41 en NQ: no se descarta uno chico, pero no pagaría costos fuera del NQ.
- En 6E, 6J, 6B y ZB el costo es 0,7 a 1,9 ATR de 5 min: a este horizonte no son operables.
- `correr.py` se ejecuta en Kaggle armado con `value_area/`; `rapido.py` coincide exacto con el indicador canónico en 6 pruebas.

## Qué sigue
No repetir BigTrap2Absorption en el área de valor. Para cualquier señal en un nivel, comparar primero contra estar en el nivel sin señal.
