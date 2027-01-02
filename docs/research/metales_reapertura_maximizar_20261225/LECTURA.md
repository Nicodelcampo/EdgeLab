# Metales de la reapertura: sacarle la mayor ganancia neta sin sobreajustar

Estado: EXPLORACION, sólo días DESC.
Escrito el 2026-12-25 antes de medir. Parte de `futuros_flujos_hora_fija_20261225` y `metales_reapertura_afuera_20261225`.

## Base (no se toca)
Referencia 18:05 NY; si entre 18:06 y 20:00 el precio atraviesa 0,2 ATR (rango medio de 20 sesiones previas), entrar en contra a mercado al minuto siguiente; salir 02:00; sin stop. Una por noche y mercado.

## Datos
- **Elegir**: GC, SI y HG de `data/m1nt8`, todos los años DESC. La base ya se vio ahí en todos los años: nada de acá prueba la base.
- **Probar, una vez y con dos versiones congeladas como máximo**: platino y paladio (OANDA 2005 a 2026) y oro, plata y cobre de OANDA anteriores a la muestra de futuros. La base ya se vio ahí; las variantes no. No se abren hasta escribir la sección «Congelado».
- **Costo**: medio spread medido a la hora de entrada más medio a la hora de salida (MGC; SI y HG por hora), comisión del micro y 2 ticks de deslizamiento. Con límite: sin medio spread ni deslizamiento en esa pata, y sólo se llena si el precio atraviesa por un tick más. MGC entre 20:00 y 23:59 no está medido: se usa 4,0.
- **Unidad**: ATR neto por noche (promedio de los metales operados esa noche) y ATR neto por año (suma), que es la ganancia.

## Lista cerrada
1. **Entrada** (salida 02:00)
   - Umbral 0,1 / 0,15 / 0,2 / 0,25 / 0,3 / 0,4 / 0,5 / 0,6 ATR. *Más golpe, más vuelta por el mismo costo.*
   - Umbral en rangos medios propios de 18:05 a 20:00 (20 sesiones): 0,5 / 0,75 / 1 / 1,25 / 1,5. *Lo raro es relativo a la hora.*
   - Ventana hasta 18:30, 19:00 y 20:00; desde 18:30. *Antes de Asia hay ruido; con Asia, información.*
   - Referencia en el último precio de las 16:59 en vez de 18:05. *El salto también es golpe.*
   - Límite en el nivel (0,2 / 0,3 / 0,4); mitad y mitad en 0,2 y 0,4; tercios en 0,2, 0,3 y 0,4.
   - Esperar el giro: primera vela que cierra a favor; retroceso de 0,05 ATR desde el extremo; cierre de vuelta adentro del umbral.
2. **Salida**: 22:00, 00:00, 02:00, 03:00, 08:20; objetivo en la referencia y a mitad de camino; objetivo pasado (0,1 ATR más allá); stop 0,3 / 0,5 / 0,8 / 1,2 ATR; stop 0,5 con objetivo en la referencia.
3. **Contexto conocido antes de entrar** (quedarse / dejar). Hipótesis fuerte: *devuelve lo que se mueve sin noticia ni compañía.*
   - Golpe solo contra acompañado: los otros dos metales, en ATR, se movieron en el mismo sentido (media) menos / más de 0,1.
   - 6E acompaña (mismo sentido, más de 0,05 ATR); ES se movió más de 0,1 ATR.
   - Volumen de la franja contra su media de 20 noches a ese minuto (alto o bajo).
   - Sesión previa: rango mayor o menor que su ATR; golpe a favor o en contra del día previo; golpe a favor o en contra de 16:00 a 17:00.
   - Domingo contra días de semana. Noche posterior al anuncio de la Fed.
   - Golpe rápido (menos de 15 minutos) contra lento. Compras contra ventas.
4. **Relativo**: el metal se apartó 0,2 o 0,3 ATR de la media de los otros: operar sólo ese; operar ese contra el otro (oro y plata).
5. **Tamaño**: igual riesgo por mercado (es la unidad ATR); peso según el golpe en ruidos propios; reparto de un riesgo fijo por noche entre los que saltan contra riesgo por operación; sin cobre.

## Cómo se elige
Diferencia con la base **por noche** (lo no operado vale cero). Una variante entra a «Congelado» si: gana más neto por año o igual ganancia con bastante menos riesgo; sus vecinas dicen lo mismo; mejora antes de 2019 y desde 2019; y mejora en 2 de 3 metales. A igualdad, la más simple. Se informa N y la mejor de N al azar (signo de cada noche permutado, mismas noches para todas las variantes).

## Cómo se prueba
Diferencia bruta por noche contra la base en los datos de prueba, y neta con el costo en ATR de los futuros. Si la versión es un filtro, además media de lo que queda contra lo que se deja. **Pasa** si la diferencia neta es positiva con t ≥ 1,65 en platino y paladio y tiene el mismo signo en oro, plata y cobre viejos. Si no, se queda la base.

## Congelado (escrito tras 167 variantes de elección y antes de abrir OANDA)
Ninguna variante sube la ganancia por mes de forma clara (la mejor diferencia queda dentro del azar). Lo que sí aparece, y con vecinas parejas, es **la misma ganancia con mucho menos riesgo**. Se congelan dos:
- **V1**: umbral 0,3 ATR y sólo si el rango de la sesión previa fue de al menos 1 ATR. Todo lo demás igual a la base. *Tras un día agitado hay menos quien absorba y se paga más por hacerlo.*
- **V2**: umbral 0,25 ATR y sólo si el euro (6E) no se movió más de 0,1 ATR suyo en el mismo sentido desde las 18:05. *Lo que se mueve sin el dólar es ruido propio.*

**Cambio de vara, hecho ahora y no después**: como la mejora elegida es de riesgo y no de ganancia, la diferencia por noche no tiene potencia para verla (en la elección da t 0,5). Se juzga así, en platino más paladio:
1. **Principal**: bruto por noche de las operaciones de la variante menos bruto de las operaciones de la base en las noches que la variante deja. Pasa con diferencia positiva y t ≥ 1,65, y mismo signo en oro, plata y cobre viejos.
2. Diferencia neta por noche contra la base (vara original), con 0,045 ATR de costo por operación: se informa y no debe ser negativa.
3. Sharpe mensual contra el de la base.
Las noches sin sesión previa pegada salen de los dos grupos. Placebo: V1 con referencia a las 12:00.
