# ¿Cuándo conviene retirar la orden de Hyperliquid?
Estado: EXPLORACION, tanda 57. Calibración de costo por extremo de ALL, sin ejecutar órdenes ni generar señales actuales. REP y HOLDOUT reservados.

## Método
Dos capturas sucesivas de 100 segundos en las 58 monedas de la tanda 54. [Hyperliquid BBO y trades](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/websocket/subscriptions) y [Binance profundidad parcial](https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Partial-Book-Depth-Streams). Cada moneda arranca una ventana al recibir un mejor precio de HL con menos de un segundo de antigüedad y una referencia BN disponible, al menos 10 segundos después de la anterior. Ambas direcciones hipotéticas. Límite inicial activo a +1 s si sigue siendo pasivo según el último mejor precio en tiempo de mercado. Exigir cruce estricto por una agresión antes de +10 s. No asignar ejecución por simple toque.

Para 100 USD por pata, al recibir una actualización de BN cuyo barrido empeora al menos el medio spread HL inicial se intenta cancelar una vez. Una carrera empatada se atribuye a la ejecución original. Tras otra demora igual se intenta volver a cotizar, alejando el precio por el deterioro observado, redondeado hacia afuera según decimales de HL. Se exige que el nuevo límite siga siendo pasivo. Las demoras son escenarios. No se observaron acuses privados ni se enviaron órdenes. En particular, un cruce posterior no prueba que la orden original real hubiera permanecido en cola.

Costo en puntos básicos de un extremo frente a los medios iniciales. HL maker 1,5 menos mejora de precio y BN taker 5 más barrido de hasta cinco niveles al recibir el cruce público, libro por tiempo de bolsa con antigüedad máxima de 1 s. Se excluyen costos sin cobertura medible. El disparo sólo usa mensajes recibidos, el costo posterior usa reconstrucción por hora de mercado. No incluye demora del envío de cobertura, parciales, cola oculta ni costo de perder el carry. El volumen negociado al límite inicial dividido por cantidad visible estima presión de cola, sin rastrear cancelaciones ni reposiciones. El desequilibrio adverso es mayor profundidad vendedora de BN si se necesita vender allí y viceversa.

## Reproducción
Desde raíz con PYTHONPATH=. ejecutar reloj56.py 100 DIRECTORIO --bbo dos veces con carpetas distintas, cancelar57.py DIR1 DIR2 y resumen57.py. decimales57.json procede de meta de HL. resumen57.py también opera directamente sobre eventos57.csv. El archivo de eventos tiene una fila por demora e intento, no sumar escenarios como observaciones independientes. En action, original sin cruce significa que el límite quedó disponible sin ejecutar. lead es tiempo desde alarma hasta cruce original, negativo si ya ocurrió.

## Cómo leer los costos
Los promedios por ejecución cambian de composición. ahorro_pareado compara los mismos cruces con costo observable bajo los dos métodos, incluidos los inalterados. Para medir el costo de oportunidad, sea V el valor medio antes de pagar este extremo, descontados los demás costos, en los cruces perdidos. Si cancelar no tiene costo adicional y no se abre posición al perder el cruce, cancelar mejora el total cuando V es inferior al costo medio original de los descartados (evitados). Para recotizar, sumar a los costos originales de los perdidos el ahorro firmado sobre los cruces recuperados y dividir por los perdidos medidos (umbral_recotizar). Es sensibilidad posterior, no una estimación de V. El criterio aplica a una entrada opcional. Una posición abierta que necesita salir no se puede abandonar sin costo.

La primera corrida de instrumentación sin tamaños iniciales se interrumpió y no participa. Las dos capturas con tamaños pertenecen a la misma sesión y no prueban estabilidad entre días. El control de pasividad usa el último BBO con sello de mercado hasta el instante hipotético de colocación. Sin número de secuencia común entre bolsas y con relojes potencialmente desplazados, las carreras cortas tienen incertidumbre.

## Resultados y decisión
1.586 intentos direccionales, 674 alarmas y 155 cruces estrictos con 150 costos originales medidos (10,13 bp por extremo). A 500 ms, 19 alarmas llegaron al cruce o después y otras 23 no llegaron a retirar a tiempo. Sólo cancelar conserva 73 cruces, 71 medidos a 7,06 bp. El costo de los evitados promedia 12,90 bp.

|Demora ms|Conservados originales|Recuperados al recotizar|Perdidos|Costo al recotizar bp|Ahorro pareado bp|Umbral V bp|
|---|---:|---:|---:|---:|---:|---:|
|100|51|46|58|7,75|1,52|14,01|
|500|73|29|53|7,98|0,93|14,32|
|1000|82|17|56|7,87|0,50|14,05|

En 500 ms hay 99 comparaciones válidas (71 sin cambio y 28 repuestas). Ahorro por repuesta medible 3,28 bp. El ahorro pareado fue +0,63 y +1,62 en cada captura y se mantuvo entre +0,77 y +1,03 quitando una moneda por vez. El umbral de 14,32 usa 51 perdidos medibles. Los 8 avisos con agresión visible al límite antes de alarma son insuficientes para evaluar cola. Sin esas agresiones y excluyendo alarmas ya tardías, el cruce ocurrió en 59/374 con desequilibrio adverso y 43/273 sin él, ambos cerca de 15,8%.

Recotizar merece otra prueba de entradas opcionales, sin promoción. Los 53 cruces perdidos importan tanto como el ahorro. Comparar con nuevas sesiones, incorporar tasas de cancelación reales y medir el valor de los descartados con señales independientes antes de adoptar la regla. Ningún resultado estima rentabilidad de ALL.
