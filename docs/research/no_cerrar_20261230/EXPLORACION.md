# No cerrar a las 15:55: sostener las diez poco trabajadas no agrega nada propio (2026-12-30)

Estado: EXPLORACION, sólo DESC; REP y HOLDOUT no se leyeron. Motivo y criterio subidos antes de medir en [IDEAS.md](IDEAS.md).
Frecuencia: la misma de cada regla, 1 a 7 días por mes.
Lectura en dos preguntas: Pregunta 1, sostener no pasa el criterio en ningún grupo. Pregunta 2, lo poco que suman las que devuelven sale de comprar en días de sobreventa, que es la familia IBS ya leída.

**Cuánto se miró:** 2 cambios en 2 grupos (las cuatro pruebas), con 4 plazos vecinos; después, 9 cortes de CIERRE.

El tramo agregado va de 15:55 a 15:55 del día siguiente, sin costo nuevo y ya sin lo que ese mercado hizo en promedio ese año.

| Prueba | Tramo (rangos) | t | ¿Pasa? (t 2,5) |
|---|---:|---:|---|
| Devuelven, sostener todo | +0,021 | 1,1 | No |
| Devuelven, sólo las que ganan | −0,006 | −0,2 | No |
| Siguen (momentum), sostener todo | −0,015 | −0,6 | No |
| Siguen (momentum), sólo las que ganan | −0,017 | −0,6 | No |

## Lo que se aprendió
- **El momentum del día termina con el día.** En las seis juntas el tramo siguiente da cero a cualquier plazo, y a 5 sesiones va en contra (−0,088). La ganancia llega tarde, pero no sigue al otro día: cerrar a las 15:55 está bien.
- **Quedarse sólo con las ganadoras no ayuda.** En las que devuelven pagan más las que venían perdiendo (+0,054, t 1,9).
- **Las que devuelven mejoran a 2, 3 y 5 sesiones** (+0,055 a +0,096, t 2,1 a 2,2), pero con el t por mes, porque esos tramos se pisan, queda en 1,8 a 2,0. Sale de CIERRE y SOBREVENTA.
- **CIERRE a 3 sesiones (+0,143) es la sobreventa con otro nombre.** Las compras en día de sobreventa dan +0,228; las compras de los demás días, +0,020; las ventas ganan enteras +0,028 y sin sus diez mejores días −0,142.
- ENERGIA y JAPON sostenidas pierden o dan cero.

## Error corregido
La primera tabla promediaba la operación entera sólo con las que llegaban vivas a las 15:55: dejaba afuera las que tocaron el stop y daba +0,161 con t 6 a las de momentum. Con todas da +0,024 (t 1,1). El tramo agregado, que es lo que decide, no cambiaba. Queda `edgelab.sdk.tanda.entera`, que exige todas las operaciones, con prueba.

**Qué sigue:** las diez quedan cerradas de día y de varios días. En swing, comprar la caída de los índices ya está en el Núcleo (IBS_US2); otra pata tiene que salir de otra cosa.
