# Qué recuerda un vacío de volumen

Estado: EXPLORACION. Tanda 10 · ES, NQ, YM, RTY, GC y CL · Sólo DESC entre 2008 y septiembre de 2026.

**El segundo intento merece atención si el primero atravesó el vacío o alcanzó su mitad antes de retroceder.** La ventaja aparente se diluye desde el tercero. Con el criterio más estricto hubo apenas 13 casos recientes. Mantener en investigación.

## El primer intento separa los resultados

De 501 señales espaciadas al menos diez minutos por mercado y día, 167 fueron iniciales, dos abrieron otra zona y 332 repitieron la misma. Hubo 128 segundas señales. En tres el precio había quedado dentro al terminar el primer horizonte y se analizaron aparte.

| Primer intento | Segunda señal | Avance a 10 min | Sin 5 mejores fechas | Cruce |
|---|---:|---:|---:|---:|
| Atravesó | 34 | +0,611 | +0,138 | 38,2 % |
| Rechazo profundo | 28 | +0,579 | +0,031 | 42,9 % |
| Rechazo superficial | 63 | −0,035 | −0,203 | 23,4 % |

Agrupé los dos primeros desenlaces después de ver su similitud. En esas 62 fechas el avance fue +0,223 a tres minutos y +0,597 a diez, con 39 fechas positivas. Antes de 2020 dio +0,578 y desde 2020 +0,620. En el tramo reciente queda −0,016 al quitar las cinco mejores fechas. Desde la tercera señal hubo 81 casos en 34 fechas con media +0,031 y mediana −0,280.

## Qué cambia al exigir la primera visita observada

Volví al historial de entradas adyacentes de la tarde, incluyendo las que llegan desde el otro lado. Tomé la primera por zona y la siguiente del mismo sentido al menos diez minutos después. Exigí dirección hacia el máximo de volumen desde la primera. Pueden existir contactos intermedios. Esta selección se superpone con la anterior.

| Con primer intento profundo o cruce | Casos | 3 min | 10 min | Cruce |
|---|---:|---:|---:|---:|
| Vacío | 30 | +0,301 | +1,185 | 11 de 30 |
| Zona normal emparejada | 30 | −0,187 | −0,011 | 10 de 30 |

El vacío superó al control en 21 pares. Diferencia media +1,195 y +0,402 sin las cinco mejores diferencias. Tras rechazo superficial la diferencia fue +0,011 en 34 pares. Cada control procede de otra fecha del mismo mercado, sentido, época y desenlace inicial, dentro de 60 minutos de la hora de la señal. Se minimizó la suma de diferencias de hora en horas, profundidad de entrada y logaritmo del rango medio de cinco velas en anchos. Se permite reutilización. Las fechas y la volatilidad pueden diferir.

La magnitud del avance destaca más que la frecuencia de cruce. Incluso en los 19 vacíos cuya primera salida no fue favorable o que quedaron dentro, el avance pasó de −0,139 a +0,535 entre minutos tres y diez. Esta partición usa información futura y sólo describe el recorrido. El avance de los 30 casos fue +1,060 antes de 2020 y +1,348 después, frente a −0,484 y +0,608 en controles. Al retirar un mercado por vez quedó entre +1,082 y +1,268.

## Volumen, tiempo y esfuerzo

Al exigir también permanencia inferior a media normal, 25 vacíos dieron +1,143 frente a −0,022 en 31 zonas de volumen normal con igual requisito de permanencia. Son grupos sin emparejar. La permanencia se aproxima repartiendo cada minuto por los precios de su rango. Quedan sólo cinco vacíos con mayor permanencia. Todavía cuesta separar ambos factores.

En las 332 repeticiones, menor esfuerzo que al inicio dio +0,341 frente a +0,199. El esfuerzo divide el volumen medio de tres minutos relativo a los quince anteriores por el desplazamiento absoluto de tres minutos en anchos, con mínimo de un tick. El desplazamiento igual o mayor dio +0,374 frente a +0,147. Menor volumen relativo por sí solo dio +0,208 frente a +0,384. No agregaría un filtro de volumen decreciente.

## Alcance y siguiente prueba

Perfil fijo de 09:30 a 11:29 de Nueva York en 16 franjas iguales, volumen M1 uniforme por tick de cada vela. Mañana con desplazamiento absoluto de al menos medio rango. Entrada por cierre desde la franja contigua hacia el máximo de volumen entre 11:30 y 15:44. Volumen del vacío positivo e inferior a media vez el promedio, normal entre 0,5 inclusive y 1,5 exclusivo, pared siguiente desde 1,5. Se excluyeron ventanas de cambio de contrato. El primer cierre fuera en diez minutos define cruce o rechazo. La profundidad incluye el cierre de entrada y los cierres internos hasta la primera salida. Avance firmado desde el cierre de señal en anchos de zona, un voto por fecha, sin simulación de ejecución ni costos.

Los 13 eventos estrictos desde 2020 en 46 meses DESC equivalen a 0,28 al mes y unos cuatro en 14 meses por simple extrapolación. Incluso las 28 segundas señales de la definición amplia dan 0,61 al mes. Ambas quedan lejos de cuatro por mes y de la referencia de 100 operaciones. Sin prueba de potencia ni rentabilidad neta. REP y HOLDOUT reservados.

Próxima hipótesis para ampliar la muestra sin elegir umbrales por retorno. Medir si la profundidad inicial predice la recuperación entre minutos tres y diez en todos los niveles de densidad frontal, incluyendo los que carecen de pared. Comparar por permanencia y volatilidad. Verificar con transacciones reales si el vacío estimado existía en los casos disponibles.

## Reproducción

Con PARED9.parquet local, ejecutar memoria10.py y luego trayectoria10.py. MEMORIA10.csv registra 94 filas de diagnóstico y TRAYECTORIA10.csv otras 45. Incluyen cortes superpuestos. En las filas de diferencia, paso representa diferencia de proporciones. Los límites li y ls son aproximaciones descriptivas agrupadas por mes sin ajuste por selección ni reutilización de controles. REENTRADAS10.csv y PARES10.csv permiten auditar los casos.
