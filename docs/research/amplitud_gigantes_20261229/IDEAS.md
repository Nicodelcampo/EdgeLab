# Muchas apuestas distintas por día en las acciones más operadas (2026-12-29)

Escrito y subido **antes de medir**. Sólo días DESC, de 2003 a 2026-03 (hasta ahí llega la fuente de minutos).

## Por qué acá
- En futuros quedaron muchos efectos que existen y son chicos. Para que un efecto chico sirva hacen falta muchas apuestas que no dependan entre sí. T, R, Z y ORB_NQ son una sola: el Nasdaq en tendencia.
- Sesenta acciones muy operadas dan muchas por día, a un costo de pocos puntos básicos contra 2 a 4 % de recorrido.
- Qué cambia contra lo ya probado en acciones: antes se eligieron las que tenían volumen raro ese día (chicas y caras de operar), con rupturas de la apertura o con balance. Acá la lista son siempre las más operadas del **mes anterior**, sin elegir por lo que pasa hoy, y se mide el grupo entero.

## Lista
Cada mes: las 60 acciones con más dólares operados el mes anterior, precio mayor que 5, sin fondos cotizados. Todas las que cotizaban, también las que ya no existen. El mes anterior puede no ser DESC: sólo arma la lista y las medias.

## Reglas (una versión de cada una, sin variantes)
1. **BANDA.** Quién está obligado: los fondos grandes reparten una orden durante todo el día, y eso empuja a esa acción siempre para el mismo lado. A cada media hora de 10:00 a 15:30, si el precio está fuera del movimiento normal de esa hora (media de 14 días, desde la apertura o el cierre de ayer) y del lado correcto del precio medio del día, se entra a favor. Sale si a otra media hora volvió adentro de la banda o cruzó el precio medio, o a las 15:55. Regla pública (Zarattini y otros, 2024), hecha para el S&P.
2. **BANDA_PROPIA.** La misma, con el movimiento de la acción menos el del grupo. Si la orden es de esa acción y no del mercado, ésta tiene que ser mejor y no parecerse a T. Se opera la acción contra el QQQ.
3. **NOCHE_SE_DEVUELVE.** Quién paga: el que compra en la apertura lo que saltó de noche. A las 09:45, comprar las 10 que menos subieron de noche y vender las 10 que más, hasta 15:55.
4. **TIRONEO.** Los mismos fondos operan las mismas acciones de día durante semanas (Lou, Polk y Skouras, 2019). Cada día, comprar las 10 con mejor retorno de día en las 20 sesiones previas y vender las 10 peores, de 09:45 a 15:55.

## Controles
- 1 y 2: la señal de la misma acción corrida a otras fechas, con la misma hora y lado. 3 y 4: el orden mezclado al azar entre las 60.
- Un minuto tarde. Mitades de años y desde 2018. Relación por día con ORB_NQ y T.
- Costo por acción: comisión, diferencia de precio y deslizamiento; y el doble.

## Qué se exige
Neto positivo desde 2018 y antes; t mayor que 2,5 (la mejor de cuatro); mejor que su control con p menor que 0,05; y Sharpe de 1,5 o más en DESC, porque afuera queda cerca de un tercio. Si ninguna cubre el costo, se cierra sin variantes.

## Segunda tanda, escrita después de ver la primera y antes de medir ésta
La primera no pagó: en la acción suelta la tendencia del día no existe, y lo propio de cada una se devuelve. Queda como supuesto que **la tendencia es de la canasta, no de la acción**. Si es así, tiene que verse en otras canastas que tienen fondos apalancados encima, obligados a comprar lo que sube y vender lo que baja.

5. **BANDA_CANASTAS.** La misma BANDA, sin tocar, en los fondos cotizados sin apalancar que tienen uno apalancado de la misma canasta y que no son un índice que ya operamos: SMH, XLF, XLE, XBI, KRE, GDX, GDXJ, XOP, FXI, EEM, EWZ, TLT, GLD, SLV, USO, UNG, XLK, KWEB, FNGS, IBIT. Sólo los meses en que están entre los 200 más operados. Mismos controles y misma exigencia.
Comprobación del medidor, no cuenta como idea: BANDA en QQQ, SPY, DIA e IWM. Tiene que dar bruto a favor en QQQ desde 2018, porque eso ya se sabe.
