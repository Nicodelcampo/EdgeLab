# Yen tras el pago de los importadores: en REP suma, pero no concluye (resultado, 2026-12-26)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`YEN_PAGO_REP_20261226`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `edgelab/sdk/fichas.py`, `edgelab/sdk/calendario_japon.py`, `docs/research/yen_pago_rep_20261226/verificar.py`, `docs/research/yen_pago_rep_20261226/descriptivo.py`.

**Veredicto: SIN_POTENCIA según el criterio fijado: neto 0,1305 R en REP (p 0,1205; hacía falta 0,10 o menos) contra 0,1844 en DESC. LORD++ no rechaza. Sigue como pista; no va a una cuenta.**

Lectura en dos preguntas: ¿gana? Neto positivo, sin poder afirmarlo: Sharpe 0,65, entre −0,06 y 1,29. Una sola noche deja 5,07 R; sin ella el neto baja a 0,055. ¿De dónde? Del día de pago: los otros días a la misma hora dan −0,0412 R (p placebo 0,015).

## R por operación (1 R es el stop, medio rango medio de 20 sesiones); decide sólo la fila REP
| Corte | Ops | Neto R | t | Total R | Neto sin las 3 mejores | USD por contrato |
|---|---|---|---|---|---|---|
| **REP (decide)** | 66 | 0,131 | 1,2 | 8,6 | −0,002 | 53 |
| DESC | 224 | 0,184 | 3,9 | 41,3 | 0,139 | 103 |
| REP hasta 2012 | 21 | 0,016 | 0,1 | 0,3 | −0,137 | −10 |
| REP 2013-2019 | 22 | 0,231 | 0,8 | 5,1 | −0,147 | 116 |
| REP desde 2020 | 23 | 0,139 | 1,1 | 3,2 | −0,031 | 49 |
| REP, día 25 | 38 | −0,06 | −0,6 | −2,3 | −0,164 | −33 |
| REP, último hábil | 28 | 0,388 | 1,8 | 10,9 | 0,084 | 168 |
| DESC y REP, desde 2020 | 100 | 0,143 | 2,2 | 14,3 | 0,09 | 42 |
| DESC y REP, todo | 290 | 0,172 | 3,9 | 49,9 | 0,127 | 92 |
| Todo, sin el 28-abr-2016 ni el Brexit | 288 | 0,134 | 3,8 | 38,7 | 0,113 | 69 |

## Qué se aprendió
- El control sí se repite: en DESC y en REP, a esa hora los días sin pago pierden y los de pago ganan.
- En REP el día 25 no gana (−0,06 R) y todo sale del último hábil (0,388 R). En DESC ganaban los dos. No se separa la regla por esto: sería elegir mirando REP.
- La mejor noche es el 28 de abril de 2016, último hábil de ese mes. Junto con la del Brexit pesa mucho en la historia; sin las dos, el total sigue en 0,134 R por operación.
- La versión rehecha vela por vela coincide en las 66 operaciones.

## Límites
- Potencia declarada: 0,87 con el efecto de DESC y 0,43 con la mitad. El resultado queda en el medio: no la confirma ni la descarta.
- El total de DESC y REP está inflado, porque la regla se eligió en DESC.
- Hace menos de dos operaciones por mes: corrió por una excepción de Nico al mínimo de cuatro.

## Sin medir
- HOLDOUT (sellado).
- Operación en papel o en vivo.

Frecuencia: 1,65 operaciones por mes en REP y 1,64 en DESC.
Diagnóstico de grilla: una regla fija; sin elección de parámetros en esta campaña.
K68: excluye — sesión con cambio de contrato, la siguiente y las que siguen a un hueco.
