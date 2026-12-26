# «9AM CR Model» (@massimotsr): barrida de la vela de las 8 y vuelta

Exploración, sólo DESC, 2006-2026. Se probó como **una sola familia**, según el documento que pasó Nico. Stop detrás de la barrida; si una vela toca stop y objetivo, cuenta el stop.

**Veredicto: no.** En bruto da casi cero y el costo se lleva entre 0,4 y 0,8 veces el riesgo por operación.

| Entrada (objetivo: extremo opuesto) | NQ: acierta | NQ bruto | NQ neto | NQ neto desde 2020 | Cinco índices, bruto | neto |
|---|---|---|---|---|---|---|
| D, cierra de vuelta en el rango (control) | 29 % | +0,02 R | −0,66 R | −0,18 R | +0,01 | −0,70 |
| A, cierra sobre la última vela contraria | 32 % | +0,05 | −0,48 | −0,07 | +0,01 | −0,54 |
| B, orden en el order block | 26 % | +0,23 | −0,56 | +0,12 (t 1,1) | +0,16 | −0,64 |
| C, hueco invertido | 37 % | +0,04 | −0,36 | −0,07 | +0,03 | −0,38 |

Promete 71,3 % de aciertos. Al extremo opuesto acierta entre 26 % y 37 %; a mitad de rango, 51 % como mucho.

## Los controles que pedía el documento
- **¿Es especial la vela de las 8?** No. Con la de las 7, A y B dan lo mismo o más (B: 0,247 contra 0,229).
- **¿Sirve la confirmación?** Un poco de bruto, nunca suficiente para el costo.
- **¿El order block?** Su bruto es sobre todo **relleno ideal**: si el precio tiene que atravesar la orden y no sólo tocarla, en NQ baja de 0,229 a 0,102 y en ES de 0,164 a −0,032. Con stops de tamaño normal es 0,005.
- **¿El nivel mayor?** (extremo de ayer, de la noche o hueco de 1 hora) En NQ ayuda: A 0,104 contra −0,067. En los cinco índices casi nada: 0,023 contra −0,024.
- **¿Seguir la ruptura?** Tampoco: bruto entre −0,07 y +0,03.
- **La mejor celda:** NQ, order block, con nivel y sesgo, desde 2020: +0,515 R (184 ops, t 2,1); con relleno exigente +0,419 (t 1,6). **En ES la misma celda da −0,476.** Una celda buena entre más de 100, sin apoyo en su mercado gemelo: no se sigue.

## Cuenta y límites
51 variantes (3 horas × 4 entradas × 4 objetivos, más 3 de seguir la ruptura) en 5 mercados, más filtros de nivel y sesgo. El sesgo es la media de 20 sesiones.
No se midieron el retest tardío (E), los huecos de 4 horas, los parciales ni los días de dato por separado. Ninguno cambia el problema de fondo: el bruto es unas 0,003 veces el rango diario y el costo, varias veces más.
Coincide con el antecedente `F-PRERANGO-0812`.
