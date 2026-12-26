# Lectura previa y lista cerrada de ideas (escrita ANTES de medir)

## Del repo
- `s2i_neon_cripto` (430 variantes): aplanar la canasta todos los días cuesta unas 60 vueltas por mes. La mejor de 32 ventanas de sesión dio Sharpe 0,37 a 10 pb; el bruto era real en 08–20 UTC (1,9 a 2,2). El camino vivo fue bajar rotación (4H/8H), no aplanar. `opus_cripto` corrigió ese 8H por costo y reloj.
- `cripto_intradia_20261212`: 9 señales de 1–8 h, ninguna paga; el rebote de liquidación no replicó en REP.
- `opus_cripto` (FC84), `opus_nuevo_cripto` (RUPTURA_NY: 370 ops, +36 pb netos, Sharpe 1,28, elegida entre 436), `hyro_dos_patas`, `cripto_tope_moneda` (la ganancia sale de pocas monedas que corren mucho) y `cripto_panico_y_canastas` (14 reglas de gestión, ninguna le gana al azar; combo + ruptura 1,46 → 1,90).
- S2I de índices: recortar el día no crea ventaja, cada tramo paga el costo entero (`mapa_tramos`). La señal diaria como filtro de reglas intradía: 10 de 174 celdas, lo esperado por azar (`swing_a_intradia`). La entrada fina ayuda a las señales de reversión, no a las de tendencia (`sniper_piloto`).

## De afuera
- Lou, Polk y Skouras (JFE 2019; leído el texto por búsqueda de términos, no entero): en acciones el momentum se gana entero de noche. Si en cripto pasara algo así, habría un tramo del día con casi toda la ganancia. https://personal.lse.ac.uk/polk/research/TugOfWar.pdf
- JRFM 19(9) 692 (leído por resumen de la página, 2/3 del texto): BTC y ETH en dos sesiones de 12 h, 300 combinaciones; no pasan la prueba por multiplicidad y el costo de equilibrio es 2 a 6 pb por lado. https://www.mdpi.com/1911-8074/19/9/692
- Quantpedia: BTC gana a las 21–23 UTC, más con tendencia y volatilidad; sin costos. El repo ya midió esa franja: no paga 12 pb. https://quantpedia.com/the-seasonality-of-bitcoin/
- Albers y otros (arXiv 2502.18625): la orden límite se llena cuando el precio va en contra; ahorra unos 2 pb por lado y sola no alcanza. https://arxiv.org/html/2502.18625v2
- Zarattini, Aziz y Barbon (página de los autores y buscador, no el trabajo completo): zona de ruido de 14 días; es la base de RUPTURA_NY. https://concretumgroup.com/beat-the-market-an-effective-intraday-momentum-strategy-for-sp500-etf-spy/
- Sin acceso: Shen, Urquhart y Wang (momentum intradía de BTC); sólo vi el resumen del buscador.

## Muerto, no se repite
Ventanas 4H del S2I con sus señales, rebote de liquidación, euforia, funding por hora, BTC lidera altcoins, gestión de canasta.

## Lista cerrada
Canastas: COMBO (pesos congelados), FC84 (rehecha) y OFI 7 días (rehecha, 6 por lado). Todo 1H, DESC 2022–2026. Costo 12 pb ida y vuelta BTC/ETH y 20 el resto; funding diario real, un tercio por corte de 8 h cruzado.
Placebo de A, B, D y E: mismos días, horas, monedas y tamaños, con los pesos barajados entre las monedas de la canasta. Vara: la conversión simple (A, 00–24 UTC).

| Id | Idea y mecanismo | Variantes |
|---|---|---|
| H | Perfil por hora UTC: ¿la ganancia se concentra? Descriptivo, sin costo | 24 × 3 |
| A | Sólo un tramo: 00–24, 00–08, 08–16, 16–24, 00–12, 12–24 UTC; 08–17 y 10–17 NY | 8 × 3 |
| B | Pocas monedas en 00–24: 3 y 1 por lado de mayor peso; las 10 más líquidas; sólo BTC/ETH; 3 por lado con mayor aumento de peso en 24 h (la señal nueva pesa más) | 5 × 3 |
| B2 | Días con volatilidad de las monedas sobre su mediana: el bruto crece con ella, el costo no | 1 × 3 |
| B3 | Sólo monedas donde las tres canastas coinciden de lado: 00–24 y 12–24 | 2 |
| C | Ruptura a favor de la señal, moneda por moneda: desde las 09:00 NY o las 00 UTC, si se movió más de k veces lo normal a esa hora (14 días), entrar; salir 17 NY o 24 UTC, o al volver al ancla. k 1 y 2. Controles: la misma ruptura en contra de la señal y en monedas sin señal | 4 × 3 |
| D | Retroceso con orden límite a 0,25 y 0,5 desvíos diarios del precio de las 00 UTC; se llena sólo si el precio atraviesa | 2 × 3 |
| E | 00–24 con stop de 1 y 2 desvíos diarios por moneda | 2 × 3 |
| F | RUPTURA_NY filtrada por la señal diaria de esa moneda: peso COMBO, FC84 y OFI (positivo); puntaje FC84 y OFI sobre la media; funding de ayer bajo su mediana de 30 días; tendencia de 14 días; canasta COMBO en ganancia en 5 días; dispersión alta; dos de tres canastas no en contra. Placebo: el filtro corrido de fecha | 10 |

Total: 78 variantes más 72 celdas descriptivas. Toda variante extra se cuenta aparte como posterior al dato.
