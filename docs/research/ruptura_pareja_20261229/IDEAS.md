# Una ruptura del Nasdaq que pide llegada pareja desde el diseño (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC.

**De dónde sale:** T, ORB_NQ y RUPTURA_PREVIA ganan más cuando el precio llega parejo a la entrada ([estudio](../orden_en_pedazos_20261229/EXPLORACION.md)). Las tres entran casi siempre antes de las 11:00: para que sea otra apuesta, ésta opera después o de madrugada.
**Quién está obligado:** la orden grande que se viene ejecutando desde temprano sigue; al romper un extremo visible se suman los stops de los que estaban en contra, que tienen que salir a mercado.
**PAREJO** (igual que antes, sin tocar): desde el comienzo de la ventana hasta la entrada, movimiento a favor, arriba del 60 % de su historia y con avance sobre recorrido arriba del 60 %. Umbrales de las 250 sesiones previas de cada mercado y hora.
**Todas igual:** primer cierre de 5 minutos fuera del nivel; entrada en el minuto siguiente; stop 0,4 rangos, el de ORB_NQ; salida 15:55; una por día.

| # | Regla | Nivel que se rompe | Entradas | Parejo desde |
|---|---|---|---|---|
| 1 | DIA_TARDE | Extremo del día hasta las 12:00 | 12:00 a 14:30 | 09:30 |
| 2 | MEDIODIA | Rango de 11:30 a 13:00 | 13:00 a 14:30 | 09:30 |
| 3 | AYER | Extremo de la sesión regular de ayer | 11:00 a 14:30 | 09:30 |
| 4 | SEMANA | Extremo de las cinco sesiones regulares previas | 11:00 a 14:30 | 09:30 |
| 5 | NOCHE | Extremo de la noche (18:00 a 09:30) | 11:00 a 14:30 | 09:30 |
| 6 | SEGUNDO_INTENTO | Rango de la primera hora, después de haberlo roto y vuelto adentro | 11:00 a 14:30 | 09:30 |
| 7 | EUROPA | Rango de Asia (18:00 a 03:00); sale 09:25 | 03:30 a 07:00 | 03:00 |
| 8 | EUROPA_LARGA | Lo mismo, sale 15:55 | 03:30 a 07:00 | 03:00 |

**Control:** la misma ruptura sin llegada pareja.
**Decide el Nasdaq;** ES, YM y RTY se miran para saber si la conducta es general.
**Qué tiene que pasar, en NQ:** bruto mayor que el costo; neto t 2,5 o más; antes y después de 2018 a favor; más que su control; bruto sobre el 95 % del mejor de ocho al azar. Además, que gane cuando T y ORB_NQ no están abiertas para el mismo lado: si no, es la misma apuesta.
