# Cuando habla la Fed: discursos con hora anunciada (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC.

**Por qué:** las reglas de la Fed conservaron 46 % afuera, de lo mejor del repo, pero operan 1 a 3 días por mes. Se midieron comunicado, minutas y testimonio; **nunca los discursos**.
**Dato nuevo:** `DISCURSOS.csv`, 693 discursos y testimonios de la Junta con hora y título, del calendario público de la Fed, 2017-03 a 2026-09. No trae a los presidentes regionales.
**Quién está obligado:** quien tiene posiciones atadas a la tasa no puede quedarse igual después de una pista nueva sobre ella; las ajusta en horas, y en el día siguiente quien opera otros husos.
**Con peso:** habla quien preside la Fed, o el título trata de política monetaria. **Control:** los demás discursos (pagos, supervisión, comunidad), a las mismas horas y con las mismas personas.
Se excluyen los días de comunicado y los testimonios (ya medidos).

| # | Regla | Qué se hace | Mercados |
|---|---|---|---|
| 1 | ANTES_DE_HABLAR | Comprar a las 09:31 y salir 1 minuto antes del discurso (10:30 a 15:00). Es la prima de las minutas llevada a los discursos | 4 índices |
| 2 | SIGUE_AL_DISCURSO | 60 minutos después de empezar (de 08:00 a 14:00), seguir lo que hizo el mercado desde que empezó, hasta las 15:55 | 4 índices, ZN, GC, 6E |
| 3 | BONOS_ESCUCHAN | Lo mismo, pero en índices y con el signo del bono: si ZN subió, comprar | 4 índices |
| 4 | NOCHE_TRAS_DISCURSO | Igual a SIGUE_FED: 18:30 a 08:20, a favor de lo que hizo entre el discurso y las 15:55 | GC, SI, HG, 6E, 6B |
| 5 | CORRIGE_AL_MERCADO | Quien habla suele enfriar lo exagerado: si en los 5 días previos ZN se movió más de 1 rango diario, desde el inicio del discurso ir en contra en ZN, hasta las 15:55 | ZN |

**Qué tiene que pasar:** bruto mayor que el costo; neto t 2,5 o más; las dos mitades de años a favor; más que su control; bruto sobre el 95 % del mejor de cinco al azar. Con menos de 100 días en DESC, a lo sumo queda como pista.
