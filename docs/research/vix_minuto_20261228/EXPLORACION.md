# VIX minuto a minuto (2026-12-28)

Estado: EXPLORACION (sólo DESC, octubre de 2022 a septiembre de 2026; REP y HOLDOUT no se leyeron). Ideas y criterio en `IDEAS.md`, escritos antes.

Frecuencia: la señal de apertura saldría unas 21 veces por mes; N con el VIX a favor opera menos que N sola.
Lectura en dos preguntas: Pregunta 1, seguir la apertura de NQ cuando el VIX confirma gana neto (+0,08 rangos, t 2,7 en bruto), pero gana casi lo mismo cuando desmiente. Pregunta 2, a los 15 minutos la diferencia no viene del VIX; a los 30 puede haber algo.

**Cuánto se miró:** 8 cruces de mercado y ventana, 34 filtros sobre reglas y 14 controles.

## La pista del agente local no se sostiene
| Desde las 9:30 | Diferencia NQ | ES | RTY | YM |
|---|---|---|---|---|
| 15 minutos | +0,016 (p 0,54) | +0,006 (p 0,56) | +0,002 (p 0,51) | +0,048 (p 0,24) |
| 30 minutos | +0,112 (p 0,09) | +0,150 (p 0,02) | +0,058 (p 0,04) | +0,124 (p 0,05) |

En rangos medios de 20 días: resultado cuando el VIX confirma menos resultado cuando desmiente. El p compara con repartir «confirma» al azar entre días del mismo año y de tamaño parecido.
- En puntos parecía mucho (+37,5 contra +13,5) porque los días en que el VIX confirma son días más grandes.
- A los 30 minutos los cuatro mercados van para el mismo lado en las dos mitades, pero NQ no llega al criterio y los cuatro se mueven casi juntos: es una pista débil, no cuatro.

## Como filtro de las reglas
- **N:** si el VIX se movió en contra de la operación desde las 9:30, pierde (−0,075); si se movió a favor, +0,037. Diferencia t 3,5, p 0,0005: única de 34 que pasa Benjamini-Hochberg al 10 %. Aguanta en las dos mitades y no es sólo que el precio ya venía a favor (p 0,002). Aun así N filtrada llega a t 1,5: sirve para evitar pérdidas, todavía no para operarla.
- **T:** va para el mismo lado (+0,052 contra −0,007; p 0,035), sin pasar la corrección. No se toca la boleta.
- **ORB_NQ, RUPTURA_PREVIA, Franklin, V, Q, S, A20, E:** nada. Todas juntas, p 0,06.
- R y Z no tienen suficientes operaciones desde 2022.

## Cuidado con el dato
Dukascopy sólo anota una vela cuando el VIX cambia. Con una tolerancia de 5 minutos se perdía un cuarto de las sesiones; se arrastra el último precio hasta 30. Con 5 minutos, N daba +0,110 (p 0,04) y la pista de los 15 minutos tampoco salía.

**Qué sigue:** el VIX queda como causa candidata para N y T. Con cuatro años no alcanza para más: hace falta VIX por minuto anterior a octubre de 2022.
