# Ventajas en metales según papers, foros y blogs: lista cerrada antes de medir
Estado: EXPLORACION, sólo días DESC.
Escrito el 2026-12-25, después de leer las fuentes y los antecedentes del repo y antes de cualquier resultado propio. Agente 4.

## Cerradas sin medir (ya medidas en el repo o sin forma de ejecutarlas)
Noche contra día del oro (Blose), momentum de la última media hora y liquidaciones (Baltussen, Gao), dato de las 08:30, COT, ruptura de Londres, compresión de GVZ: están en FACTORES como NO_REPETIR o en seguimiento. El detalle, con enlaces, va en FUENTES.md.

## Lista cerrada
Se mide la regla tal como fue publicada, sin elegir parámetros. «Afuera» = años o metales que el autor no usó.

| # | Fuente | Regla | Afuera | Variantes |
|---|---|---|---|---|
| A | Sytnyk 2026 (subasta de Londres) | oro: vender 10:25 a 10:31 de Londres; rebote: comprar 10:31 a 10:46 si cayó 5 pb o más; vender 14:55 a 15:01; los dos cortos sólo si la mediana de 20 días de la volatilidad 09:25-10:25 pasa de 70 pb | GC 2008 a mayo 2010; OANDA 2005-2008; plata, platino y paladio | 5 + 6 (plata 12:00, 10:30 y 15:00; platino y paladio 09:45 y 14:00 juntos por hora; plata con el rebote) |
| A' | Caminschi y Heaney 2014 | seguir el primer minuto de la subasta: 10:31 a 10:35 y 15:01 a 15:05 | GC 2013 en adelante | 2 |
| B | Wei 2026 (sesiones) | Asia 00-08, Europa 08-14:30, EE. UU. 14:30 a cierre, en UTC. El signo de la sesión anterior decide la siguiente: hacia Asia, hacia Europa, hacia EE. UU., y hacia Asia sólo compras | GC y SI antes del 22-jul-2024 | 4 × 2 metales |
| C | Ma, Zhou y otros (noche de Shanghái) | signo de 15:00 a 21:30 de Pekín; seguirlo de 09:00 a 09:30 de Pekín del día siguiente (oro, plata), y de 09:00 a 15:00; cobre de 14:00 a 15:00 | desde nov-2021, y COMEX en vez de SHFE | 5 |
| D | Liquidity Hunters 2026 (reapertura) | comprar 16:30 a 19:00 NY, y 18:05 a 19:00 | GC 2008-2014; SI y HG siempre | 2 × 3 metales |
| E | Ornelas y Mauad 2017 (prima de volatilidad) | comprar oro (y plata) el día siguiente si GVZ menos volatilidad realizada de 21 ruedas, de la víspera, está por encima de su mediana previa | desde 2015 | 2 |
| F | Baur 2013; Potrykus 2024; Roesch 2013 | comprar septiembre y noviembre (afuera: 2011+); enero y agosto (afuera: agosto 2022+); 10 ruedas desde el Año Nuevo chino (afuera: 2013+) | ver regla | 3 × 2 metales |

Total previsto: 38 reglas-mercado. Si algo pasa, se agregan remates y se cuentan aparte.

## Medición
- Precio: apertura del minuto; señal con minutos ya cerrados; entrada en la apertura siguiente. Se descartan sesiones con cambio de contrato.
- Unidad: ATR (rango medio de 20 ruedas DESC previas), y puntos básicos para comparar con las fuentes.
- Costo: spread medido a la hora (MGC 3,2 ticks 03:00-08:20; SI y HG por hora) más comisión y deslizamiento de `edgelab/costos.py`. Fuera de esas horas de MGC, el spread del repo; a la reapertura, el de SPREADS.md. Son ticks de 2025-26: cargan de más al pasado, así que se muestra también un costo bajo (1,6 ticks de spread) antes de 2024.
- Placebo: misma duración y mismo lado, una hora antes y una hora después (A); feriados bancarios ingleses (A); comprar siempre en las mismas horas (B, C, E, F); la misma ventana a las 12:00 NY (D).
- Cortes: hasta el fin de la muestra del autor y después; sin 2025-26; error agrupado por día.
- Para llamarla pista: neto positivo afuera y adentro, le gana al placebo, no depende de 10 días ni de 2025-26 y aguanta un minuto tarde.
