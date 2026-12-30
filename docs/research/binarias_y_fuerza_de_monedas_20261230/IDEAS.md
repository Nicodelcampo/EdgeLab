# Opciones binarias a minutos y moneda fuerte contra moneda débil

Estado: EXPLORACION

Escrito antes de medir. Dos preguntas de Nico del 2026-12-30. Sólo DESC.

**La cuenta de la binaria.** Con pago del 90 % se necesita acertar 1/1,9 = 52,63 %. No hay spread, pero acertando la mitad se pierde 5 % de lo arriesgado en cada operación: ése es el costo. Empate: se cuenta aparte (hay casas que devuelven y casas que lo dan por perdido).

1. **Nuestras ventajas a plazo corto.** Las reglas de `docs/estrategias` con hora de entrada, medidas a 1, 5, 15, 30 y 60 minutos: ¿cuántas veces el precio está del lado correcto? Motivo a favor: la dirección ya mostró ventaja. Motivo en contra: el empujón crece con el tiempo y el ruido con su raíz, así que a menor plazo menos acierto; y varias ganan por operaciones grandes, no por acertar seguido, y la binaria no paga más por eso.
2. **Vuelta de los minutos en divisas.** EURUSD, GBPUSD, AUDUSD y USDCHF desde 2016. Quien necesita ejecutar ya empuja el precio y el que le da liquidez cobra la vuelta. Contra el movimiento de los últimos 1, 5 y 15 minutos (todos, o sólo los que pasan 2,5 veces lo normal del último día), a 1, 5 y 15 minutos, por hora de Nueva York. 4 × 3 × 2 × 3 × 24 = 1.728 celdas, los dos lados. Se elige en años impares y se lee en pares, y al revés. A 5 segundos no se mide: hacen falta ticks de Forex, que no tenemos.
3. **Fuerte contra débil.** Cinco monedas (USD, EUR, GBP, AUD, CHF) desde 2016 y con el yen desde 2023 como réplica. Fuerza = lo que ganó cada una contra el promedio de las demás en 1, 4 o 24 horas. Cada hora en punto: comprar la más fuerte contra la más débil (y se mira también el lado contrario), siempre o sólo con la diferencia en el quinto más alto de los últimos 60 días, y sostener 5, 15, 60, 240 o 1.440 minutos; todas las horas, 03 a 05 y 08 a 11. 90 celdas. Se mide acierto (binaria) y neto en Forex con el spread real. Motivo a favor: las órdenes grandes se reparten en horas. En contra: ya se midió por semana en siete pares y perdió (`FAM_XSEC_FX_G10`, Sharpe −0,92; la versión al revés −0,32). Lo que cambia es el plazo: horas en vez de semanas.

La descarta: no superar 52,63 % fuera de los años que eligieron (1 y 2), o no pagar el spread o no pasar el techo de las 90 celdas al azar (3).
