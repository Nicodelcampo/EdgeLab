# LECTURA — canasta intradía sólo con reglas propias, para Lucid Flex 50K (2026-12-25)

Carril EXPLORAR, sólo DESC. Escrita **antes** de medir la canasta. No se buscan señales nuevas ni se cambian parámetros.

## Ventana que permite Lucid
`CANON.json`: cierre obligatorio 16:45 NY, sin noche. La jornada CME abre 18:00, así que 18:05–15:55 sería una sola jornada y plana antes de las 16:45; el riesgo nocturno queda igual. Por pedido, lo que necesita la noche va aparte.

## Patas que entran (regla exacta, todas planas a las 15:55 NY)
| Pata | Regla | Ops/mes | Sharpe neto DESC | Variantes miradas | REP |
|---|---|---:|---:|---:|---|
| ORB | NQ. Cierre de 5 min fuera del rango de los primeros 15 o 60 min, con 2 de 3 contextos (ayer de ida y vuelta, VIX sin salto, noche a favor). Stop 0,4 ATR; sale con 2 cierres del otro lado del VWAP o 15:55 | 13,6 | 2,60 (2018+) | ~630 en la familia | **flojo**: 0,057 R contra 0,127; p 0,108 |
| DEVUELVE | NQ, ES, YM, RTY, cada uno con su señal. Movimiento del cierre de ayer (media 15:45–15:55 menos media 15:25–15:35) mayor que 0,14 ATR: hoy al revés, 09:31 a 15:55 | 10,7 | 0,74 (0,93 en 2018+) | 234 | sin leer |
| VIERNES3 | NQ, tercer viernes: corto 09:31 a 11:00 | 1,0 | t 2,3 | 234 (la misma tanda) | sin leer |

## Patas que quedan afuera y por qué
- **Reversión de día** (`s2i_reversion`): es el 57 % de las compras de DEVUELVE. Sumarla sería apostar dos veces lo mismo. Se muestra sólo como reemplazo.
- **V** (ruptura de banda sobre el VWAP): es el módulo V del producto comercial (`INGENIERIA_INVERSA_FUNDEDSYNCSTACK.md`, línea 282). **No es propia.** Además, Sharpe −0,2 en 2025.
- **TEMPORADA tras caída:** DAX, CAC, Japón y Australia desde 20:05 o 02:05 NY; de día 03:00–11:30 baja a Sharpe 0,32. No hay micro del CME para DAX, CAC ni Australia. Aparte.
- **PÁNICO** (18:05–15:55): gana de noche; de día +0,090, t 1,7 y repite días de DEVUELVE. Aparte.
- **Gas tras liquidación** (18:30–14:25): necesita la noche; un ATR del contrato grande son ~1.650 USD y el micro no tiene costo medido. Aparte.
- **Salto del domingo:** 1,5 ops/mes, 44 % es gas, el resto 8 a 25 casos por mercado. Afuera.
- **Viernes con VIX > 20:** p corregido 0,89; los lunes dan lo mismo. No es una pata viva.
- **IBS sesión siguiente:** ya medida en Flex 50K, pierde en los tres niveles. ORB en ES, YM y RTY: baja el Sharpe en 10 de 10 canastas. ORB de cripto: cierra 17:00.

## Lista cerrada de lo que se mide
1. **Canastas:** A) 1 micro por mercado y pata (ORB 1 MNQ; DEVUELVE 1 MNQ, 1 MES, 1 MYM, 1 M2K; VIERNES3 1 MNQ). B) riesgo parejo: MNQ sólo para ORB y VIERNES3; DEVUELVE en 1 MES, 1 MYM y 1 M2K. C) la A con topes: DEVUELVE opera como mucho los 2 índices con señal más fuerte; nunca más de 1 MNQ neto (si ya hay uno abierto, la señal nueva se saltea) y no se abre nada si el día va −600 USD o peor.
2. **Aporte:** cada canasta sin una pata, y ORB sola.
3. **Elección cruzada:** las 63 combinaciones de 6 series (ORB, los 4 mercados de DEVUELVE, VIERNES3), elegir por Sharpe en años pares y medir en impares, y al revés.
4. **Reemplazo:** B con la reversión de día en lugar de DEVUELVE.
5. **Rotación:** `rotacion.py` sin tocarla, Lucid Flex 50K (consistencia 50 %, 97,60), 500 USD por cuenta, 1 y 2 cuentas; al lado T+R+Z y ORB sola.
6. **Placebo:** ORB con 0 o 1 contexto y DEVUELVE con la señal corrida de fecha.

## Contracción fijada antes de medir
Lo esperable al elegir la mejor de N por azar es un t de √(2 ln N). Se conserva 1 − (2 ln N)/t², y nunca más que lo visto en REP.
- ORB: N 630, t 4,6 → 0,39 (REP dio 0,44). **Queda 0,39.**
- DEVUELVE: N 234, t 3,6 en NQ → **0,16**; el t de la suma diaria de los cuatro es 2,6 → 0. Por vecinos publicados quedaría 0,65. Se usa 0,16 en NQ y 0,0 en los demás en el caso duro, y MITAD como caso medio.
- VIERNES3: N 234, t 2,3 → **0.**
