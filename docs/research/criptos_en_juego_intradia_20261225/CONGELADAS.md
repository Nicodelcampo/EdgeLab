# Reglas congeladas, en orden, cada una escrita antes de su lectura

## Congelado antes de abrir PROBAR y RECIENTE (tras 541 variantes en ELEGIR más 864 celdas por hora; ver VARIANTES_*.csv, MADRUGADA_ELEGIR.csv, TARDE_ELEGIR.csv)
Común: 100 más negociadas; apartarse = retorno de 4 h menos la mediana de la lista, en desvíos propios; una entrada por día; 8 h; el neto se cubre con BTC.
- **R1 (principal)**: 02:00 UTC, contra las que se apartaron ≥ 2 desvíos. Salida 10:00.
- **R2**: igual con ≥ 1,5 desvíos y volumen de esas 4 h ≥ 2,5 veces lo normal.
- **R3**: 14:00 UTC, a favor de las que se apartaron ≥ 2 desvíos. Salida 22:00.
Pasa la que gane neta a 20 pb y le gane al placebo con t ≥ 2 en PROBAR, y tenga el mismo signo en RECIENTE. Una sola lectura, sin retoques.

## Segunda congelación (R1, R2 y R3 cayeron en PROBAR; ver PRUEBA.csv)
Lo aprendido: la mediana y el promedio recortado de R1 se repiten afuera, pero la media la rompen dos monedas que subieron más de 80 %.
Con ELEGIR solamente se eligió achicar las monedas movidas (tamaño = 5 % / recorrido diario típico, tope 1,5) y se vio que el freno resta.
Datos que nadie miró para esto: CONTADO de Binance, meses DESC 2018-01 a 2020-06 (piso de volumen 1 M; sin funding).
- **R4 (principal)**: R1 con ese tamaño. **R4f**: además freno a 2 recorridos diarios. Se lee una vez. Pasa si gana neta a 20 pb con t ≥ 2.
- PROBAR y RECIENTE se vuelven a leer con R4 sólo como información: ya están gastados.

## Tercera congelación: R5, pronóstico combinado (familia nueva: suma de señales chicas)
22 rasgos en orden dentro de la lista (retornos, agresión, volumen, premio, funding, OI, cuentas largas) más cruces con la hora; ajuste lineal
(lam 0,1, retorno a 8 h) con todos los meses de ELEGIR. Decide a las 02, 06, 10, 14, 18 y 22 UTC; entra si pronostica > 30 pb; sostiene mientras
no cambie de signo (máximo 24 h); tamaño por volatilidad; neto cubierto con BTC. En ELEGIR, con el mes de prueba siempre afuera: Sharpe 1,32 a 20 pb.
Aviso previo: casi toda su ganancia sale de las 02 UTC, o sea de lo mismo que R1. Una lectura en PROBAR y RECIENTE; pasa con neto > 0 a 20 pb,
t ≥ 2 y por encima del 95 % de sus pronósticos barajados.

## Cuarta congelación: R6, vender contratos recién nacidos (familia 6, nunca leída fuera de ELEGIR)
Desde 24 h después de la primera vela y por 7 días: vender el contrato, comprar lo mismo en BTC, freno a +15 % desde la apertura de cada día de
vida, y si frenó se vuelve a entrar al día siguiente. 5 % del capital por moneda. Costo 30 pb ida y vuelta (más caro que el resto) y 12 en BTC.
En ELEGIR: +78 pb netos por día y moneda, t 1,9; las 58 variantes de la grilla ganan. Mecanismo: se lista en el pico de atención, los que ya tenían
la moneda usan el perpetuo para cubrirse o vender. Lectura única en PROBAR y RECIENTE: pasa con neto > 0, por encima de la canasta y t ≥ 2 juntos.

## Quinto uso, declarado antes de medir: el pronóstico como reloj de las compras del COMBO
El orden de las monedas a 4–8 h se repite afuera (correlación 0,035 y 0,035) pero no paga una operación propia. El COMBO igual tiene que operar:
si el pronóstico (ajustado en ELEGIR a las 00, 04, 08…) va en contra de una compra o venta suya, esperar 4 h (máximo 8). Mismo COMBO, mismo costo.
Se elige el umbral de espera en ELEGIR y se lee una vez en PROBAR y RECIENTE: pasa si la mejora diaria es > 0 con t ≥ 2 juntos y le gana a
esperar por sorteo con la misma frecuencia.

Elegido en ELEGIR (24 variantes, todas a favor): pronóstico a 4 h, umbral 5 pb, espera máxima 4 h: +0,52 pb por día de capital, t 2,4.
