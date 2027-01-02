# Vender la moneda antes de un desbloqueo grande: no

Estado: NO. Sólo DESC (2021 a julio de 2026). Seis pruebas fijadas y subidas antes de mirar precios; ninguna pasa.
Frecuencia: 79 operaciones en 28 meses con casos, cerca de 1,7 por mes de DESC.
Lectura en dos preguntas:
- **Pregunta 1, ¿gana neto?** No se distingue de cero: +0,52 % por operación con t 0,3. Sin las cinco mejores, −0,99 %.
- **Pregunta 2, ¿de dónde sale?** No del desbloqueo: vender la misma moneda contra BTC en una semana al azar da +0,79 % bruto contra +0,82 % (p 0,51).

Variantes: 6, más una escalera de cuatro tamaños. En % de la pata vendida, cubierta con BTC, con todos los pagos de funding y 0,30 % de costo.

| Prueba | Casos | Neto | t por mes | Bruto | Bruto al azar | p |
|---|---:|---:|---:|---:|---:|---:|
| **P1: equipo e inversores, 5 % o más, semana previa** | 79 | +0,52 | 0,3 | +0,82 | +0,79 | 0,51 |
| P2: cualquiera que reciba, 5 % o más | 132 | +1,31 | 0,9 | +1,61 | +0,43 | 0,19 |
| P3: el primero de cada moneda | 21 | +3,61 | 1,1 | +3,91 | −0,77 | 0,11 |
| P4: 1 a 5 % | 200 | +0,51 | 0,5 | +0,81 | +0,33 | 0,33 |
| P5: sólo tres días antes | 87 | −0,10 | −0,1 | +0,20 | +0,54 | 0,71 |
| P6: comprar después | 87 | −1,49 | −1,0 | −1,19 | −0,72 | 0,62 |

**Por tamaño no hay escalera:** neto +0,54 de 1 a 2 %, +0,45 de 2 a 5 %, −1,06 de 5 a 10 % y +3,56 con 10 % o más (28 casos). Ese último es el único indicio a favor y va en el sentido del estudio de afuera, pero son 28 casos y es uno de diez números mirados.

## Qué dice y qué no
- **Cola:** la peor operación perdió 79 % de la pata. Con un corto de moneda chica eso cierra una cuenta prop.
- **Alcance:** el error de P1 es de 2 %, así que sólo se vería un efecto de 4 a 5 %. No descarta uno de 1 o 2 %, pero con esta variación y esta frecuencia tampoco serviría.
- **Calendario de hoy, no el de cada fecha.** El historial de DefiLlama no está disponible desde acá. Como los arreglos posteriores sólo pueden ayudar, no cambia el cierre.
- De las 104 fechas contadas quedaron 79: el resto no llegaba a 5 millones diarios, a 30 días de vida o no tenía precio. GLMR se excluyó porque su precio de control no coincide.

**No repetir** con otra ventana, otro corte de tamaño ni por tipo de receptor. Sólo se reabre con muchos más casos de 10 % o más.

Reproducir: `python datos.py CARPETA` (dos minutos) y `python medir.py CARPETA`.
