# Oro cuando Shanghái vuelve del almuerzo: seis reglas (2026-12-30)

Escrito y subido antes de medir. Sólo DESC. Lo pidió Nico: ver a qué hora le sube el volumen al oro, qué se probó y probar otras cosas.

**La hora:** 05:30 UTC, 02:30 en Argentina; en Nueva York 01:30 en verano y 00:30 en invierno. Shanghái reabre a las 13:30 de Pekín.

**Lo ya probado (no se repite):** `docs/research/oro_0530_20261024/`: 64 pruebas de perfil y dirección con datos desde 2023 y 24 de ruptura con órdenes a los dos lados, sostenidas hasta 60 minutos. Se mueve más, pero sin dirección, y la ruptura no pagó. También se midió seguir la noche de Shanghái, seguir su primera media hora de la mañana y seguir la sesión china desde su cierre.

**Lo nuevo:** futuros desde 2008, sostener hasta las 08:15 de Nueva York en vez de una hora, y condiciones. Mirando sólo volumen y rango: el salto de volumen es de cerca de 2 veces desde 2013; entre 2008 y 2011 casi no estaba. El rango de la media hora siguiente es de 1,2 a 1,6 veces el de la anterior.

| # | Regla | Motivo | Qué hace | Control |
|---|---|---|---|---|
| 1 | ALMUERZO | Con Shanghái cerrado, el oro se mueve afuera y los chinos recién pueden ajustar a las 05:30 | Corrió 0,1 rangos o más en las dos horas previas → seguir | la misma regla dos horas antes |
| 2 | PRIMERA_MEDIA | Las órdenes grandes chinas se reparten en la tarde | La primera media hora corrió 0,06 o más → seguir | lo mismo una hora antes, con Shanghái cerrado |
| 3 | ROMPE_ALMUERZO | Volumen real que saca al precio de un rango armado con poco volumen | Primer cierre de minuto fuera del rango de las dos horas previas, hasta 90 minutos después → seguir | la misma ruptura dos horas antes |
| 4 | COMPRA_CAIDAS | El comprador físico chino compra más cuando baja | Ayer cayó 0,35 rangos o más de 08:20 a 16:00 → comprar | los mismos días, comprando tres horas antes |
| 5 | MINUTO_0230 | El primer minuto junta las órdenes chinas acumuladas en el almuerzo | Todos los días: seguir la vela de las 05:30 UTC | la vela de media hora antes |
| 6 | MINUTO_2200 | Lo mismo con las órdenes acumuladas antes de la apertura de la mañana | Todos los días: seguir la vela de la 01:00 UTC (22:00 de Argentina) | la vela de media hora antes |

**Por qué 5 y 6:** Nico aclaró, antes de medir, que se refiere a un minuto fijo todos los días. Contando sólo volumen desde 2020, los saltos contra los 15 minutos previos son: liquidación de Nueva York, 13:29 de Nueva York (6 a 7 veces); apertura de Shanghái, 22:00 de Argentina (unas 6); vuelta del almuerzo, 02:30 de Argentina (3,5 a 4, tres de cada cuatro días); y las 08:20, 08:30 y 10:00 de Nueva York (2 a 3). La liquidación ya se probó aparte (`COMEX_CIERRE_ORO`).

Todas salen a las 08:15 de Nueva York, con stop de 0,5 rangos. Una versión de cada una, sólo GC.

**Contado sin mirar ganancias:** 5,2, 7,1, 18,4, 4,1, 18,2 y 18,5 días por mes desde 2020. Ninguna cambia si se alteran los precios desde la entrada (0 de 12 días). El oro de noche es DIFÍCIL en la cuenta: hace falta ganar de 28 a 46 USD brutos por operación. MINUTO_2200 da EN VANO; se mide igual porque responde la pregunta de Nico, pero no puede pasar.

## Criterio
1. Neto con t de 2 o más, y t bruto por encima del tope de la mejor de seis por azar.
2. Gana más que su control, y p de 0,05 o menos al correr los avisos en el tiempo.
3. Neto positivo antes de 2020, en 2020-22 y desde 2023.
4. Llega en dólares a lo que pide la cuenta al lado de ORB_NQ.

La que en bruto no cubra el costo se corta sin variantes. No se abre REP ni HOLDOUT.

## Segunda mirada a ALMUERZO (escrita después de ver la primera tabla y antes de medir esto)
Resultado que la motiva: bruto +0,044 con t 3,1, neto +0,009 en toda la historia y +24 USD por operación desde 2020. No pasa el criterio. Cuatro preguntas, en `vecinas.py`:
1. **¿Es de Shanghái?** La misma regla en cada media hora, de 03:00 a 07:00 UTC. Si 05:30 no se destaca, es seguir la noche, que ya se midió.
2. **¿Se repite?** La misma regla en plata y cobre, que también cierran al almuerzo en Shanghái.
3. **¿Es meseta?** Umbral de 0,05 a 0,25 y mirada de 60 a 180 minutos.
4. **¿Es nueva?** Desde 2020, cuánto depende de sus diez mejores días y cuánto se parece a seguir la noche entera desde las 18:06.

Sigue como pista sólo si 05:30 gana más que las otras horas, y plata y cobre dan bruto positivo. Si no, se cierra.
