# Discursos de la Fed: mueven el mercado a su hora, pero no dejan nada para después (2026-12-29)

Estado: EXPLORACION, sólo DESC. Plan previo: [IDEAS.md](IDEAS.md). Números: `TABLA.csv`. Código: `bajar.py`, `horas.py`, `medir.py`.
Frecuencia: 1 a 2 días por mes con discurso de peso.
Lectura en dos preguntas: ¿gana? No: cuatro de cinco pierden y la otra da +0,019 rangos netos (t 0,5). ¿De dónde sale? De nada propio: los discursos sin peso dan un bruto parecido (0,027 contra 0,036).

**Variantes miradas:** 5 reglas, una versión cada una. Mejor de cinco al azar: t 2,37.

| Regla | Días | Bruto | Costo | Neto | t neto | Control (bruto) |
|---|---:|---:|---:|---:|---:|---:|
| ANTES_DE_HABLAR | 66 | −0,006 | 0,017 | −0,024 | −0,5 | +0,029 |
| SIGUE_AL_DISCURSO | 94 | −0,032 | 0,030 | −0,062 | −2,9 | +0,020 |
| BONOS_ESCUCHAN | 87 | +0,036 | 0,017 | +0,019 | +0,5 | +0,027 |
| NOCHE_TRAS_DISCURSO | 99 | +0,006 | 0,036 | −0,031 | −1,1 | +0,019 |
| CORRIGE_AL_MERCADO | 45 | +0,018 | 0,084 | −0,065 | −1,4 | +0,014 |

- **El dato es bueno:** en los 10 minutos en que empieza un discurso con peso, ZN, ES y 6E se mueven 1,65 veces lo normal; con los demás discursos, 0,95 a 1,06. La hora y la separación por tema están bien.
- **Pero la dirección no sigue.** Tampoco hay prima por esperar el discurso, como sí la hay con las minutas.
- **Límites:** 2017 a 2026, sólo la Junta (faltan los presidentes regionales) y menos de 100 días por regla: un efecto chico no se vería. La hora es la del calendario publicado hoy, que puede haberse corregido después.
