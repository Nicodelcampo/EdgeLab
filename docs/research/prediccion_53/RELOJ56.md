# ALL y costo de cobertura tras el cruce
Estado: EXPLORACION. 2027-01-02 UTC. Sólo microestructura pública para calibrar costos y DESC para predicción. Sin órdenes ni validaciones abiertas.

## Diseño de la medición
En una sesión de 155 segundos sobre las 58 monedas se capturaron [HL l2Book y trades](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/websocket/subscriptions) y [BN profundidad parcial](https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Partial-Book-Depth-Streams). Se fija cada lado del mejor precio de HL cuando llega una foto con antigüedad máxima de un segundo y separación mínima de 10 s. Se exige una agresión estrictamente más allá del límite entre +1 y +10 s. Las dos direcciones son contrafactuales. No simula confirmación de una orden, prioridad, parciales o rechazos. El aviso es el trade público, no el mensaje privado de ejecución.

Se barre hasta cinco niveles de BN por cantidad equivalente a 100 USD al límite de HL. Cada costo es relativo al medio BN inicial, positivo si perjudica. Último libro de bolsa anterior o simultáneo al instante objetivo, antigüedad máxima 1 s. El libro visible localmente al recibir el aviso se distingue del reconstruido por reloj de bolsa. Se exige presencia de todos los cortes y profundidad suficiente. No hay garantía de sincronía de relojes, de entrega inmediata ni de llenado. Las observaciones comparten régimen. La dirección inversa controla el movimiento de cobertura entre recepción y +5 s.

## Predicción independiente en DESC
[Agregados históricos Binance](https://data.binance.vision/?prefix=data/futures/um/daily/aggTrades/) para las ocho monedas y cuatro jornadas fijadas en IDEAS.md. Primer agregado de cada minuto que supera el precio anterior en sentido agresor. Retorno firmado entre primeras transacciones a partir de +1 y +6 s con tolerancia de 1 s. Sin ejecutar al precio anterior a la señal. 11.541 pares válidos, media ponderada por evento +0,048 bp brutos, -9,952 con dos comisiones de 5 bp, inverso -10,048 antes de spread. Media por moneda y día +0,351 bruta, máximo de las 32 celdas +3,617. Ni la mejor cubre las comisiones supuestas. El contraste es intrabolsa. Para validar predicción HL hacia BN se requieren eventos históricos conjuntos en DESC.

## Reproducción
Desde raíz con PYTHONPATH=. ejecutar proxy56.py y para una nueva muestra reloj56.py 155 DIRECTORIO_TEMPORAL seguido de medir56.py DIRECTORIO_TEMPORAL. Los scripts escriben resultados en esta carpeta. Se preservan costos por cruce y resúmenes, sin identidades. Los tiempos son milisegundos UTC. No extrapolar a operaciones semanales ni ajustar ALL con esta muestra.

## Resultado y decisión
486 intentos direccionales elegibles, 71 cruces estrictos y 66 con medición completa en 26 monedas. 50 ventas pasivas y 16 compras. La mediana entre marca de cruce y recepción fue 647 ms. Antigüedad máxima por trayectoria mediana de 159,5 ms.

|Momento|Costo BN medio en bp desde medio inicial|
|---|---:|
|Foto inicial|1,536|
|Cruce HL|5,611|
|Recepción del aviso|5,943|
|Recepción +250 ms|5,906|
|Recepción +1 s|5,590|
|Recepción +5 s|5,768|

51 de 66 empeoran antes o al cruce. El deterioro medio hasta el cruce es 4,075 bp y entre cruce y recepción 0,332. A +5 s el cambio medio desde recepción es -0,175 frente al inverso +0,171. No justifica demorar. El libro ya visible da 5,918 bp. La mejora por medio spread HL de 2,282 bp no compensa el movimiento previo. Sumando tarifas supuestas de 1,5 y 5 bp el costo medio del extremo completo es 10,161 bp, equiponderando monedas 11,466. Limitando antigüedad a 500 ms quedan 58 con 10,526 bp. Sin extrapolar a la salida.

Priorizar medir cancelación y recotización antes de que atraviesen el límite con órdenes simuladas, cola y demoras de cancelación. Exigir días independientes y contraste con la misma cobertura. El desfase de servidores y el sesgo direccional impiden atribución causal.
