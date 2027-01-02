# ¿La mordida sirve según el contexto? (2026-12-30, escrito antes de medir)

En promedio la mordida no atrae al precio (`campanas_mordidas_20261230`). Pregunta de Nico: ¿hay ventaja en algunos contextos? Un promedio cero puede esconder dos conductas opuestas: cuando una mordida es rechazo, el precio debería frenar; cuando es un paso apurado que nadie negoció, debería volver y rellenar.

## Casos
Diez mercados, ticks, los seis bloques de meses (el modelo aprendió la forma en 2025, nunca lo que hizo el precio después). Mordida con al menos 40 % de volumen faltante, para juntar más casos; se informa aparte la de 50 %. Una mordida se cuenta una vez por sesión. Controles: hasta tres campanas sanas por caso, de otra sesión, mismo mercado y ventana, tamaño, lugar y hora parecidos, con la mordida imaginaria en el mismo lugar.

## Dos momentos
- **AL VERLA:** cuánto se mueve hacia la mordida en los 120 minutos siguientes.
- **AL TOCARLA:** desde el minuto siguiente a tocar el borde, cuánto sigue de largo en 60 minutos. Negativo es rebote.

En anchos de campana, acotado a ±2.

## Contextos, todos conocidos en ese minuto, con su motivo
1. **Empuje de 60 minutos** hacia la mordida: quien viene ganando sigue.
2. **Empuje desde la apertura de la sesión**: tendencia del día.
3. **Velocidad de los últimos 10 minutos**: el que llega rápido cruza zonas vacías.
4. **Compra o venta neta de la última media hora** hacia la mordida: quién paga.
5. **Compra o venta neta dentro de la mordida**: quién tenía apuro cuando se hizo.
6. **Paso único**: qué parte del volumen de la mordida se hizo en sus cinco minutos más activos. Apuro contra rechazo repetido.
7. **Edad**: minutos desde que se operó por última vez ahí.
8. **Hondura**: cuánto falta.
9. **Precio dentro o fuera de la campana.**
10. **La mordida está entre el precio y el centro de la campana**: hay que cruzarla para volver al valor.
11. **Actividad**: volumen de la última media hora contra el promedio de la campana.
12. **Hora**: sesión de Nueva York (09:30 a 16:00) o no.
13. **Acompañamiento**: el mercado hermano se movió hacia el mismo lado en 30 minutos (ES para NQ, YM y RTY; NQ para ES; 6E para 6B, 6J, GC y ZB; NQ para MBT).
14. **Tamaño** de la mordida contra el costo.

## Cómo se juzga
Para cada contexto: pendiente en los casos **menos** pendiente en los controles, con t por día. Si el contexto también funciona sin mordida, no es la mordida. Son 14 × 2 = 28 miradas; el tope del azar sale de 1.000 sorteos dando vuelta el signo de días enteros. Es pista si supera ese tope, con el mismo signo en índices y en el resto, y en 2025 y 2026.

Además **todos juntos** (`barrido.adelante`, aprende sólo de los bloques anteriores), en casos y en controles. Es pista si el acierto en los casos supera al de los controles y a cero con t de 2 o más.

**Plata:** sólo para lo que sea pista, o para el contexto de mayor |t| si ninguno lo es: el tercio favorable, elegido dejando afuera el bloque medido, neto de costos.

## Segunda vuelta (escrita después de ver la primera y antes de medir ésta)
**La primera:** ninguno de los 28 supera el tope del azar (3,07; el mayor, empuje de 60 minutos, 2,4). Con 9.064 mordidas, el mejor tercio de cualquier contexto se mueve como mucho 0,02 a 0,05 anchos a favor y el costo típico es 0,04 a 0,15. Un contexto solo no alcanza.

Quedan tres cosas razonables, y con esto se cierra:
1. **Aguantar más:** hasta las 16:55, además de los 60 y 120 minutos. El costo pesa menos en un movimiento largo.
2. **El estado general:** miedo del día anterior (VIX) y si venía subiendo; cuánto del rango normal ya se hizo hoy; qué hizo el mercado ayer y en las últimas cinco sesiones, hacia la mordida. Motivo: con miedo el que provee liquidez se retira y los huecos quedan sin llenar; con el rango hecho, el precio ya no viaja.
3. **De a dos:** nueve empujes con dirección (empuje 60, empuje del día, velocidad, compra neta, compra neta en la mordida, hermano, hacia el centro, ayer, cinco días), cada uno sólo cuando uno de diez estados está alto o bajo (paso único, edad, hondura, actividad, Nueva York, tamaño, VIX, VIX subiendo, rango hecho, dentro de la campana). Son 180 cruces más 19 solos, por 2 momentos y 2 plazos.

**Se juzga** con la vara del repo: elegir los 30 mejores en los tres primeros bloques y medir los en los tres últimos, y al revés, contra 300 corridas (`barrido.eligen_afuera`); y el pronóstico con todo junto que aprende sólo del pasado (`barrido.adelante`). Es pista si lo elegido conserva con p de 0,05 o menos en casos y no en controles, **y** el cuarto más fuerte del pronóstico gana más que el costo. Los controles se reusan (3.506 distintos), así que su ruido es mayor; por eso acá manda si los casos solos conservan.
