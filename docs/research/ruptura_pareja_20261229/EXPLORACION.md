# Una ruptura pareja nueva en el Nasdaq: sin T ni ORB_NQ abiertas, pierde (2026-12-29)

Estado: EXPLORACION, sólo DESC. Plan previo: [IDEAS.md](IDEAS.md). Código: `medir.py`, `indagar.py`.
Frecuencia: 1 a 6 días por mes según la versión; SEGUNDO_INTENTO, 3.
Lectura en dos preguntas: ¿gana? Ninguna de las ocho pasa; la mejor da +0,005 rangos netos. ¿De dónde sale lo que hay? De los mismos días que ya operan T y ORB_NQ.

**Variantes miradas:** 8 escritas antes, en 4 mercados, y 10 vecinos de una después. Mejor de ocho al azar: t 2,47.

| Versión, en NQ | Ops | Bruto | Costo | Neto | Desde 2018 | Sin llegada pareja (bruto) | Neto sin T ni ORB_NQ abiertas |
|---|---:|---:|---:|---:|---:|---:|---:|
| DIA_TARDE | 781 | +0,014 | 0,032 | −0,018 | +0,012 | −0,014 | −0,067 |
| MEDIODIA | 626 | +0,009 | 0,031 | −0,022 | +0,013 | +0,005 | −0,067 |
| AYER | 317 | +0,038 | 0,033 | +0,005 | +0,022 | −0,013 | −0,016 |
| SEMANA | 205 | +0,001 | 0,033 | −0,032 | −0,052 | −0,006 | −0,099 |
| NOCHE | 340 | +0,003 | 0,031 | −0,028 | +0,039 | −0,009 | −0,116 |
| **SEGUNDO_INTENTO** | 477 | +0,035 | 0,033 | +0,002 | **+0,067** | −0,015 | −0,063 |
| EUROPA | 824 | −0,002 | 0,034 | −0,035 | −0,003 | −0,009 | −0,035 |
| EUROPA_LARGA | 808 | +0,003 | 0,033 | −0,031 | +0,013 | +0,007 | −0,031 |

## Qué se aprende
- **La llegada pareja vuelve a separar** en siete de las ocho versiones en NQ, pero acá sólo lleva el bruto hasta el costo.
- **Lo que gana no es romper: es el día.** En las seis versiones de Nueva York, 60 a 75 % de las veces T u ORB_NQ ya están abiertas para el mismo lado. Cuando no lo están, las seis pierden (−0,016 a −0,116).
- **De madrugada no hay nada,** aunque ahí sí sería otra apuesta.

## SEGUNDO_INTENTO, revisado
- Desde 2018 gana +0,067 (t 2,8), los diez vecinos dan entre +0,021 y +0,068; antes de 2018 pierde −0,047. En los cuatro índices juntos, +0,024.
- Al lado de T y ORB_NQ el Sharpe pasa de 2,26 a 2,34 si queda entera y **baja a 2,19 si queda la mitad**. Es más tamaño en la misma apuesta.
- Desde 2018, con T u ORB_NQ abiertas +0,083 (172 operaciones); sola −0,021 (32).

**Control de futuro:** alterando los precios desde las 13:00, 0 operaciones distintas de 110.

**Cierre:** no seguir buscando una pata aparte entre las rupturas del Nasdaq.
