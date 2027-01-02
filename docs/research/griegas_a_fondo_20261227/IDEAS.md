# Gamma, vanna, charm y 0DTE: qué se midió bien, qué mal y qué nunca

Escrito el 2026-12-27, antes de medir. Sólo DESC. Origen: cuatro capítulos de una serie didáctica que pasó Nico (gamma, vanna, charm, 0DTE).

## Qué se cambia respecto a lo ya hecho
1. **Interés abierto del día, no de la víspera.** La cadena del día D trae el interés abierto con el que arranca D, publicado antes de las 09:30. Los estudios anteriores usaban el de D−1 y se perdían lo abierto la víspera, justo lo que más pesa en contratos que vencen en D. La volatilidad sí es la de la foto de D−1.
2. **Flujo, no nivel.** Con precio y hora se calcula cuánto debe comprar o vender el creador de mercado entre esa hora y el cierre. Da dirección y tamaño.
3. **Dos supuestos de signo, declarados:** A = el creador compró calls y vendió puts (el usual, el de los capítulos 4 y 5). B = compró todo lo que vence hoy (el de Adams y otros, capítulo 6).

## Reglas (ES, YM y RTY con cadena de SPY; NQ con la de QQQ)
«Grande» = tercio más alto de |flujo| en las 250 sesiones previas. Salida 15:55. Sin stop. Unidad: rangos medios (ATR de 20 sesiones).
| id | Regla | Quién está obligado |
|---|---|---|
| C1 | 15:00, a favor del flujo de charm A hasta el cierre, si es grande | creador que deshace cobertura por paso del tiempo |
| C2 | igual desde las 14:00 | igual |
| C3 | 15:00, a favor del flujo B de lo que vence hoy (imán de strikes completo) | creador largo de gamma al vencer |
| C4 | igual desde las 14:00 | igual |
| C5 | C1 sólo en días tranquilos (rango hasta las 15:00 bajo su mediana) | lo que pide el capítulo 5 |
| G1 | 15:30, a favor de −gamma A al precio actual × movimiento desde el cierre previo + ETF apalancados + charm | todos los obligados del cierre, sumados |
| G2 | 15:30, a favor del día sólo con gamma A negativa al precio actual (Baltussen) | creador corto de gamma |
| G3 | 10:30, seguir la primera hora con gamma negativa y grande; ir contra con gamma positiva y grande | creador |
| V1 | IPC, empleo e IPP de las 08:30: comprar 08:45 si vanna A es positiva y el vencimiento más corto está caro contra el siguiente | creador que recompra al caer la volatilidad |
| V2 | V1 desde las 09:45 | igual |
| V3 | Fed: comprar 14:45 (después de la conferencia ya empezada) con la misma condición | igual |
| Z1 | cada media hora de 10:00 a 15:00: tras un movimiento de 10 minutos de más de 1,5 desvíos, ir contra 30 minutos, con mucha gamma que vence hoy; seguir con poca | capítulo 6 |

## Uso como condición de reglas existentes
- Gamma corregida, cuánta gamma venció la víspera (imán apagado) y vanna, sobre las 19 reglas de `mejorar_todas_20261227` y sobre «miedo que afloja».

## Cómo se juzga
- Contra la misma operación los días en que no se cumple la condición, y contra el flujo de otra fecha.
- Si el bruto no cubre el costo, se corta. Se cuentan todas.
- Doce reglas: por azar se esperan 0,3 con t mayor que 2.

## Segunda ronda (escrita después de ver la primera)
Vista la primera: el flujo obligado de las 15:30 existe pero no paga; charm, vanna y 0DTE en cero; la pendiente de la gamma aparece recién desde las 13:00.
| id | Regla | Motivo |
|---|---|---|
| G4 | 14:00, a favor del día si gamma A más ETF apalancados suman flujo a favor y grande | mismo flujo, más recorrido por delante para el mismo costo |
| G5 | igual desde las 13:00 | igual |
| V4 | 09:35, a favor de vanna A × (VIX cierre − VIX apertura), sólo la parte que el salto del índice no explica, si es grande | vanna con la caída real de volatilidad, no supuesta |
| V5 | V4 sólo si el VIX abre más bajo | el caso de los capítulos |
| R1 | Fed: vender 14:45, lo contrario de V3 | **elegida mirando V3**; se anota aparte y se mira por año y según el movimiento de 14:00 a 14:45 |

Condiciones sobre las 19 reglas: puesto de gamma, parte que vence hoy, parte que venció ayer, vanna sobre gamma. Cuatro condiciones por 19 reglas: por azar, 2 con |t| mayor que 2 cada 38.

## Tercera ronda: errores a corregir y vías salteadas (antes de medir)
Correcciones: el Russell pasa a usar opciones de IWM (se había usado SPY). El signo de la gamma neta depende de la volatilidad que se use: se repite todo con la gamma del proveedor.
| id | Regla | Motivo |
|---|---|---|
| N1 | contra el flujo obligado grande de las 15:30 de ayer: 18:05 → 09:30, 18:05 → 15:55 y 09:31 → 15:55 | lo comprado o vendido por obligación se devuelve (Baltussen: revierte en los días siguientes) |
| N2 | 18:05 → 09:30 a favor del charm de la noche, si es grande | la cobertura que sobra al abrir |
| N3 | 09:35 → 15:55 a favor de la delta neta abierta ayer por clientes, si es grande | posiciones nuevas |
| N4 | desequilibrio de órdenes de 10 minutos en YM y RTY, contra 30 minutos, según lo que vence hoy | capítulo 6 con órdenes, no con precio; sólo desde 2025 |
| N5 | R1 (Fed 14:45) en oro, euro y bonos, y en índices a otras horas | si es real, debe haber meseta |
| N6 | comprar cada sesión de la semana del vencimiento mensual; vender la siguiente | charm y vanna de la semana grande |

## Cuarta ronda (después de ver la tercera): ¿N1 es el flujo o ir contra un día grande?
Con N1 sesión (18:05 → 15:55, contra el flujo obligado de ayer): días grandes con flujo grande a favor contra días igual de grandes sin él; con miedo alto (VIX sobre su mediana) y bajo; contra la cadena de otra fecha; y cuánto coincide con lo que ya tenemos (días de compra tras caída). N4 (órdenes): umbral que sólo mire el pasado y por mes.

## Quinta ronda: N4 en ES y NQ
La misma regla N4, sin tocar nada (10 minutos de desequilibrio, umbral de los 20 días previos, contra 30 minutos), con los ticks de ES y NQ que ya estaban en el servidor. Suma muestra a YM y RTY.
