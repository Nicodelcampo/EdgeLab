# Ideas web de Antigravity medidas

Estado: EXPLORACION, sólo DESC. No se leyó REP ni HOLDOUT; nada confirmado.

**Origen:** `docs/research/ideas_web_neon_20261222/IDEAS.md` y `SUBSTACK_HALLAZGOS.md`.
**Qué se miró:** 544 variantes y grupos, más 168 combinaciones de día y hora como control. R = rango medio de 20 sesiones. Cada familia se mide entera, con el mismo peso y sin elegir variante. Costo de micro (petróleo, gas y divisas, contrato grande).

## Respuesta
Ninguna agrega una ventaja nueva. La única que gana neto es la ruptura del Nasdaq que ya teníamos, vista por otro camino.

| Idea | Bruto desde 2020 | Neto desde 2020 | t neto | Lectura |
|---|---|---|---|---|
| Ruptura de apertura ± k, NQ (24) | +0,042 | **+0,035** | 2,2 | Gana en 24 de 24; es la ventaja ya anotada |
| Área de ruido, NQ (36) | +0,024 | +0,018 | 1,3 | Gana en 36 de 36; misma ventaja, más débil |
| Las dos en ES | +0,029 / +0,023 | +0,010 / +0,005 | 0,6 / 0,3 | Casi cero |
| Las dos en YM y RTY | ≤ +0,009 | −0,005 a −0,030 | | Pierden |
| Petróleo, ETF apalancados hacia 14:28 | −0,018 | −0,035 | −2,9 | Gastada: antes de 2020 bruto +0,017 |
| Gas, ETF apalancados hacia 14:28 | −0,012 | −0,035 | −2,7 | Gastada: antes de 2020 bruto +0,027 (t 3,4), neto −0,005 |
| Vuelta tras la liquidación, CL / NG | +0,014 / −0,009 | −0,003 / −0,031 | | No paga |
| Petróleo, miércoles de inventarios | −0,016 | −0,033 | −2,3 | Igual que los otros días |
| Noche de Shanghái a su mañana, GC / SI | +0,004 / +0,010 | −0,019 | −2,9 | No paga |
| Subasta del Tesoro a 6E y 6B | −0,003 | −0,037 | −1,9 | Igual que días sin subasta |
| Vuelta tras fixing de Londres / Tokio, 6E y 6B | +0,002 / −0,017 | −0,031 / −0,049 | | No paga |
| Modelo cúbico, 7 mercados | ≤ +0,016 | todos negativos | | No paga |
| Oro, ruptura de compresión de 60 min | −0,010 | −0,033 | −1,3 | No paga |

## La ruptura de apertura es la misma ventaja
- Contra la familia de ruptura del Nasdaq ya anotada: correlación diaria 0,84 (0,51 con filtro de contexto). Descontándola, agrega +0,007 por día (t 0,7). El área de ruido agrega cero.
- Sirve como apoyo: otra forma de entrar, publicada por otros, vuelve a ganar desde 2020 (+0,024 en 2020-22 y +0,043 en 2023-26).
- Esperar una vela de 5 minutos en contra, que era lo nuevo de la fuente, no mejora: +0,034 contra +0,036.
- Los 10 mejores días hacen la mayor parte: sin ellos queda +0,009.

## Cripto (BTC, ETH, SOL por hora, costo 10 pb)
- **Vuelta tras el vencimiento de Deribit de los viernes.** Parecía buena: +20 pb la familia, hasta +62 en una variante. El control la baja: queda 28.ª entre 168 combinaciones de día y hora, p 0,12, pierde en 2020-22 y sin los 10 mejores viernes da −10 pb. No es exclusiva del viernes: martes y miércoles dan lo mismo. Sin datos de opciones no se puede medir la versión completa.
- **Compra de las 21:00 UTC tras día rojo:** +7 a +11 pb brutos, igual que tras día verde. No cubre el costo.
- **Seguir la última hora de Nueva York:** −13 a −23 pb. Al revés quedan +3 a +13 pb netos (t bruto 1,7 a 2,2): el signo se eligió después de mirar, así que es sólo una nota.

## Lunes
- **Fin de semana agitado en cripto (z ≥ 0,75):** el rango del lunes sube de 0,78 a 1,12 en NQ, como decía el trabajo. Son 16 lunes y la ruptura no gana de forma clara (t 0,5). Predice tamaño, no dirección.
- **Comprar NQ los lunes con VIX en contango:** +0,070 (t 2,4), +0,093 desde 2020. Todos los lunes dan +0,024 (t 0,9). Contra días al azar p 0,04, que con 5 días posibles no alcanza; ES +0,017 y YM/RTY cero. Se anota, no se sigue.

## Lo que no se midió
- Regla del yen (días 5 y 10): ya está en seguimiento y falta el dato de 6J en este equipo. Por lo mismo, subastas y fixings se midieron sólo en 6E y 6B.
- Listados de Upbit, base de perpetuos, interés abierto tras cascadas y datos de cadena: faltan datos.
- Los inventarios usan el miércoles fijo; las semanas con feriado (jueves) quedan mal ubicadas. Las reglas de hora fija se midieron sin stop.
- Error corregido antes de leer: el área de ruido con VWAP salía y reentraba en la misma vela, pagando doble.

## Qué sigue
Dejar de buscar entradas nuevas de ruptura en el Nasdaq. El valor está en ejecutar la que hay.

Rehacer: `informe.py` (tabla común), `indices.py`, `otros.py`, `energia.py`, `cripto.py`, `remate.py`.
