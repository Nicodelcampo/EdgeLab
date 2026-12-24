# Los módulos de NQ en otros mercados y el filtro de contexto

Estado: EXPLORACION (sólo DESC; nada confirmado, no se leyó REP). Unas 280 celdas de módulo por mercado y reloj, más el filtro congelado sobre cada una.

**Qué se hizo.** Once módulos con sus valores de fábrica (T, R, Z, V, N, F, C, P, E, A20, S) en 24 mercados de Dukascopy, con spread real y riesgo por operación. En Europa y Asia el reloj se corrió para que la apertura local caiga a las 09:30. Control: mismo lado, hora y duración en otras semanas. Filtro: 2 de 3 contextos (ayer ida y vuelta, VIX sin salto, noche a favor), sin tocar los cortes elegidos en NQ, contra el contexto de otras fechas.

## 1. Llevar los módulos a otras aperturas: no

| Grupo | Resultado neto |
|---|---|
| 10 índices de Europa, Asia y Australia, apertura local | 9 de 10 módulos pierden; Z +0,003 R (t 0,1) |
| DAX, CAC y FTSE con reloj de Nueva York | pierden los 10 |
| S&P, Dow y Russell | ninguno pasa de t 1,1; el bruto existe en T, N y E |

## 2. El filtro de contexto: sólo índices de EE. UU. en la sesión de Nueva York

**Error propio, corregido.** «Noche a favor» se conoce a la apertura. A20, E y S entran la mitad de las veces antes, y ahí el filtro veía el futuro. Todo lo que sigue usa entradas desde las 09:30. La nota `contexto_orb_placebo_20261223` ya lo hacía bien.

| Dónde | Bruto con | Bruto sin | p contra otras fechas | Neto con |
|---|---:|---:|---:|---:|
| NQ, S&P, Dow y Russell 2017–2026 | +0,065 | −0,003 | < 0,005 | +0,047 (t 4,2) |
| NQ, ES e YM 2008–2017 | +0,021 | 0,000 | 0,15 | −0,008 |
| **9 mercados que no son índices** (examen fijado antes) | +0,002 | 0,000 | 0,36 | −0,067 |

- **No es una ley general.** Fuera de los índices no separa nada. El oro daba +0,061 de diferencia, pero la plata da cero: se toma como suerte.
- La canasta con contexto en los cuatro índices y oro da Sharpe 1,79 (sin contexto −2,15; placebo máximo 0,47). Los cortes se eligieron en NQ en esos mismos años y con doble costo queda 0,49. No se propone.

## 3. V con contexto: se sostiene 18 años

V compra al romper la banda de ruido sobre el VWAP. Dura unos 85 minutos.

| | Ops por mes | Neto R | t | Sharpe | Placebo p95 / máximo |
|---|---:|---:|---:|---:|---:|
| 2008–2017 (NQ, ES, YM) | 16,3 | +0,041 | 2,1 | 0,91 | 0,65 / 0,89 |
| 2017–2026 (NQ, ES, YM, RTY) | 25,1 | +0,038 | 2,4 | 1,05 | 0,88 / 1,20 |
| Todo junto | 20,7 | +0,039 | 3,2 | 0,98 | – |
| V sin contexto, todo junto | 22,5 | −0,012 | −1,0 | −0,32 | – |

- **NQ y ES** cargan la ventaja: Sharpe 0,86 antes de 2017 y 1,60 después, 11 a 13 operaciones por mes. YM y RTY dan cero desde 2017. Elegir NQ y ES es mirar el resultado.
- Correlación mensual con T+R+Z: 0,12 (NQ y ES, 0,08). Sumar NQ y ES con la mitad del peso lleva T+R+Z de 2,35 a 2,74, inflado por elección.
- **Reparos.** Sólo compra: contra comprar a la misma hora otros días queda +0,036 R (t 1,7) y +0,026 R (t 1,5). Es el mejor de 9 módulos en 2008–2017. 2022, 2023, 2025 y 2026 dan cerca de cero o pierden. Aguanta 1,5 veces el costo (t 2,5) y no 3 veces.

## Qué sigue
V con contexto en NQ y ES, a papel junto con T+R+Z. No repetir los módulos en otras aperturas ni el filtro fuera de los índices de EE. UU.
