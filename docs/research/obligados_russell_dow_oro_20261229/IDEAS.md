# Russell, Dow y oro: quién tiene que cerrar durante horas (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC. No abre REP ni HOLDOUT.

**Por qué estos tres.** Son los que `donde` marca con lugar al lado de ORB_NQ fuera del Nasdaq y del S&P. Todas duran de 10:01 a 15:55, para que el costo pese poco.

**Qué cambia contra lo ya hecho.** `F-ESPECULADORES-APRETADOS-EXISTE-NO-PAGA` (28/12) encontró el efecto en 15 mercados (t 2,1) pero no pagaba. Usó la tabla vieja de la CFTC, que en los índices junta fondos apalancados con otros, y los dos lados. Acá se usa la tabla por clase de operador y sólo el lado que tiene quien lo sufra: fondos vendidos en índices, gestores comprados en oro. Es una segunda mirada a la misma familia y así se cuenta.

| # | Idea | Quién está obligado | Regla (mirada a las 10:00, contra las 16:00 de ayer) | Control |
|---|---|---|---|---|
| 1 | CORTOS_APRETADOS Russell | Fondos apalancados muy vendidos que pierden y recompran | Su posición en el tercio más vendido de 156 semanas y Russell sube más de 0,4 rangos → comprar | la misma suba con la posición en el tercio más comprado |
| 2 | CORTOS_APRETADOS Dow | Igual | Igual, en el Dow | igual |
| 3 | LARGOS_ATRAPADOS oro | Gestores muy comprados que pierden y venden | Su posición en el tercio más comprado y oro baja más de 0,4 rangos → vender | la misma baja con la posición en el tercio menos comprado |
| 4 | DEUDA_CARA Russell | Empresas chicas con deuda a tasa variable: quien las tiene vende cuando suben las tasas | El bono a 10 años baja más de 0,4 rangos y el Russell viene más débil que el S&P (en rangos de cada uno) → vender Russell | Russell más débil que el S&P sin que el bono baje (bono arriba de −0,1) |
| 5 | ORO_POR_EFECTIVO | Quien pierde en acciones vende oro para juntar garantías | S&P baja más de 0,75 rangos y oro baja más de 0,2 → vender oro | la misma baja del oro con el S&P sin bajar (arriba de −0,1) |
| 6 | REFUGIO oro | Carteras que se cubren y reparten la compra en horas | S&P baja más de 0,75 rangos y oro sube más de 0,2 → comprar oro | la misma suba del oro con el S&P sin bajar |

**Definiciones.** Rango = rango medio de 20 sesiones de cada mercado, así los umbrales se adaptan solos. Posición = neta sobre interés abierto, disponible desde el domingo siguiente al informe. Entrada 10:01, salida 15:55, stop 0,5 rangos, una operación por día, costo de `edgelab/costos.py` en micros (M2K, MYM, MGC). Una sola versión de cada una.

## Qué tiene que pasar (fijado ahora)
1. Bruto mayor que el costo y neto con t de 2 o más.
2. Gana neto antes de 2020 y desde 2020. Si sólo gana desde 2020, tiene que ganar en 2020-2022 y en 2023-2026, y se dice.
3. La causa separa: p ≤ 0,05 repartiendo la etiqueta al azar dentro del mismo año y tamaño de movimiento.
4. t bruto mayor que el 95 % del mejor de las seis con el lado sorteado.
5. Sirve en la cuenta: el bruto por micro desde 2020 alcanza lo que pide `exige` con los días por mes que resulten (hoy, con 3 a 5 días: 20 a 27 USD en M2K, 36 en MYM, 34 a 45 en MGC).

La que falla el punto 1 se cierra sin variantes. Si alguna pasa los cinco, se mide al lado de T y ORB_NQ.
**Sólo informe:** 1 y 2 repetidas en S&P, Nasdaq y mid caps; 3 repetida en plata, cobre, petróleo y gas.

**Se descartó sin medir:** «el Dow abre lejos del S&P por una sola acción». El Dow pesa por precio, pero no encontré a nadie obligado a operar durante horas por eso.

**Lo que espero:** que 1 y 3 vayan para su lado; que la mayoría no llegue a lo que pide la cuenta.
