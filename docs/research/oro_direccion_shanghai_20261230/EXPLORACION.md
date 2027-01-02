# Qué decide para dónde va el oro cuando explota el volumen en Shanghái (2026-12-30)

Estado: CERRADA como regla; queda como información. Sólo DESC. Planes en `IDEAS.md`, subidos antes de medir.
Frecuencia: de 2 a 10 días por mes según la regla.
Lectura en dos preguntas: **Pregunta 1, ¿gana neto?** No: ninguna de cinco reglas pasa. **Pregunta 2, ¿de dónde sale?** La dirección se anticipa un poco, hasta las 08:15 de Nueva York, con lo que ya venían haciendo el oro, los bonos y las acciones. Los datos chinos no la dicen.

Se miraron 264 a 313 factores por momento y sus cruces: unas 66.000 pruebas entre tres momentos y dos salidas; después, 5 reglas.

## Lo que se aprendió
- **El estallido no se puede cobrar.** En 5 minutos el oro recorre 0,028 rangos y operarlo cuesta 0,034. Hasta las 08:15 hace falta acertar 57 %.
- **Hay información de verdad**, de las 02:30 de Argentina a las 08:15 de Nueva York: 204 factores pasan de t 3 contra 27 por azar, y lo elegido en una mitad de los años conserva en la otra (p 0,017). A los 120 minutos no conserva.
- **Todos juntos, aprendiendo sólo de años anteriores:** correlación 0,081 (p 0,005), acierto de 52 % en la mitad más fuerte y neto +0,004; desde 2020, +0,022. Anticipa, pero apenas empata.

## Qué factores mandan (solos, hasta las 08:15)
| Factor | t | Lectura |
|---|---|---|
| Oro en las 4, 3 y 2 horas previas | +4,0, +3,8, +3,5 | sigue |
| Dow en las 3 horas previas | −3,5 | si las acciones caen, el oro sube |
| Yen en la tarde de ayer | +3,5 | lo acompaña |
| Bono a 10 años desde las 18:00 | +3,4 | lo acompaña |

Es refugio, no China. De los ocho factores con motivo escrito pasa uno, lo que corrió el oro desde la referencia de Shanghái (t 3,0), y es casi lo mismo que seguir las horas previas. La prima china da t −1,2, el yuan +0,5, el interés abierto de Shanghái +0,5, GLD +0,2.

## Hechas regla (stop 0,5 y costo)
| Regla | Ops | Bruto | Neto | t | Sin 10 mejores días |
|---|---|---|---|---|---|
| Seguir 90 min con mucho volumen de plata en Shanghái | 227 | 0,076 | +0,040 | 1,6 | −0,012 |
| Votan dos o más | 351 | 0,046 | +0,007 | 0,3 | −0,027 |
| Seguir desde la referencia china | 1.153 | 0,028 | −0,009 | −1,0 | −0,021 |
| Al revés de las acciones | 1.192 | 0,012 | −0,026 | −2,8 | −0,036 |
| Prima china de ayer, a las 22:00 | 120 | 0,051 | +0,012 | 0,5 | −0,043 |

Decididas a otras horas todas dan menos: el momento importa. Los dos cruces que pasaban la tabla con t 4,8 y 5,1 quedaron en 1,6 y 0,5 con stop y umbral calculado sólo con el pasado.

Límites: el volumen y el precio de Shanghái son diarios; no hay velas por minuto de su bolsa. El yuan es el de la Reserva Federal, del día anterior.
Datos nuevos: `edgelab.sdk.china`. Sigue: no afinar ni gastar REP; el pronóstico puede servir para no ir en contra con otra regla de oro.
