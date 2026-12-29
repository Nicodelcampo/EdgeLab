# Flujos obligados con fecha u hora fija: 26 reglas (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC.

**Por qué así.** En futuros casi todo horario fijo ya se midió (`flujos_hora_fija`, `fechas_obligadas`, `obligados_*`): el efecto existe a veces, pero hay pocos casos o no cubre el costo. Lo que nunca se midió acá son los flujos obligados **acción por acción**, donde la fecha se conoce antes y hay muchos casos por mes.

**Precio y costo.** Acciones por minuto (`mito0o852/OHLCV-1m`, incluye las que dejaron de cotizar), 2003-10 a 2026-03, sólo meses DESC. Lista de acciones: siempre con el mes **anterior**. Costo ida y vuelta como en `amplitud_gigantes_20261229`: 0,007 USD por acción, más el mayor entre un centavo y 1 pb, más 1 pb. En acciones fuera de las 200 más operadas, el doble de diferencia de precio y deslizamiento. Todo se mide **contra QQQ o SPY con beta 1 (SPY)**, para no confundir con la suba del mercado; se informa también sin cubrir.
Entra en la apertura del primer minuto posterior a la decisión. Promedio por día; cada día es una observación.

## A. Acciones: fecha conocida
| # | Regla | Quién está obligado | Qué se hace | Control |
|---|---|---|---|---|
| 1 | VISPERA_DIVIDENDO | Quien quiere cobrar tiene que tener la acción antes de la fecha de corte | Comprar 09:45, vender 15:55 el último día con derecho | mismas acciones 5 ruedas antes |
| 2 | DIA_SIN_DIVIDENDO | El que compró para cobrar vende al abrir y se absorbe | Comprar 09:45 → 15:55 el día de corte | 5 ruedas después |
| 3 | DIVIDENDO_ALTO | Igual que 1, sólo si paga 0,75 % o más: ahí el cobro importa | Comprar 09:45 → 15:55 la víspera | víspera de pagos chicos |
| 4 | FIN_DEL_BLOQUEO | Empleados y fondos que pueden vender recién a los 180 días de salir a bolsa | Vender 09:45 → 15:55 el primer día libre (180 días corridos) | mismas acciones 10 ruedas antes |
| 5 | BLOQUEO_ANTES | El resto se adelanta | Vender 09:45 → 15:55 en las 3 ruedas previas | ídem |
| 6 | FIN_DEL_SILENCIO | Los bancos colocadores publican recomendación de compra a los 25 días (40 antes de 2015 en empresas grandes; se usa 25 siempre desde 2003) | Comprar 09:45 → 15:55 las 2 ruedas previas | ruedas 10 a 12 posteriores |
| 7 | ENTRA_AL_SP500 | Los fondos índice compran al cierre de la víspera de la fecha efectiva | Comprar 09:45 → 15:55 ese día | 10 ruedas antes |
| 8 | YA_ENTRO | Nadie más está obligado y se devuelve | Vender 09:45 → 15:55 el día efectivo | 10 ruedas después |
| 9 | SALE_DEL_SP500 | Los fondos índice venden | Vender 09:45 → 15:55 la víspera; comprar el día efectivo | 10 ruedas antes |
| 10 | PERDEDORAS_DE_DICIEMBRE | Venta para bajar impuestos: termina con el año | Entre las 200 más operadas, vender las 20 peores del año y comprar las 20 mejores, 09:45 → 15:55, del 10 al 31 de diciembre | noviembre |
| 11 | REBOTE_DE_ENERO | Se terminó la venta por impuestos | Al revés, primeras 5 ruedas de enero | ruedas 11 a 15 |
| 12 | VIDRIERA | Fondos que muestran cartera a fin de trimestre compran lo que subió | Comprar las 20 mejores del trimestre y vender las 20 peores, 09:45 → 15:55, última rueda del trimestre | última rueda de los otros meses |

## B. Acciones: hora fija, todos los días
| # | Regla | Quién está obligado | Qué se hace | Control |
|---|---|---|---|---|
| 13 | APALANCADO_DE_UNA_ACCION | El fondo apalancado de una sola acción compensa al cierre a favor del día | En acciones con un fondo así de más de 5 millones diarios el mes anterior: a las 15:30, si va 2 % o más, seguir hasta 15:59 | mismo movimiento en acciones sin fondo |
| 14 | APALANCADO_SE_DEVUELVE | Ese empuje no trae información | Al día siguiente, contra el tramo 15:30–16:00 de la víspera, 09:30 → 10:30, mismas acciones y condición | acciones sin fondo |
| 15 | MISMA_MEDIA_HORA | Órdenes grandes partidas en varios días a la misma hora (Heston, Korajczyk y Sadka 2010) | En las 200 más operadas, cada media hora: comprar las 20 que mejor rindieron en **esa** media hora en las 20 ruedas previas, vender las 20 peores | la media hora siguiente a la propia |
| 16 | PRIMERA_Y_ULTIMA | Lo mismo, sólo 09:30–10:00 y 15:30–16:00, donde hay más órdenes | ídem | ídem |
| 17 | VIERNES_IMAN | Vencen opciones y quien las vendió cubre hacia el precio de ejercicio | Viernes, 200 más operadas: a las 14:00, si está entre 0,2 % y 1 % de un múltiplo de 5 dólares (precio 50 a 1.000), ir hacia él hasta 15:55 | lunes a jueves |
| 18 | VIERNES_GANADORAS | Los brokers cierran a la fuerza opciones de compra por vencer desde las 15:00 | Viernes 15:00 → 15:55, vender las 10 que más subieron en la semana y comprar las 10 que más cayeron | jueves |
| 19 | SIN_VENTA_CORTA | Tras tocar −10 % queda prohibido vender en corto al precio de compra hasta el final del día siguiente (regla 201, desde el 28/2/2011) | Comprar 09:45 → 15:55 el día siguiente, acciones de más de 10 millones diarios y 5 dólares | mismas caídas antes de marzo de 2011 |
| 20 | ULTIMOS_DIEZ_MINUTOS | Órdenes al cierre de fondos índice mueven sin información | En las 200: a favor de nadie: comprar a las 15:59 las 20 que más cayeron de 15:50 a 15:59 y vender las 20 que más subieron, salir 09:45 del día siguiente (capital propio, duerme una noche) | tramo 14:00–14:09 |
| 21 | ULTIMOS_DIEZ_EN_FECHA | Igual, sólo en días de rebalanceo: tercer viernes de marzo, junio, septiembre y diciembre, último día del mes y último viernes de junio | ídem | los demás días |

## C. Índices y futuros
| # | Regla | Quién está obligado | Qué se hace | Control |
|---|---|---|---|---|
| 22 | LLUVIA_DE_DIVIDENDOS | Fondos que reinvierten lo cobrado (Hartzmark y Solomon) | Comprar ES, NQ, YM y RTY 09:31 → 15:55 a las 3 semanas del día en que cortaron más empresas grandes (el pago llega en promedio 2 a 4 semanas después): días en el 20 % más alto de dólares de dividendos cortados entre 14 y 28 días antes, por percentil del año previo | el 20 % más bajo |
| 23 | QUINCENA | Aportes jubilatorios que entran con el sueldo del 15 y de fin de mes | Comprar índices 09:31 → 15:55 el primer día hábil desde el 15 y el siguiente | días 8 a 12 |
| 24 | CORTE_DE_LAS_DIEZ | Opciones de divisas que vencen 10:00 de Nueva York | 6E, 6B y 6J: a las 08:35, si está entre 0,1 y 0,3 rangos de un número redondo (medio centavo; 6J, 0,00005), ir hacia él hasta 10:00 | mismo juego 10:05 → 11:30 |
| 25 | VENTANA_PLATTS | Quien fija precio físico de crudo compra o vende de 16:00 a 16:30 de Londres | CL: seguir 11:00–11:10 hasta 11:30 y, aparte, ir contra 11:00–11:30 hasta 12:30 (Nueva York, con hora de Londres) | misma cuenta una hora antes |
| 26 | COMPRAS_DE_LA_FED | Los bancos que venden bonos a la Fed quedan con efectivo; se los publica con fecha | ES y NQ, 09:31 → 15:55 los días con compra de bonos largos anunciada, 2009-2014 y 2020-2022; ZN y ZB en venta desde el cierre de la operación hasta 15:00 | días sin compra de los mismos meses |

## Qué tiene que pasar (fijado ahora)
1. Bruto mayor que el costo.
2. Neto con t de 2,5 o más, y a favor antes y desde 2018 (si hay datos de las dos).
3. Rinde más que su control.
4. t bruto mayor que el 95 % del mejor de las 26 cuando cada día se da vuelta al azar.

La que no pasa el punto 1 se cierra sin variantes. La que pasa los cuatro se revisa a fondo: un minuto tarde, costo doble, por año, sin los 10 mejores días, y si suma al lado de T y ORB_NQ.

**Lo que espero:** 4, 13 y 19 con más chance; 15 con señal clara y sin cubrir el costo; la mayoría de C, nada.

**Límites conocidos de entrada:** la 22 usa la fecha de corte porque la de pago no es gratis; la 7 a 9 dependen de Wikipedia; vender en corto acciones recién salidas a bolsa puede ser imposible o caro, así que 4 y 5 se leen también como aviso de no comprar.
