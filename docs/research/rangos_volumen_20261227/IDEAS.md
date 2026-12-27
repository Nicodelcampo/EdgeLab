# Rupturas de rangos con volumen, picos, nodos y VWAP (escrito antes de medir)

Pedido de Nico, 2026-12-27. Sólo DESC. 15 futuros en cuatro grupos: índices, metales, energía, y bonos con divisas.

**Antecedentes que no se repiten tal cual:** absorción con ticks sola o como filtro de las reglas del Nasdaq; reversión al VWAP desde 3 desvíos; perfil de volumen como filtro del ORB; ruptura del extremo de ayer. Acá se mide otra cosa: qué tipo de **rango** se rompe.

## Qué rangos
- **De horario fijo:** 18:00–02:00 (Asia), 02:00–03:00, 03:00–08:00 (Londres), 08:00–09:30, 09:30–09:45, 09:30–10:30, 12:00–13:30.
- **Cajas:** 60 o 120 minutos con un recorrido menor al 60 % del habitual a esa hora, a cualquier hora.

## Qué se opera
- **Ruptura:** primer cierre de 5 minutos afuera, a favor. Stop del otro lado del rango (entre 0,1 y 0,6 ATR).
- **Falsa ruptura:** cerró afuera y volvió a cerrar adentro en 30 minutos: en contra, stop en el extremo.
- Dos salidas: a las 2 horas, y al cierre de las 15:55 (o a las 5 horas si es de noche).

## Con qué se filtra
1. Volumen del rango contra el habitual de esos minutos: bajo, medio, alto.
2. Volumen de la vela que rompe: bajo, medio, alto; y dónde quedó ese volumen: abajo o arriba de la vela.
3. Absorción dentro del rango, abajo o arriba: minutos de mucho volumen y poco recorrido. Es un sustituto con velas de 1 minuto; la real necesita ticks.
4. Fakeout previo: antes de romper, barrió el otro lado o falló por este.
5. Horario.
6. Picos por delante (objetivo) y hacia el stop, en tercios.
7. Rango formado en un nodo de alto volumen de las 5 sesiones previas.
8. VWAP de la sesión: la operación va hacia el VWAP o se aleja; a menos de 1, de 1 a 2 o a más de 2 desvíos.
9. Ancho del rango.

## Elección
Una condición y pares de condiciones. Se elige en años impares y se mide en pares, y al revés; cuenta lo que queda donde no se eligió. La vara es el mismo proceso con los resultados mezclados al azar dentro de cada mercado y año. Costo por hora ya medido (estimado donde no hay medición, marcado).
