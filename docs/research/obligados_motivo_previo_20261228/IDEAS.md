# Seis ideas con el motivo escrito antes de medir (2026-12-28)

Estado: PLAN, escrito y subido antes de calcular nada. Sólo DESC.

Por qué así: la pista de bonos con miedo falló en REP y HOLDOUT porque salió de buscar entre 390 pares y su motivo se escribió después. Acá cada idea tiene quién está obligado, a qué hora, para qué lado, **una sola versión principal** y un control que tiene que fallar si el motivo es cierto. Lo ya medido (fixings, subastas, inventarios, apalancados de EE. UU., Fed, vencimientos, cambio de contrato, feriados) no se repite.

Todas: 16 futuros o los que se indiquen, entrada un minuto después de conocerse la señal, salida 15:55 de Nueva York, stop de 1 rango medio (ATR de 20), costo por hora de `edgelab/costos.py`.

| # | Idea | Quién está obligado | Regla principal | Mercados | Control que tiene que dar menos |
|---|---|---|---|---|---|
| 1 | TENDENCIA_PIERDE | Fondos de tendencia: siguen lo mismo en todos los mercados y bajan riesgo al día siguiente de perder mucho juntos | Cartera de tendencia (signo del cambio de 20, 60 y 120 sesiones promediado, un rango medio por mercado). Si ayer perdió más que el 5 % peor de sus últimas 250 sesiones → hoy, 09:31, **contra la tendencia** en los mercados donde los tres plazos coinciden | 16 | mercados sin tendencia esos mismos días, con el lado de lo que hicieron ayer |
| 2 | APRETADOS | Especuladores muy cargados para un lado que pierden de golpe y tienen que cerrar | Posición neta de especuladores sobre interés abierto en su quinto más extremo de 156 semanas, y a las 10:00 el precio va más de 0,5 ATR en su contra desde las 16:00 de ayer → **seguir** desde 10:01 | los 15 con datos | el mismo movimiento cuando los especuladores están cargados al otro lado |
| 3 | LLAMADO_DE_MARGEN | Los mismos, al día siguiente: el pedido de garantía se junta a la mañana y lo que no se cubre se cierra | Misma carga extrema; ayer el precio fue más de 1 ATR en su contra → **seguir** desde 09:31 | los 15 con datos | mismo movimiento con carga al otro lado |
| 4 | CAEN_JUNTOS | Carteras de riesgo repartido: cuando caen acciones y bonos a la vez sube su riesgo y venden las dos cosas | Ayer ES y ZN cayeron más de 0,5 ATR cada uno → hoy 09:31 **vender** índices y bonos | ES NQ YM RTY ZN ZB | los días en que cayó sólo uno de los dos, vendiendo lo mismo |
| 5 | STOPS_DE_LA_SEMANA | Los stops se juntan en el máximo y el mínimo de la semana anterior: quien está del otro lado tiene que comprar o vender ahí | Entre 09:31 y 14:00, primera vez en la semana que el precio pasa el máximo o el mínimo de la semana anterior → **seguir** desde el minuto siguiente | 16 | el mismo cruce de niveles corridos 0,25 ATR hacia adentro y hacia afuera |
| 6 | EXTREMO_DE_100 | Fondos de tendencia que compran o venden al romper un canal largo, y stops de quien estaba en contra | Primer cruce del máximo o mínimo de 100 sesiones tras 40 sin tocarlo, entre 09:31 y 14:00 → **seguir** | 16 | niveles corridos 0,25 ATR hacia adentro y hacia afuera |

## Qué tiene que pasar (fijado ahora)
Pasa la idea que, con **todos sus mercados juntos**:
1. su bruto supera el costo y el neto tiene t de 2 o más (error agrupado por día);
2. su t bruto le gana al 95 % del **mejor de las seis** cuando cada día se da vuelta al azar, igual para todos los mercados e ideas (1.000 sorteos);
3. rinde más que su control;
4. gana neto en años pares y en impares.

La que no pasa el punto 1 se cierra sin probar variantes. A la que pasa los cuatro se le miran las vecinas, sólo para ver si es un punto aislado; la regla no cambia. No se elige el mejor mercado ni la mejor hora.

## Lo que espero
Las de tendencia forzada (1, 5, 6) son del tipo que mejor aguantó fuera de DESC (rupturas, 47 %). La 5 opera seguido; las otras, de 1 a 4 días por mes, sólo servirían al lado de ORB_NQ. Lo más probable es que ninguna pase.
