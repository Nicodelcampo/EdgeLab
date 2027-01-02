# Doce reglas intradía con alguien obligado a operar (escrito antes de medir)

Sólo DESC. ATR = rango medio de 20 sesiones completas (18:00 a 17:00). Una sola versión por regla, sin grilla. Stop 0,5 ATR (1 ATR si dura toda la sesión). Plano antes de 16:00.

| # | Nombre | Quién está obligado y por qué | Regla | Mercados | Control |
|---|---|---|---|---|---|
| 1 | ORO_LIQUIDADO | Fondos que venden metal para cubrir pérdidas en bolsa; cuando terminan, vuelve | Ayer (15:55 a 15:55) ES cayó 1 ATR o más y el metal 0,5 o más → comprar metal 18:05 a 15:55 | GC SI | igual caída del metal con ES sin caer |
| 2 | OPCIONES_METAL | Vendedores de opciones que cubren hasta el vencimiento de COMEX (cuarto día hábil desde el final del mes) y sujetan el precio | A las 10:00 el precio se apartó 0,2 ATR del de 18:05 → en contra hasta 13:25 | GC SI HG | los otros días |
| 3 | OPCIONES_PETROLEO | Lo mismo en NYMEX (tres días hábiles antes de que venza el futuro) | A las 10:00 se apartó 0,2 ATR → en contra hasta 14:25 | CL | los otros días |
| 4 | API_MARTES | Quien queda mal parado con el dato privado de las 16:30 y espera a la noche para salir | De 16:29 a 16:45 se movió 0,1 ATR → seguir 18:05 a 10:25 | CL | los otros días de semana |
| 5 | GAS_FIN_DE_MES | Productores que fijan el precio del mes en los últimos cinco días hábiles de contratación | Vender 09:05 a 14:25 | NG | los otros días |
| 6 | VIERNES_CIERRA | El que no puede llevar la posición al fin de semana y cierra lo ganado | A las 12:00 del viernes la semana corrió 1 ATR o más → en contra hasta 15:55 | los 15 | miércoles y jueves |
| 7 | ALIVIO_DEL_DATO | Vendedores de opciones que recompran cobertura cuando pasa el dato y baja la volatilidad | Día de inflación o empleo, VIX de la víspera sobre su media de 10 → comprar 10:00 a 15:55 | índices | mismo día con VIX bajo su media |
| 8 | VISPERA_DEL_DATO | Fondos que se cubren antes del dato | Víspera de inflación o empleo → vender 09:31 a 15:55 | índices | los otros días |
| 9 | FERIADO_AL_DIA | Fondos de contado que no pudieron operar el feriado de EE. UU. | El futuro se movió 0,2 ATR en el feriado → seguir 09:31 a 15:55 del día siguiente | índices, bonos, metales, energía | mismo movimiento en un día normal |
| 10 | RECOMPRAS_ABIERTAS | Empresas con programa de recompra que compran bajas; prohibido cerca de los balances | Fuera del período cerrado y a las 10:30 el índice bajó 0,3 ATR desde 09:30 → comprar hasta 15:45 | índices | igual baja en período cerrado |
| 11 | LIQUIDACION_VIX | Quien reemplaza opciones del SPX en la subasta de las 09:30 el día que vence el VIX | De 08:30 a 09:30 se movió 0,1 ATR → en contra 09:31 a 12:00 | índices | los otros días |
| 12 | EMISION_BONOS | Empresas que cubren la tasa vendiendo Tesoros antes de colocar deuda | Día siguiente a un feriado de lunes y primer martes del mes → vender 08:05 a 12:00 | ZN ZB | los otros martes |

Período cerrado de recompras: del día 16 del último mes del trimestre al día 24 del mes siguiente (aproximado, igual para todas las empresas).

**Criterio.** Pasa el tanteo si en años pares el bruto supera 1,0 vez el costo y le gana al control. Lo que pasa se mira en todo DESC, contra fechas al azar y con vecinas. Mirar doce reglas da por azar un mejor t cercano a 1,6 a un lado (2,6 en el 5 % más alto): menos que eso no es noticia.

# Segunda tanda (escrita antes de medir, después de ver la primera)

Fechas oficiales nuevas en `FECHAS.json`: conferencias del BCE, reuniones del Banco de Japón y hora exacta en que cada grande tecnológica presentó su balance a la SEC (informe 8-K, punto 2.02). Mismas condiciones y mismo criterio.

| # | Nombre | Quién está obligado y por qué | Regla | Mercados | Control |
|---|---|---|---|---|---|
| 13 | API_DESMENTIDO | Quien siguió el dato privado del martes y el oficial del miércoles lo contradice | API movió 0,1 ATR y el golpe oficial (10:29 a 10:36) va 0,1 al revés → seguir el oficial 10:37 a 14:25 | CL | el oficial va para el mismo lado |
| 14 | BCE_SIGUE | Fondos lentos que ajustan divisas después de la conferencia | De 07:40 a 09:30 se movió 0,25 ATR → seguir 09:31 a 15:55 | 6E 6B | igual movimiento otros días |
| 15 | JAPON_SIGUE | Lo mismo tras el Banco de Japón, con Londres y Nueva York cerrados | De 18:05 a 01:30 se movió 0,3 ATR → seguir 01:31 a 11:00 | 6J NKD | igual movimiento otras noches |
| 16 | BALANCE_GRANDE | Fondos de contado que no pueden operar hasta la apertura tras un balance de una grande | Balance entre 16:00 y 16:55 y el índice se movió 0,1 ATR de 15:59 a 16:55 → seguir 18:05 a 10:00 | NQ ES | igual movimiento sin balance |
| 17 | AVISO_ENTREGA | Especuladores comprados que deben salir antes del primer aviso de entrega | Tres últimos días hábiles antes del mes de entrega → vender 08:25 a 13:25 | GC SI HG | los mismos días de los otros meses |

Con diecisiete reglas miradas, el mejor t por azar es de 1,8 en el centro y 2,7 en el 5 % más alto.

# Prueba afuera de BCE_SIGUE (escrita antes de medir)

En DESC, con el BCE: bruto 0,152 ATR (t 2,8), control −0,023. Es la mejor de diecisiete, así que puede ser suerte. Se congela y se mira **una vez** donde no participó de la elección.

Regla traducida: decisión a la hora T. Movimiento desde T−5 minutos hasta T+105; si es de 0,25 ATR o más, seguirlo desde T+106 durante 384 minutos, stop 0,5 ATR. Con el BCE son las 07:40, 09:30, 09:31 y 15:55 de Nueva York.

| Prueba | Mercado | T | Fechas |
|---|---|---|---|
| A. El BCE antes de nuestra historia | EURUSD al contado, 2001 a 2005 (HistData; el 6E nuestro arranca en enero de 2006) | 13:45 de Fráncfort | conferencias del BCE |
| B. Banco de Inglaterra | 6B en DESC, y GBPUSD 2001 a 2005 | 12:00 de Londres | todas sus reuniones menos los días que coinciden con el BCE |
| C. Banco de Australia | AUDUSD en DESC | 14:30 de Sídney | víspera de cada vigencia publicada en miércoles |
| D. Banco de Suiza | USDCHF en DESC | 09:30 de Zúrich | revisiones trimestrales |

Se espera bruto positivo y mayor al control en el conjunto. **Pasa** si el conjunto da bruto mayor que 0,05 y mayor que el control con t de la diferencia de 1,65 o más; si no, BCE_SIGUE queda como una pista de un solo banco.
