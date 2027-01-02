# ¿Qué hay detrás del doble pico? (escrito antes de medir)

Pedido de Nico, 2026-12-27: «hay un efecto más grande y con nuestra definición sólo vimos un poco»; más operaciones, más R, más activos y operable en prop. Sólo DESC. **Operable en prop:** futuros del CME (o su CFD), una sola sesión, plana a las 16:30 de Nueva York, con stop y costo real.

## Explicaciones que compiten
1. **Órdenes de stop juntas.** Quien vendió en cada techo tiene el stop justo arriba. Muchos techos de distintos días en la misma franja son muchas compras obligadas. Predice: importan los **techos** por delante al subir (pisos al bajar), no los pisos viejos que quedaron arriba; crece con la cantidad y con los días distintos; la ganancia aparece **después de cruzar**.
2. **Zona aceptada.** El precio pasó mucho tiempo ahí. Predice: da igual techo que piso, adelante que atrás; alcanza con el tiempo a ese precio.
3. **Mercado comprimido.** Hay picos cerca porque el rango viene angosto. Predice: controlando por el rango de los últimos días, los picos no agregan nada.
4. **Lugar en el rango.** Predice: alcanza con la distancia al máximo de 5, 15 o 40 sesiones.
5. **Aire después de los picos.** Predice: importa que haya picos cerca y nada más lejos.

## Vuelta 1: medir el fenómeno crudo
Todos los mercados (16 futuros; aparte, divisas al contado) y todas las horas en punto, de 19:00 a 14:00. En cada punto: movimiento desde las 18:00 y de la última hora; techos y pisos arriba y abajo por antigüedad (hoy, 1–5, 6–15 y 16–40 sesiones) y distancia; tiempo a ese precio; rangos previos; distancia a extremos. Resultado: lo que sigue, hasta las 16:30, en rangos medios (ATR), bruto y sin stop.
- **Deciden los 14 futuros sin oro ni plata.** El oro y la plata eligieron la pista; se muestran aparte.
- Una explicación gana si su medida ordena el resultado en esos 14 (t por día de 2 o más), en años impares y pares, y le quita efecto a las otras al ponerlas juntas.
- Las divisas al contado quedan para comprobar.

## Vuelta 2: la regla
Se arma con lo que gane la vuelta 1, se elige en años impares y se lee en los pares. Pasa con neto positivo, t de 1,65 o más y al menos 6 operaciones por mes entre todos los mercados. Se prueban stops y entradas para subir el R sólo sobre la señal que haya pasado.

## Umbrales por activo (Nico, antes de ver resultados)
«Por las características de cada activo puede ser necesario cambiar los umbrales. Ya nos pasó trasladando T.»
- **Vuelta 1 sin umbrales:** cada medida se convierte en su lugar dentro del mismo activo y hora (de 0 a 1). Así el oro y el bono se comparan contra sí mismos.
- **Vuelta 2, tres maneras de fijar el umbral:** (a) el mismo para todos; (b) percentil propio del activo y la hora; (c) cada activo elige el suyo en años impares. Se leen en años pares. La (c) sólo vale si le gana a la (b): elegir por activo también agrega suerte.

## Después de la vuelta 1 y antes de seguir
Lo visto: los picos de atrás ordenan igual que los de adelante, y el rango de 15 sesiones dividido por el rango medio (cuánto se desplazó el mercado) ordena en las tres familias con el mismo signo. **Hipótesis nueva: mercado trabado.** Tres semanas sin ir a ningún lado y el movimiento de la noche sigue; después de una tendencia, no. El doble pico sería una medida indirecta.
- **Duelo:** cada medida contra el resultado, sacándole antes lo que explica la otra. Si los picos no agregan nada sobre «trabado», queda «trabado».
- **Forma:** rango/ATR de 5 a 60 sesiones; eficiencia (camino neto sobre recorrido); tamaño reciente de los días; si la tendencia venía a favor o en contra. Se busca una meseta, no el mejor número.

## Vuelta 2: la regla (escrita antes de medirla)
**Trabado** = promedio de seis lugares: rango/ATR y eficiencia de 10, 15 y 20 sesiones (toda la meseta, sin elegir una). **Zona** = promedio de los lugares de picos adelante y atrás de 6 a 15 sesiones y tiempo a ese precio. Los lugares usan sólo días anteriores del mismo activo (y hora).
**Regla:** a una hora fija de la madrugada, si está trabado y la noche ya se movió, seguirla hasta las 16:30. Grilla: 9 horas (00 a 08) × trabado en el 20, 33 o 50 % más bajo × movimiento en el 33, 50 o 67 % más alto = 81, con y sin zona.
**Umbrales:** comunes en ATR, percentil propio, y elegidos por activo en años impares. Se comparan en años pares.
**Control:** la misma regla con el mercado destrabado (mismo activo, hora y movimiento).

## Vuelta 3: amplitud (escrita después de ver que por operación gana y por día no)
**Hipótesis:** la noche que sigue es la de un motivo común (varios mercados se mueven mucho a la vez); el movimiento de uno solo es ruido y vuelve. **Medida:** promedio del lugar del movimiento de los *otros* mercados a la misma fecha y hora (mínimo 5). Se mira junto con trabado, en los tres grupos. Decide: que ordene en los 14 futuros y también en divisas, en años impares y pares.
El t pasa a calcularse sobre la suma de cada día (lo que cobra una cuenta), no sobre el promedio del día.

## Vuelta 4: sistema para prop (escrito antes de medirlo)
Por activo y día, **una** entrada: la primera hora en punto de 00:00 a 08:00 en que se cumple trabado + noche movida + amplitud. A favor de la noche, plana 16:30, con stop en ATR recorrido minuto a minuto y costo por hora.
- **Activos:** sólo los futuros con costo de hasta 0,05 ATR (se decide por costo, no por resultado).
- **Cortes** con datos anteriores del mismo activo y hora. Grilla de 48: trabado 25/33/50 %, movimiento 50/67 %, amplitud 50/67 %, stop 0,3/0,5/0,75/sin.
- **Elección** en años impares por t de la suma diaria; lectura en pares. Los pares ya se vieron en la vuelta 3 por tercios: no son vírgenes. La prueba limpia sería REP.
- **Umbrales:** (a) comunes en ATR, (b) percentil propio, (c) cada activo elige el suyo en impares.
- **Controles:** destrabado con lo demás igual; trabado con movimiento solitario; ir en contra; entrar 5 minutos tarde.

## Vuelta 5: más R (escrita antes de medirla)
Base fija: lo elegido en impares (trabado 25 %, movimiento 50 %, amplitud 33 %). Se cambia una cosa por vez; se elige en impares y se lee en pares.
- **Stop y salida:** 0,2 / 0,3 / 0,4 / 0,5 / 0,75; stop que sigue los pisos o techos de 15 minutos; objetivo a 1 y 1,5 ATR. Se informa en R (neto dividido por el stop).
- **Hora:** 19 a 23, 00 a 03, 04 a 08, 09 a 13, y todo junto.
- **Más exigente:** trabado 15 %, movimiento 67 y 80 %, amplitud 20 %.
- **Rumbo de la familia:** la mayoría de la familia se mueve para el mismo lado, o no.
- **Cuántas por día:** las 1, 2, 3 o 5 primeras señales.
- **Azar:** mezclar entre días el estado «trabado» de cada activo (en bloques de 20 sesiones) y repetir la elección de 48. **Control de futuro:** arruinar los precios desde la entrada no puede cambiar ninguna señal.
