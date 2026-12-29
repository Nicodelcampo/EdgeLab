# Quién se quedó con la subasta del Tesoro (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC.

**Ya medido y no se repite:** el ciclo de precio alrededor de la subasta y seguir la reacción de las 13:00.
**Dato nuevo:** `SUBASTAS.csv` (API pública fiscaldata del Tesoro): cuánto se llevaron los operadores primarios, los indirectos y los directos en cada subasta de notas y bonos, con hora de cierre. Se publica unos 2 minutos después del cierre.
**Quién está obligado:** los operadores primarios tienen que ofertar en todas. Si los clientes no aparecen, se quedan con papel que no querían y deben venderlo o cubrirlo en futuros durante horas. Si se quedan con poco, son ellos los que tienen que salir a comprar.
**Sorpresa:** parte de los operadores contra las 8 subastas previas del mismo plazo, en desvíos. LLENOS: +1 o más. VACIOS: −1 o menos. Sólo notas y bonos nominales de 2 a 30 años. Entrada 5 minutos después del cierre de la subasta.

| # | Regla | Qué se hace | Mercados | Control |
|---|---|---|---|---|
| 1 | LLENOS_VENDEN | Quedaron llenos: vender hasta las 15:55 | ZN, ZB | Vender tras subastas normales |
| 2 | VACIOS_COMPRAN | Quedaron vacíos: comprar hasta las 15:55 | ZN, ZB | Comprar tras subastas normales |
| 3 | SIGUE_DE_NOCHE | El mismo lado, de 18:30 a 08:20 | ZN, ZB | Lado al azar fijo en subastas normales |
| 4 | COLA_LARGA | Lo mismo con la distancia entre la tasa de corte y la mediana en vez de la parte de los operadores | ZN, ZB | Vender tras subastas normales |
| 5 | LLEGA_A_LA_BOLSA | Subastas de 7 años o más: llenos, vender índices; vacíos, comprar; hasta las 15:55 | 4 índices | El mismo lado según el signo chico (menos de 1 desvío) |
| 6 | TODAVIA_NO_CUBRIERON | Llenos y el precio no cayó en esos 5 minutos: vender | ZN, ZB | Llenos y el precio ya cayó |

**Qué tiene que pasar:** bruto mayor que el costo; neto t 2,5 o más; las dos mitades de años a favor; más que su control; bruto sobre el 95 % del mejor de seis al azar.
