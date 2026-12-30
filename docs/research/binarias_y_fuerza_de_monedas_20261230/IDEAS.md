# Opciones binarias a minutos y moneda fuerte contra moneda débil

Estado: EXPLORACION

Escrito antes de medir. Dos preguntas de Nico del 2026-12-30. Sólo DESC.

**La cuenta de la binaria.** Con pago del 90 % se necesita acertar 1/1,9 = 52,63 %. No hay spread, pero acertando la mitad se pierde 5 % de lo arriesgado en cada operación: ése es el costo. Empate: se cuenta aparte (hay casas que devuelven y casas que lo dan por perdido).

1. **Nuestras ventajas a plazo corto.** Las reglas de `docs/estrategias` con hora de entrada, medidas a 1, 5, 15, 30 y 60 minutos: ¿cuántas veces el precio está del lado correcto? Motivo a favor: la dirección ya mostró ventaja. Motivo en contra: el empujón crece con el tiempo y el ruido con su raíz, así que a menor plazo menos acierto; y varias ganan por operaciones grandes, no por acertar seguido, y la binaria no paga más por eso.
2. **Vuelta de los minutos en divisas.** EURUSD, GBPUSD, AUDUSD y USDCHF desde 2016. Quien necesita ejecutar ya empuja el precio y el que le da liquidez cobra la vuelta. Contra el movimiento de los últimos 1, 5 y 15 minutos (todos, o sólo los que pasan 2,5 veces lo normal del último día), a 1, 5 y 15 minutos, por hora de Nueva York. 4 × 3 × 2 × 3 × 24 = 1.728 celdas, los dos lados. Se elige en años impares y se lee en pares, y al revés. A 5 segundos no se mide: hacen falta ticks de Forex, que no tenemos.
3. **Fuerte contra débil.** Cinco monedas (USD, EUR, GBP, AUD, CHF) desde 2016 y con el yen desde 2023 como réplica. Fuerza = lo que ganó cada una contra el promedio de las demás en 1, 4 o 24 horas. Cada hora en punto: comprar la más fuerte contra la más débil (y se mira también el lado contrario), siempre o sólo con la diferencia en el quinto más alto de los últimos 60 días, y sostener 5, 15, 60, 240 o 1.440 minutos; todas las horas, 03 a 05 y 08 a 11. 90 celdas. Se mide acierto (binaria) y neto en Forex con el spread real. Motivo a favor: las órdenes grandes se reparten en horas. En contra: ya se midió por semana en siete pares y perdió (`FAM_XSEC_FX_G10`, Sharpe −0,92; la versión al revés −0,32). Lo que cambia es el plazo: horas en vez de semanas.

La descarta: no superar 52,63 % fuera de los años que eligieron (1 y 2), o no pagar el spread o no pasar el techo de las 90 celdas al azar (3).

## Segunda ronda, escrita después de ver la primera y antes de medir ésta

Lo que se vio: ir contra el movimiento acierta más de 52,63 % sobre todo a las 17:00 de Nueva York, cuando el spread se abre y el precio medio salta sin que nadie opere. Ir contra la moneda fuerte acierta 54,5 % a 5 minutos con cinco monedas, pero con el yen no se repite. YEN_PAGO acierta 76 % a un minuto (100 casos). Nico pide plazos desde 5 segundos. Se prueba:

1. **¿Es un espejismo del precio medio?** (`controles`) Lo mismo de la vuelta y de la fuerza, entrando un minuto más tarde y sin las horas 16 a 19. Si era ruido de la cotización, el minuto de demora lo borra.
2. **Desde 5 segundos** (`ticks`), en oro, euro, libra y yen (futuros con comprador y vendedor, DESC 2025-08 a 2026-07, cerca de 100 sesiones cada uno). Contra el movimiento de los últimos 5, 30 y 300 segundos (todos o los que pasan 2,5 veces lo normal) y a favor del lado que más empujó en los últimos 5 y 30 segundos, a 5, 10, 15, 30, 60 y 300 segundos. Con entrada en el acto y un segundo tarde. Se elige en meses pares y se lee en impares, y al revés. Todo el día y las 9 aparte.
3. **Pago de Tokio** (`tokio`): los días de YEN_PAGO en 2007-2017, que no se miraron a minutos, contra los demás días a la misma hora, a 1, 2, 5, 15 y 60 minutos, también un minuto tarde. Motivo: los importadores japoneses compran dólares para la fijación de las 09:55 de Tokio; cuando termina, esa presión desaparece. Lo descarta: menos de 52,63 % en 2007-2017, o igual acierto en los días sin pago.

## Tercera ronda: examen de la pista de Forex, escrito antes de medirlo

Contra la moneda más fuerte de 24 horas (quinto más alto), 4 horas. Se repite con entrada un minuto tarde y sin entrar ni salir entre las 16 y las 19 de Nueva York; costo: medio spread de cada moneda al entrar y medio al salir. Se mira neto por año, por hora de entrada y contra la misma operación con las monedas sorteadas. Sigue viva si el neto por día tiene t de 3 o más, gana en la mayoría de los años y se repite con el yen.
