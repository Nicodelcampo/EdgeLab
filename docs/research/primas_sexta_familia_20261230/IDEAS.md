# Primas: revisar las cinco familias y buscar una sexta (2026-12-30)

Pedido de Nico: revisar las cinco familias de `PRIMAS_CANASTA` y buscar una sexta con motivo propio. Escrito y subido antes de medir.
Sólo DESC (REP y HOLDOUT de la canasta ya se gastaron). Los precios de otros bloques entran nada más que como pasado del indicador.
Es swing, para capital propio: no resuelve la cuenta prop intradía (`F-S2I-PRIMAS-LENTAS-NO`), por eso `exige` y `donde` no aplican.

## Parte 1: revisión (no elige nada)
Por familia: bruto, costo, Sharpe por tercios de los meses, cuánto del riesgo de la canasta pone y cómo queda la canasta sin ella.

## Parte 2: tres arreglos de construcción
No cambian la idea de cada familia, corrigen cómo está armada. Se compara la canasta arreglada con la original, mes contra mes.
1. **CALENDARIO_SIN_REPETIR.** El flujo de fin de trimestre es la misma compra de bonos que la de fin de mes, contada dos veces. Queda fin de mes y víspera de feriado.
2. **ESTACION_UN_SOLO_ORO.** El oro entra dos veces (futuro y ETF) y le saca lugar a plata y petróleo. Queda sólo el ETF.
3. **REBALANCEO_ESCALONADO.** Tres familias cambian de posición cada 21, 5 y 3 ruedas contadas desde un día cualquiera. Se promedian todos los días de arranque: saca la suerte del día. También dice cuánto del resultado era esa suerte.

## Parte 3: cuatro candidatas, una sola versión de cada una
| Idea | Quién paga y por qué | Regla | Control |
|---|---|---|---|
| **CARRY_DIVISAS** | El que se financia en moneda de tasa baja cobra por aguantar los derrumbes de esas posiciones | Ocho monedas (dólar incluido): fin de mes, comprar las 3 de tasa a tres meses más alta y vender las 3 más bajas, pesos iguales. Tasas de la OCDE, usadas con un mes entero de atraso. Suma la diferencia de tasa | Orden al azar de las monedas |
| **SEGURO_DE_BOLSA** | Fondos obligados a cubrirse pagan de más por protección | Índice PUT de CBOE (vender cada mes una opción de venta del S&P con garantía en letras), en exceso de caja y menos 0,10 % por mes de costo | Lo que gana por encima de tener el S&P con la misma sensibilidad |
| **RETROCESO_EN_TENDENCIA** | En una tendencia, los que cortan pérdidas o reequilibran venden una semana y el precio vuelve | La regla del 22/12 sin tocar (exceso de 126 ruedas mayor que cero, caída de 5 ruedas mayor que 1 desvío, 10 ruedas), pero en ocho fondos que **no la eligieron**: SLV, USO, TIP, FXA, FXB, FXE, FXY, UUP | Siempre en tendencia, y los retrocesos corridos en el tiempo |
| **COBERTURA_DE_PRODUCTORES** | El productor vende a futuro para asegurar precio y le paga al que toma ese riesgo | Oro, plata, cobre, petróleo y gas: promedio de 52 semanas de la posición neta de productores (CFTC, ya publicada); comprar las 2 donde están más vendidos y vender las 2 donde menos, a riesgo parejo, por semana | Orden al azar de los mercados |

La de productores usa el **nivel** a un año, no el cambio semanal, que ya se midió y no pagó (`F-COT-LIQUIDEZ-SEMANAL`, `F-COT-CLASES-SESION-NO`). RETROCESO viene de 660 variantes: en sus cinco fondos originales ya se vio (Sharpe 0,98) y no cuenta como prueba.

## Cómo se juzga (fijado antes)
Manda la canasta entera, no la idea suelta. La candidata entra como sexta familia con el riesgo medio de las otras cinco.
- **Pasa** si: gana neto; lo que gana sin lo que explican la canasta y el S&P tiene t ≥ 2; la canasta de seis mejora en al menos dos de tres tercios; y le gana a su control (p < 0,10).
- **Débil** si gana neto, t entre 1 y 2 y mejora dos de tres tercios. Se anota y no se retoca.
- Los arreglos se adoptan sólo si no empeoran y sacan una duplicación o suerte, no por el Sharpe.

**Alcance:** hay unos 130 meses. Para t = 2 hace falta un Sharpe propio de 0,6, y una prima real suele dar 0,3 a 0,5: puede haber una buena que quede en «débil». Que pase sigue siendo una pista, porque REP y HOLDOUT están gastados para la canasta.
Total de miradas: 7 (3 arreglos y 4 candidatas), más la revisión.
