# Cinco reglas con motivo en los dos horarios del Nasdaq que tienen lugar (2026-12-30)

Escrito y subido antes de medir. Sólo DESC. Nico dio el sí a buscar en NQ de 15:00 a 15:55 y de 03:00 a 08:15.

**Por qué acá:** `donde` los pone primeros al lado de ORB_NQ, con unos 25 USD brutos por operación y 8 días por mes. Ya se probó ahí y no se repite: seguir la noche, romper el rango de Asia, comprar tras una venta en la apertura europea, seguir al Nasdaq fuerte al cierre, fondos apalancados, opciones que vencen en el día, recompras y tendencia en la última hora.

| # | Regla | Quién está obligado | Qué hace | Control |
|---|---|---|---|---|
| 1 | EUROPA_TARDE | Fondos europeos: su mercado cierra 11:30 de Nueva York y lo que pasó después recién lo operan a la mañana siguiente | NQ corrió 0,3 rangos o más ayer de 11:30 a 15:55 → seguir 03:01 a 08:15 | corrió lo mismo de 09:31 a 11:30, cuando Europa estaba abierta |
| 2 | PREMERCADO | Quien tiene acciones y no opera futuros: recién puede a las 04:00, cuando abren las acciones antes de hora | De 18:06 a 04:00 corrió 0,25 o más → seguir 04:01 a 08:15 | lo mismo a la 01:00 y a las 02:00, cuando no abre nada |
| 3 | CHIPS_ASIA | Fondos europeos de chips que ajustan lo que ya hicieron Taiwán, Corea y Japón | A las 03:00 NQ va 0,1 o más y le saca 0,04 al S&P para el mismo lado → seguir 03:01 a 08:15 | NQ va 0,1 o más, pero con el S&P a la par |
| 4 | BONO_CIERRA | Carteras de acciones y bonos: el bono cierra 15:00 y el ajuste que falta se hace en acciones | ZN corrió 0,08 o más de 14:00 a 15:00 → seguir en NQ, con el signo de la relación de las 60 ruedas previas, 15:01 a 15:55 | NQ corrió 0,08 en esa hora sin aviso del bono |
| 5 | DADO_VUELTA | Los que operaron a favor de la mañana, quedaron perdiendo y no pueden pasar la noche | A las 12:00 iba 0,08 o más para un lado y a las 15:00 está del otro lado de la apertura → seguir 15:01 a 15:55 | corrió 0,15 desde las 12:00, pero para el mismo lado que la mañana |

Stop de 0,5 rangos en todas. Una versión de cada una.

**Contado antes de medir, sin mirar ganancias:** ninguna cambia si se alteran los precios desde la hora de mirar (0 de 12 días). Con los primeros umbrales, 3, 4 y 5 operaban unos dos días por mes y se bajaron antes de ver ganancias (de 0,06 a 0,04; de 0,12 a 0,08; de 0,15 a 0,08).

## Criterio
1. Neto con t de 2 o más, y t bruto por encima del tope de la mejor de cinco por azar.
2. Gana más que su control, y p de 0,05 o menos al correr los avisos en el tiempo.
3. Neto positivo antes de 2020, en 2020-22 y desde 2023.
4. Llega en dólares a lo que pide la cuenta al lado de ORB_NQ.

La que en bruto no cubra el costo se corta sin variantes. No se abre REP ni HOLDOUT.
