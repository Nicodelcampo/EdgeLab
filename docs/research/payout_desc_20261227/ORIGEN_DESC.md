# La señal depende de dónde empieza cada franja

Estado: EXPLORACION. Tanda 12 · Sólo DESC · ES, NQ, YM, RTY, GC y CL.

**Descartar las tres reglas para la canasta actual.** Dos invierten su signo al desplazar la cuadrícula. La tercera conserva el signo agregado, pero pierde consistencia reciente y el recorrido de la unión de perfiles queda por debajo del costo de los micros.

## Repetición desde cero

El perfil matinal de 16 franjas de la tanda 11 conservó el rango total y todo el volumen M1. Se desplazaron los 15 bordes interiores un cuarto de ancho hacia precios menores o mayores. Las dos franjas externas absorben el cambio. Se reconstruyeron las visitas en cada perfil. Con desplazamiento cero se replicaron las 400 observaciones originales, incluidos los avances individuales.

| Segunda entrada hacia el máximo | −¼ | Original | +¼ |
|---|---:|---:|---:|
| A · Vacío, mañana direccional | −0,098 | +0,447 | −0,246 |
| B · Volumen moderado, direccional | −0,052 | −0,500 | −0,245 |
| C · Volumen moderado, lateral | −0,258 | +0,371 | −0,088 |

Avance medio a diez minutos en anchos, positivo hacia el máximo. Cada fecha pesa igual. A exige volumen entre cero y media vez el promedio, frente al menos promedio y primer contacto profundo o cruce. B y C exigen volumen desde 0,50 hasta menos de 0,75, frente desde 1,50 y primer intento resuelto. La mañana es direccional con desplazamiento absoluto de al menos medio rango de 09:30 a 11:29 NY. Tras la primera visita adyacente de la tarde se toma la primera repetición del mismo lado al menos diez minutos después, hasta 15:44. Se excluyen ventanas de cambio de contrato.

| Rama | Casos originales | Misma clasificación −¼ / +¼ | Misma señal exacta −¼ / +¼ |
|---|---:|---:|---:|
| A | 137 | 33 / 42 | 9 / 9 |
| B | 149 | 19 / 26 | 8 / 15 |
| C | 114 | 13 / 8 | 6 / 3 |

La clasificación comprueba volumen, frente y dirección al cierre original sin imponer una nueva visita. La señal exacta requiere además misma rama, mercado, fecha, minuto y sentido con la secuencia completa. La pérdida de coincidencia mezcla cambios de clasificación y de momento de entrada. No permite atribuir la diferencia exclusivamente al volumen.

En B, desde 2020 los avances fueron +0,289, −0,836 y −0,495. En fechas sin ninguna de las 400 señales originales, las dos grillas desplazadas dieron −0,215 y −0,232 en todo DESC. Es una pista de reversión sensible a la época.

## ¿Cubre costos la reversión?

Diagnóstico posterior sobre la única rama que conservó signo en ambos desplazamientos del histórico completo. Se toma la primera señal B de cualquiera de las tres grillas, con sentido contrario a la entrada observada. Se consolidan coincidencias y se separan operaciones del mismo mercado diez minutos. Entrada a la apertura siguiente y salida al cierre del décimo minuto. Sin stop. Un micro equivalente por señal usando precios del futuro principal y fricción base de edgelab.costos. Es una aproximación que también aplica los multiplicadores actuales a períodos anteriores a la existencia de algunos micros. No simula una cuenta prop.

| Período | Operaciones | Bruto USD | Costo USD | Neto USD | Control neto USD |
|---|---:|---:|---:|---:|---:|
| Antes de 2020 | 261 | 0,97 | 4,78 | −3,81 | −4,65 |
| Desde 2020 | 168 | 3,32 | 4,67 | −1,36 | −4,81 |

Medias por operación, redondeadas por separado. El control aplica el mismo lado, contrato, hora y duración a otras sesiones DESC elegibles del mismo año con mañana direccional del mismo signo. Usa el año completo como referencia descriptiva. El diferencial reciente fue +3,45 USD frente al control y el saldo neto acumulado fue −227,78 USD en 135 fechas. Hubo 3,65 operaciones por mes en 46 meses, unas 51 proyectadas en 14 meses. Falla costo y frecuencia. No se abrió REP ni HOLDOUT y no se enviaron órdenes.

## Qué conservar

Conservar el contraste con el reloj y evitar optimizar el origen. La siguiente hipótesis debería definir la densidad a partir del precio observado con ventanas móviles y contrastar contra tiempo de permanencia, sin depender del cruce de un borde fijo. La prueba actual no confirma una ventaja ejecutable.

## Auditoría

Con M1_DIR y los CSV de la tanda 11, ejecutar origen12.py, comparar12.py y union12.py. EVENTOS12.csv registra los eventos. ORIGEN12.csv reúne 33 cortes solapados, con signo invertido para B sólo en favorable y firmado_sin5. MICROS12.csv contiene las 429 operaciones simuladas y COSTO12.csv presenta 14 resúmenes. Los controles y las fechas nuevas siguen dentro de DESC.
