# ¿La devolución de 15:30 a 15:50 agrega algo sobre PÁNICO e IBS?

**Respuesta: algo, no lo suficiente para darla por propia.** Conserva cerca de dos tercios de su ganancia, pero sin los días de PÁNICO e IBS queda en +0,042 ATR netos con t 1,4. Sólo DESC; 2 variantes de la señal, ambas escritas antes de medir. La regla ya venía elegida entre 234, así que todo p de acá es optimista.

| ATR netos por operación | Operaciones | Neto | t (suma por día) |
|---|---:|---:|---:|
| Todas (NQ, ES, YM, RTY) | 1.602 | +0,072 | 2,6 |
| En días de PÁNICO (17 %) | 278 | +0,202 | 2,3 |
| Sin PÁNICO ni IBS | 1.144 | +0,042 | 1,4 |
| Con la señal promediada, sin PÁNICO ni IBS | 1.110 | +0,039 | 1,3 |

- **Correlación diaria:** 0,28 con PÁNICO y 0,15 con IBS_US2. Descontadas las dos, queda 67 % de la ganancia (t 1,9; promediada 64 %, t 1,7).
- **Cartera a riesgo parejo:** PÁNICO + IBS da Sharpe 0,77; con la tercera, 0,95 (p de no mejorar 0,06; promediada 0,93 y 0,10).
- **No es sólo estar comprado:** cambiando cada día por otro del mismo estado, con iguales índices y lados, el azar da cerca de cero (p 0,0005).
- **Sirve de marca dentro de PÁNICO:** comprar de 09:31 a 15:55 en un día de PÁNICO sin esta señal deja +0,028 (t 0,4); con la señal, +0,202. Pista mirada después, sobre 113 días.

**Control:** PÁNICO reconstruido da +0,185, t 3,1 y Sharpe 0,86; lo publicado, +0,165, 3,1 y 0,93. Tiene un motivo de miedo menos (la prima del QQQ).
**IBS_US2** se mide sobre los futuros YM y RTY, no sobre los ETF.

**Sigue:** papel con la señal promediada, anotando si el día es de PÁNICO. No gastar REP. No sumar su riesgo al de PÁNICO como si fueran apuestas separadas.

**Hecho (2026-12-24):** Nico aprobó papel sin dinero. Regla congelada en `edgelab/live_swing/devuelve_cierre.py`: señal promediada y un solo umbral de 0,14 ATR para los cuatro índices (los de cada uno daban 0,136 a 0,139). Reproduce las operaciones de acá con diferencia cero: neto NQ +0,103, ES +0,053, YM +0,061, RTY +0,080.

**Corrección (2026-12-25):** la IBS de la tabla usa el rango de la sesión desde las 18:00; la que pasó HOLDOUT usa el de 09:30 a 15:55. Con la confirmada (`viz/curvas_intradia.py`), PÁNICO + IBS da Sharpe mensual 1,26 y sumar la devolución lo deja en 1,25: **no mejora el Sharpe de la cartera**, sólo baja la peor caída de 17,5 a 15,1 %. Sin los días de PÁNICO ni IBS, 0,41.

**Aclaración (2026-12-25):** el +0,028 de PÁNICO sólo de día es de los días sin señal de devolución; con todos los días da +0,090 (t 1,7), según `s2i_reversion_20261224`.
