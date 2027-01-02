# ¿Petróleo y oro siguen el día cuando su propio miedo está alto? (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC. No abre REP ni HOLDOUT.

**Por qué esto y no otra cosa.** Se repasó lo ya probado fuera del Nasdaq: cripto intradía, acciones, índices de Europa, bancos centrales, fechas fijas, golpes de noticia, inventarios, stops, garantías y fin de semana están medidos y no pagan. `exige` deja lugar al lado de ORB_NQ sólo a petróleo, oro e índices de Estados Unidos, y los índices son la misma clase de apuesta. Quedaba un motivo sin medir en petróleo y oro.

**Quién está obligado.** Quien vendió opciones de petróleo u oro tiene que comprar cuando sube y vender cuando baja, y ajustar antes de la liquidación (14:30 y 13:30 de Nueva York). Con miedo alto hay más opciones vendidas cerca del precio y el ajuste pesa más. Con miedo bajo suele ser al revés: el que tiene las opciones compradas vende la suba y compra la baja.

**No es calcar la regla del Nasdaq.** Cambian la medida de miedo (OVX y GVZ, no VIX), la hora de liquidación, el umbral (posición dentro de su propia historia, no un número fijo) y el stop (en rangos del mercado).

| # | Idea | Regla |
|---|---|---|
| 1 | ULTIMA_HORA petróleo | Miedo alto. A las 13:30 se mira el movimiento desde las 09:00 → seguirlo 13:32, salir 14:28 |
| 2 | ULTIMA_HORA oro | Miedo alto. A las 12:30, movimiento desde las 08:20 → seguirlo 12:32, salir 13:28 |
| 3 | TODO_EL_DIA petróleo | Miedo alto. A las 10:00, movimiento desde las 09:00 mayor que 0,25 rangos → seguirlo 10:02, salir 14:28 |
| 4 | TODO_EL_DIA oro | Miedo alto. A las 09:20, movimiento desde las 08:20 mayor que 0,25 rangos → seguirlo 09:22, salir 13:28 |
| 5 | CALMA petróleo | Miedo bajo. Igual que la 1, pero en contra |
| 6 | CALMA oro | Miedo bajo. Igual que la 2, pero en contra |

**Definiciones.** Miedo = último cierre de OVX o GVZ publicado antes de esa fecha (hasta 5 días). Alto: arriba del 60 % de toda su historia previa; bajo: debajo del 40 %; hacen falta 250 datos previos. Rango = medio de 20 sesiones. Stop 0,5 rangos. Costo por hora de `edgelab/costos.py`, en micros (MCL, MGC).
**Control:** la misma regla y el mismo lado con el miedo al revés.

## Qué tiene que pasar (fijado ahora)
1. Bruto mayor que el costo y neto con t de 2 o más.
2. Gana neto antes de 2020 y desde 2020. Si sólo gana desde 2020, tiene que ganar en 2020-2022 y en 2023-2026, y se dice.
3. El miedo separa: p ≤ 0,05 repartiendo la etiqueta al azar dentro del mismo año y tamaño de movimiento.
4. t bruto mayor que el 95 % del mejor de las seis con el lado sorteado.
5. Sirve en la cuenta: bruto desde 2020 de al menos 25 USD por MCL o 35 USD por MGC, que es lo que pide `exige` con 8 días por mes.

La que falla el punto 1 se cierra sin variantes. Si alguna pasa los cinco, recién ahí se mide al lado de T y ORB_NQ.
**Sólo informe:** plata con GVZ y gas con OVX, como réplica del motivo.

**No se mide y por qué:** órdenes grandes partidas en horas con el flujo comprador y vendedor por minuto. El dato empieza en agosto de 2025: quedan pocas ruedas de DESC y no alcanzaría para decidir.

**Lo que espero:** que la 1 vaya para su lado; que el oro no llegue al costo.
