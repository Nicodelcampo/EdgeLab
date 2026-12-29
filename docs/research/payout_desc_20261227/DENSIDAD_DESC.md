# Cuándo cambia de signo la segunda visita

Estado: EXPLORACION. Tanda 11 · Seis futuros · DESC de 2008 a septiembre de 2026.

**La pista más útil es la interacción entre volumen y dirección de la mañana.** En una zona de volumen moderadamente bajo con una pared adelante, la segunda visita hacia el máximo de volumen tendió a retroceder tras mañanas direccionales y a avanzar tras mañanas laterales. El intervalo de volumen surgió de explorar los datos. Requiere una prueba independiente.

## 1. Qué pasa si quitamos la pared

Mantuvimos la mañana direccional, el vacío y el primer intento que cruzó o alcanzó al menos la mitad antes de retroceder. La siguiente franja en el sentido de entrada define el frente. Las cifras son anchos de zona firmados según ese sentido. Un voto por fecha dentro de cada grupo.

| Volumen frontal relativo | Casos | Minuto 3 | Minuto 10 | Cambio de 3 a 10 |
|---|---:|---:|---:|---:|
| Menor que 0,5 | 355 | +0,007 | +0,043 | +0,035 |
| De 0,5 a menos de 1,5 | 467 | −0,036 | −0,088 | −0,052 |
| Desde 1,5 | 30 | +0,301 | +1,185 | +0,884 |

Las 822 observaciones sin pared son 491 fechas. Juntas dan −0,072 a diez minutos. Las medias por subgrupo no se suman porque hay fechas compartidas. Con pared se reprodujeron exactamente los 30 casos anteriores. Los 24 sin máximo de volumen inmediatamente contiguo dieron +1,241.

Entre los 12 que empezaron perdiendo con pared, el cambio posterior fue +0,651 y el avance final +0,179. Los otros 18 avanzaron +1,039 adicionales y terminaron en +1,856. **El recorrido más grande vino de los que ya estaban en cero o ganando al minuto tres.** Clasificar así exige esperar al tercer minuto. No se puede usar esa información al inicio.

El cambio de 3 a 10 superó al control normal emparejado en +0,707. Quitando las cinco mejores diferencias quedó −0,044. Penalizar además discrepancias de permanencia y distancia al máximo dio +1,072 pero la permanencia media siguió desbalanceada, 0,358 frente a 0,996. La explicación por volumen sigue abierta. El rango medio relativo de cinco minutos fue 0,884 frente a 0,969. Al asignar el volumen al precio típico de cada vela, 21 de los 30 conservaron vacío y pared y dieron +1,064 a diez minutos. Ninguno de los 30 tenía delta de entrada conciliado. No hubo confirmación por ticks.

## 2. Una ampliación posible

Al revisar franjas de un cuarto del volumen medio apareció una alternativa. Conservar el vacío y exigir al frente al menos el promedio, incluyendo la pared. El resto de los requisitos sigue igual.

| Muestra | Casos | Fechas | A 10 min | Sin 5 mejores fechas |
|---|---:|---:|---:|---:|
| Antes de 2020 | 82 | 73 | +0,458 | +0,225 |
| Desde 2020 | 55 | 53 | +0,432 | +0,065 |

Los 42 casos recientes añadidos por sí solos dan +0,134 y caen a −0,287 al recortar. Tras primer rechazo superficial, la definición ampliada da apenas +0,017 y +0,029 respectivamente. La ampliación depende en parte de la muestra original.

## 3. La franja vecina invierte el resultado

En el corte posterior de volumen desde 0,50 hasta menos de 0,75, con pared desde 1,5 y hacia el máximo, agrupamos cruces y ambos tipos de rechazo inicial. El avance reciente tras mañana direccional fue negativo tanto con primer contacto profundo o cruce (−0,827) como con rechazo superficial (−0,998).

| Mañana | Período | Casos | Avance a 10 min | Diferencia con control |
|---|---|---:|---:|---:|
| Direccional | Antes de 2020 | 88 | −0,270 | −0,101 |
| Direccional | Desde 2020 | 61 | −0,836 | −0,882 |
| Lateral | Antes de 2020 | 83 | +0,309 | +0,450 |
| Lateral | Desde 2020 | 31 | +0,531 | +0,611 |

El control usa volumen de 0,75 a menos de 1,5 con igual contexto, mercado, hora de reloj, sentido, época y categoría de profundidad. Se resta la media de controles disponibles por estrato y se promedia por fecha del evento. Tuvieron control 82, 60, 83 y 31 casos respectivamente. Hay solapamiento potencial de fechas y reutilización de controles. Las seis medias por mercado fueron negativas en el grupo direccional reciente, con apenas 4 a 16 casos por mercado. Al quitar sus cinco peores fechas en conjunto quedó −0,465. Las épocas estuvieron disponibles al elegir el corte.

## 4. Decisión para la canasta

En los 46 meses recientes de DESC, las tres ramas aportan 55, 61 y 31 eventos. Incluso sumando sin descontar coincidencias serían **3,20 eventos por mes** y unos 45 en 14 meses extrapolados, por debajo de cuatro al mes y de la referencia de 100. No se midió potencia. No hay simulación de órdenes, costos ni resultado neto. REP y HOLDOUT siguen reservados.

La siguiente prueba útil es variar la posición de los bordes del perfil manteniendo fijas las reglas y comparar los mismos instantes. Si el cambio de signo desaparece con un desplazamiento pequeño de las franjas, conviene descartar la separación antes de buscar más frecuencia.

## Diseño y reproducción

ES, NQ, YM, RTY, GC y CL. Exclusión de ventanas de cambio de contrato de PARED9. Perfil de 09:30 a 11:29 de Nueva York en 16 franjas iguales repartiendo volumen M1 uniformemente por tick de cada vela. Mañana direccional si el desplazamiento absoluto alcanza medio rango. Lateral agrupa el resto. Vacío con volumen positivo menor a la mitad del promedio. Primera entrada por cierre desde franja contigua desde 11:30 y primera nueva entrada del mismo lado al menos diez minutos después, hasta 15:44. Puede haber contactos intermedios. El primer cierre fuera durante diez minutos determina cruce o rechazo. Los casos aún dentro se separan. El avance compara cierres con el cierre de la segunda señal.

Densidad y memoria se fijaron antes de correr. Luego se revisaron contextos, precio típico, bordes y controles. Para el contraste base se igualaron mercado, época, sentido, categoría frontal y desenlace inicial en otra fecha dentro de una hora, minimizando distancia horaria, profundidad y logaritmo del rango relativo. El ajuste añade distancia logarítmica de permanencia y penaliza diferencias de distancia al máximo.

Con PARED9.parquet local y M1_DIR configurado ejecutar densidad11.py, contrastes11.py, contexto11.py y borde11.py en orden. Los archivos VISITAS11, EVENTOS11 y PARES11 contienen los casos. DENSIDAD11, CONTEXTO11, BORDES11, VECINOS11, INVERSION11 y PLACEBO11 contienen los resúmenes.
