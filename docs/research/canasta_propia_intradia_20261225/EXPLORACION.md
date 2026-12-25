# Canasta intradía sólo con reglas propias, para Lucid Flex 50K (2026-12-25)

**Carril EXPLORAR, sólo DESC (1.120 días, 2019–2026). Nada confirmado.** Lista cerrada en `LECTURA.md`.

## Respuesta
**No iguala a T+R+Z.** A MITAD de la ventaja, la mejor canasta propia deja +948 USD por cuenta a 12 meses contra +1.164, y pierde más seguido (0,53 contra 0,39). **Juntar patas tampoco mejoró de forma clara a ORB sola:** DEVUELVE sube la ganancia media, pero trae días grandes que queman la cuenta.
Lo propio más defendible hoy es **ORB más el corto del tercer viernes, 1 MNQ cada una**: +834 y P(perder) 0,33. Es ORB con un agregado chico y no probado.

## Rotación: Lucid Flex 50K, consistencia 50 %, 500 USD, 1 cuenta, 1 micro
| | Ops/mes | MEDIDA: neto 12 m (P perder) | MITAD: neto 12 m (P perder) | CERO | Recorte por pata* | 1.er cobro, MITAD |
|---|---:|---|---|---|---|---:|
| **T+R+Z** (referencia) | 17,7 días | 3.503 (0,11) | **1.164 (0,39)** | 0 (0,76) | sin dato | mes 4,8 |
| ORB sola | 13,5 | 1.902 (0,14) | 648 (0,40) | −29 (0,72) | 497 (0,47) | 8,5 |
| **ORB + VIERNES3** | 14,5 | 2.328 (0,10) | **834 (0,33)** | 14 (0,70) | 509 (0,47) | 7,6 |
| A: 1 micro cada una | 24,6 | 2.193 (0,38) | 172 (0,77) | −389 (0,96) | −292 (0,90) | 5,1 |
| B: riesgo parejo, sin MNQ en DEVUELVE | 22,4 | 2.851 (0,21) | 734 (0,57) | −178 (0,89) | 57 (0,80) | 5,8 |
| C: la A con topes | 20,1 | 2.906 (0,19) | 948 (0,53) | −94 (0,84) | 79 (0,75) | 5,7 |
| B con la reversión de día | 17,2 | 2.848 (0,12) | 841 (0,47) | −153 (0,84) | 75 (0,73) | 6,9 |

- **2 cuentas con 1.000 USD:** el neto se duplica y P(perder) queda igual. A MITAD: T+R+Z 2.329, C 1.896, ORB + VIERNES3 1.667, B 1.469, ORB 1.297.
- ORB sola con 2 micros: a MITAD 1.138, pero P(perder) 0,56. Es más tamaño, no más ventaja.
- T+R+Z reproduce lo publicado (+1.164, mediana +407, 0,39). Son 600 caminos: diferencias de unos 150 USD no distinguen nada.
- Mi mínimo del día es conjunto y a 1 minuto; el de T+R+Z es la suma de mínimos, más duro. Con la suma, C a MITAD baja a 769 y B a 356: **la desventaja real frente a T+R+Z es algo mayor** que la de la tabla.

\* Conserva 0,39 de ORB, 0,16 de DEVUELVE en NQ y nada del resto. Lo fijé antes de medir con t 3,6; la regla congelada da t 2,9 en NQ, y con ese número DEVUELVE también quedaría en cero.

## Las patas y las canastas en USD (micros, precio de hoy)
| | Bruto / neto por mes | Sharpe | Sin 3 mejores meses | Pares / impares | Peor día | Días que tocan −1.200 |
|---|---:|---:|---:|---:|---:|---:|
| ORB | 677 / 623 | 1,58 | 1,81 | 1,59 / 1,62 | −2.063 | 1 |
| DEVUELVE, 4 micros | 899 / 857 | 0,93 | 0,36 | 0,51 / 1,30 | −3.936 | 40 |
| VIERNES3 | 112 / 108 | 0,90 | 0,59 | 0,25 / 1,75 | −908 | 0 |
| ORB + VIERNES3 | 788 / 731 | 1,77 | 2,24 | 1,59 / 2,06 | −2.063 | 1 |
| A | 1.687 / 1.587 | 1,52 | 1,38 | 1,13 / 1,89 | −4.825 | 39 |
| B | 1.322 / 1.231 | 1,81 | 1,84 | 1,47 / 2,23 | −3.560 | 16 |
| C | 1.200 / 1.118 | 1,73 | 1,63 | 1,32 / 2,21 | −3.478 | 17 |
| T+R+Z | sin dato / 1.190 | 2,08 | 1,75 | 2,22 / 2,00 | −1.637 | 4 |

**Diferencia de Sharpe (bloques de 21 días, intervalo del 90 %):** B menos ORB +0,23 [−0,27; +0,73]; C menos ORB +0,15 [−0,40; +0,69]; B menos T+R+Z −0,27 [−1,02; +0,55]. Ninguna se distingue de cero.

## Por qué no alcanza, si las patas se parecen poco
- **La correlación es baja:** ORB con DEVUELVE 0,09 (0,25 los 95 días en que operan ambas), con VIERNES3 0,01. En el peor 10 % de días de ORB, DEVUELVE sin MNQ pierde 47 USD de media: no compensa ni hunde.
- **Pero DEVUELVE son cuatro copias de una apuesta:** ES e YM 0,92; NQ y ES 0,84. Opera 4 días por mes con un desvío de 1.585 USD en 4 micros, contra 414 de ORB. La cuenta muere con 2.000.
- **Aporte sacando de a una (neto a MITAD, 1 cuenta):** en C, sin ORB queda 183, sin DEVUELVE 715 y sin VIERNES3 840. En B: −105, 834 y 686. **ORB sostiene todo**; en B, sacar DEVUELVE mejora.
- **Elección cruzada, 63 combinaciones:** en pares gana ORB + DEVUELVE en RTY, que en impares da 1,96 (ORB sola 1,62). En impares gana ORB + YM + RTY + VIERNES3, que en pares da 1,63 (ORB sola 1,59). Las dos veces entra ORB y la mejora fuera de la elección va de nada a poco.
- **Posiciones en contra:** 103 días con ORB y DEVUELVE abiertas a la vez; en 51 van en contra, 28 de ellos en el mismo NQ. VIERNES3 choca con un ORB largo 13 días. Por eso existe el tope de C. Lucid prohíbe lo opuesto **entre cuentas**: estas reglas van todas en la misma cuenta, nunca repartidas.

## Controles
- **Cada pata reproduce lo publicado:** DEVUELVE NQ +0,103, ES +0,053, YM +0,061, RTY +0,080 ATR; reversión 481 ops y +0,151; VIERNES3 +0,064; ORB 815 de 817 ops y 0,129 R (0,127 publicado; faltan 2 sesiones en el panel).
- **Placebo:** DEVUELVE gana 85 USD por operación; con la señal corrida de fecha, −13 (40 corridas, p 0,024, el mínimo posible). ORB sin contexto: −0,07 R.
- **Error encontrado en el ORB, sin efecto en la conclusión:** `regla.py` resta un minuto porque supone que la vela marca su final, pero marca su inicio (el volumen salta en 09:30: 719, 4.506, 3.262). Lo publicado corre con velas desde las 09:31 y sale 15:56. Las 815 salidas calzan sólo así. Con el reloj real y los mismos contextos: 0,127 R (t 4,3) contra 0,118 (t 4,1). No mira el futuro y no infla nada, pero **el robot y el papel deben usar un solo reloj**. Lo mismo puede tocar a `series.py` y `orb_canasta`.

## Qué operaría un robot (1 cuenta, hora de Nueva York)
| | ORB | VIERNES3 | DEVUELVE (sólo papel) |
|---|---|---|---|
| Contrato | 1 MNQ | 1 MNQ | 1 MES, 1 MYM, 1 M2K |
| Cuándo | todos los días | tercer viernes del mes | si el cierre de ayer se movió > 0,14 ATR |
| Señal | primer cierre de 5 min fuera del rango 09:30–09:45, o del 09:30–10:30, con vela cerrada hasta las 15:00 | ninguna más | media de 15:45–15:55 menos media de 15:25–15:35 |
| Filtro | 2 de 3: (a) ayer, entre 09:30 y 16:00, las velas de 15 min tocaron su media exponencial de 20 más que la mediana de 250 días; (b) el último cambio diario del VIX está bajo el percentil 60 de 250; (c) de 18:00 a 09:30 el precio fue más de 0,1 ATR hacia el lado de la ruptura | — | — |
| Entrada | mercado, vela siguiente, a favor | venta 09:31 | mercado 09:31, al revés de ese movimiento |
| Stop | 0,4 ATR | ninguno | ninguno |
| Salida | 2 cierres seguidos de 5 min del otro lado del VWAP desde 09:30, o 15:55 | 11:00 | 15:55 |
| Reentrada | una por rango (15 y 60), nunca dos abiertas | no | no |

ATR: rango medio de las 20 sesiones previas. Si hay un MNQ abierto, la señal nueva de MNQ se saltea. Ese tope se midió en C: sin DEVUELVE, ORB + VIERNES3 baja de 834 (P 0,33) a **715 (P 0,36)**, y 14,1 ops/mes. **Es el número que corresponde al robot.** El límite diario de Lucid no reemplaza un stop: VIERNES3 tuvo un día de −908.

## Aparte: necesitan la noche (18:05 a 15:55)
Lucid obliga a estar plano 16:45 y la jornada CME abre 18:00, así que entrarían en una sola jornada; conviene pedirlo por escrito porque `CANON.json` dice «noche: no». PÁNICO es la mejor (Sharpe 1,22). TEMPORADA tras caída no tiene micro del CME para DAX, CAC ni Australia. El gas no tiene costo medido en micro. No las medí en cuentas.

## Límites
- El REP de ORB ya salió flojo (0,057 R, p 0,108): MITAD es lo esperable, no el caso malo. DEVUELVE y VIERNES3 no tienen REP; VIERNES3 da p corregido 0,26 y casi todo en años impares.
- ORB perdía antes de 2018 y acá no se ve. Todas las patas se eligieron con estos mismos años.
- **Variantes:** 14 canastas y variantes, 63 combinaciones, 1 tamaño extra, 40 placebos y 2 relojes. Las reglas traen además ~630 (ORB), 234 y ~340.

## Sigue
1. Papel: ORB y VIERNES3 en una cuenta simulada; DEVUELVE anotada sin sumarla.
2. No buscar más canastas de índices de EE. UU. de día. Hace falta una pata de otra fuente, con un desvío diario parecido al de ORB (~400 USD por micro).
3. Fijar el reloj del ORB antes de seguir el papel.

## Filas propuestas para FACTORES (no cargadas)
1. **F-CANASTA-PROPIA-INTRADIA-LUCID** — PISTA: juntar ORB, DEVUELVE y VIERNES3 no iguala a T+R+Z ni supera claramente a ORB.
2. **F-DEVUELVE-EN-CUENTA-50K** — NO_REPETIR con 3 o 4 micros: suma media y quema más; 0,33 → 0,57 de P(perder) en B.
3. **F-ORB-RELOJ-UN-MINUTO** — corregir la documentación: lo publicado corre desde 09:31; el resultado no cambia.

Reproducir: `INTA=<panel> python patas.py <patas.pkl>`, `python canasta.py <patas.pkl> <series.npz>`, `INTA=<panel> python reloj.py <series.npz>`.
