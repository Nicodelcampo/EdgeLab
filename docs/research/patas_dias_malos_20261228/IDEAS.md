# Patas para los días en que T, R, Z y ORB_NQ pierden (plan, 2026-12-28)

Estado: PLAN. Escrito y subido antes de medir. Sólo DESC. Pedido de Nico: patas nuevas para los días en que las cuatro no operan.

## La premisa estaba mal
Contado antes de este plan, DESC desde 2018: alguna de las cuatro opera el 93 % de los días. Quedan 1,3 días libres por mes, con rango de 0,54 contra 0,86 rangos medios. Una regla sólo para esos días es EN VANO. Lo que falta es una pata que gane cuando las cuatro juntas pierden: 46 % de los días, con menos recorrido entre apertura y cierre (0,29 contra 0,58).

Mirado en ese recuento: rango, cuerpo y tarde de los días libres, los sin señal a las 11:30 y los perdedores. Ninguna ganancia de reglas nuevas.

## A. ¿Ya la tenemos? Todas las fichas intradía medidas y los módulos
- Cada una se mide por día, neta y en dólares de hoy, contra la suma de las cuatro desde 2018. Cuenta lo que gana **aparte** del grupo: la ordenada de la regresión contra el grupo y su t.
- **Para no elegir al mejor de cientos:** se eligen las de t ≥ 2 en años impares y se mira cuánto conservan en los pares, y al revés. Además, el máximo se compara con el de las mismas series con el signo de cada día sorteado, con la misma moneda para todas.
- **Pasa** la que tiene t ≥ 3 aparte del grupo, gana en las dos mitades, gana en promedio los días malos del grupo y supera el percentil 95 del máximo al azar. Si pasa, se mira antes de 2018 y en la cuenta.

## B. Dos reglas nuevas, con el motivo antes
1. **Segunda ruptura a la tarde, sólo si la de la mañana falló.** Quién está obligado: los que entraron a la mañana ya salieron por stop y los del otro lado pusieron el suyo detrás del extremo del día. Si a la tarde el precio pasa ese extremo, tienen que cerrar con menos operadores del otro lado. Regla: a las 12:30 el grupo cerró al menos una operación perdedora y va perdiendo; primera vez, entre 12:30 y 15:00, que un minuto cierra más allá del máximo o mínimo del día hasta 12:30; entra en la apertura siguiente a favor; stop 0,3 rangos; sale 15:55. NQ. Control: la misma ruptura los días en que el grupo iba ganando o no había cerrado nada.
2. **Quiebre fallido hacia abajo, sólo compra.** Quién está obligado: los que vendieron la caída de la mañana tienen que recomprar, y quien vendió puts cubre menos si el precio no sigue bajando. Regla: entre 10:00 y 12:00 un minuto cierra debajo del mínimo de 9:30-10:00, y después, antes de las 13:00, un minuto cierra por encima de la mitad de ese rango; compra en la apertura siguiente; stop 0,3 rangos; sale 15:55. NQ, ES, YM y RTY juntas. Control: el espejo hacia arriba, sólo venta. Darse vuelta en los dos sentidos ya se probó en NQ y no ganó; acá lo nuevo es un solo lado y cuatro índices.

- **Pasa** si gana neto con t ≥ 2 por día desde 2018 y también antes, le gana a su control y gana en promedio los días malos del grupo.
- Primero esa única versión. Sin variantes si el bruto no cubre el costo.
