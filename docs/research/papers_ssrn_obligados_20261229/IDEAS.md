# Papers de SSRN: quién está obligado y a qué hora (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC. No abre REP ni HOLDOUT.

**De dónde sale.** Repasé los 401 papers de `corpus/ssrn`. Casi todos hablan de libro de órdenes, pares de acciones o aprendizaje automático, sin una hora ni alguien obligado. Quedaron tres familias con regla o flujo claro. Lo que afirman los papers no es evidencia: acá se mide.

| # | Idea | Paper | Quién está obligado | Regla | Control |
|---|---|---|---|---|---|
| 1 | FED_COMPRA Russell | 0338, 0342 (operaciones de la Fed) | Los bancos que le venden bonos a la Fed: reciben efectivo y liberan lugar para financiar riesgo. La operación está anunciada de antes | Día con compra de 500 millones o más → comprar 5 minutos después de que cierra la primera (10:25, 10:35 u 11:05) | días sin compra de los mismos meses de programa (8 días o más de compras), a la hora habitual de ese mes |
| 2 | FED_COMPRA con caída | igual | Igual, pero importa más cuando hay venta y el banco es el que absorbe | Igual, sólo si el Russell baja más de 0,2 rangos contra las 16:00 de ayer al entrar | la misma caída en días sin compra |
| 3 | FED y ORB_NQ | igual | Igual: el día con efectivo nuevo la ruptura para arriba tiene quién la siga | Operaciones de compra de ORB_NQ en días con compra | compras de ORB_NQ en días sin compra de los mismos meses |
| 4 | NOTICIA 08:30 Russell | 0064 (Nasdaq y noticias) | Quien cubre inventario después del dato: el paper espera 5 minutos y entra con orden stop en el extremo reciente | Día de empleo, inflación, precios al productor, ventas minoristas, PBI, consumo o desempleo semanal. Rango 08:05-08:35. Entrar a favor de la primera salida del rango entre 08:36 y 12:00 | la misma ruptura en días sin noticia a esa hora |
| 5 | NOTICIA 10:00 Russell | 0064 | Igual | Día de ISM o JOLTS. Rango 09:35-10:05, primera salida entre 10:06 y 13:00 | igual |
| 6 | RETROCESO oro | 0022, 0400 (oro con medias) | El que sigue tendencia y espera un precio mejor para completar | Velas de 15 minutos. Precio arriba de la media de 200 y del precio promedio desde las 09:30; la vela toca la media de 50 y cierra a favor → entrar. Salir cuando una vela cierra del otro lado de la media de 50 o a las 15:55. Primera señal del día, 09:45 a 15:00. Venta en espejo | el mismo lado y hora sin que la vela toque la media de 50 |

**Definiciones.** Rango = rango medio de 20 sesiones. Salida 15:55 (4 y 5: 15:50, como el paper), stop 0,5 rangos, una operación por día, costo de `edgelab/costos.py` en micros. En 4 y 5 la entrada es en la apertura del minuto siguiente a la salida del rango, no en el precio de la orden: es lo que se puede asegurar con velas. En 6 el promedio es por tiempo y no por volumen, porque volumen en M1 está cerrado.

## Qué tiene que pasar (fijado ahora)
0. Antes de mirar ganancias: `causa.alcanza` con las fechas. La que dé EN VANO se mide sólo para informar y no puede pasar.
1. Bruto mayor que el costo y neto con t de 2 o más.
2. Gana neto antes de 2020 y desde 2020; si sólo gana desde 2020, tiene que ganar en 2020-2022 y en 2023-2026.
3. La causa separa: p ≤ 0,05.
4. t bruto mayor que el 95 % del mejor de las seis con el lado sorteado.
5. El bruto por micro desde 2020 alcanza lo que pide la cuenta.

La que falla el punto 1 se cierra sin variantes. **Sólo informe:** 1 en S&P, Nasdaq, Dow y mid caps; 4 y 5 en Nasdaq y Dow; 6 en plata.

**Límite que ya se sabe.** Las compras grandes terminaron en marzo de 2022. Desde diciembre de 2025 hay otra vez, pero de letras cortas y a las 09:20. Si 1 a 3 ganan, hoy servirían sólo mientras la Fed compre.

**Se descartó sin medir:** compras y recompras sobre los bonos mismos (`donde`: sin lugar en ZN ni ZB); recompras del Tesoro a las 14:00 (165 días desde 2024, muy pocos en DESC); cruce del precio promedio en el Nasdaq (paper 0374: usa volumen de M1, y el módulo de cruce de VWAP ya falló); pares de petróleo y derivados (valor relativo, agotado).

**Lo que espero:** que 1 vaya para arriba en bruto entre 2009 y 2014 y que en Russell no llegue a t 2; que 4 y 5 queden cerca de cero.
