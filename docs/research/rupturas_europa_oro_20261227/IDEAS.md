# Rupturas fuera de la apertura del Nasdaq: sólo donde el costo deja lugar

Escrito antes de medir. Sólo DESC.

## Filtro previo (`PUERTA.csv`): cuánto bruto hace falta para servir al lado de ORB_NQ
Medido con el movimiento de cada mercado y su costo, sin mirar ninguna regla. Tope razonable: ORB_NQ da 0,053 rangos de sesión por operación y ES con contexto 0,040; ninguna otra ruptura dio más.

| Queda afuera sin correr | Pide (rangos por operación) |
|---|---|
| ZN, ZB | 0,22 a 0,26 |
| Nikkei, EMD (sin contrato chico con costo cargado) | 0,14 a 0,36 |
| Gas, libra, euro, yen | 0,07 a 0,13 |
| Petróleo, plata, cobre | 0,04 a 0,09; lo medido en ellos fue de −0,02 a +0,03 |
| Índices de 12:00 a 15:55 | 0,03 a 0,05; ya medido en NQ: 0,018 |

**Pasan:** índices de 03:00 a 09:25 (0,018 a 0,038) y oro (0,024 a 0,028). El oro de noche ya se midió (−0,024 a +0,025) y el de 08:20 con contexto propio también (0,026 R de bruto contra 0,073 de costo, `orb_canasta_20261224`): no se repiten. Queda el oro en la apertura de Londres.

## Quién está obligado
1. **Apertura de Europa en los índices (03:00 de Nueva York).** Los fondos europeos ajustan a su apertura lo que pasó en Asia. Es el mismo mecanismo de ORB_NQ, en otra apertura y otras horas. La versión sin contexto ya se midió y pierde; la que tiene contexto, no.
2. **La misma, sostenida hasta las 15:55.** Más recorrido con el mismo costo.
3. **Salida del rango de Asia (18:00 a 03:00).** Las órdenes de stop se juntan en los extremos de un rango que todos ven.
4. **Oro en la apertura de Londres (03:00 a 08:15).** Londres es el mercado físico y tiene subasta a las 10:30 locales. Acá con su propio ayer y su propia noche.

## La regla (sin grilla)
La de ORB_NQ tal cual: rangos de 15 y 60 minutos, primer cierre de 5 minutos afuera, salida con dos cierres del otro lado del VWAP, stop de 0,4 rangos. Contexto: 2 de 3 (ayer de ida y vuelta, el VIX no saltó, lo que va de la sesión acompaña). A las 03:00 el tercero pide 0,05 rangos en vez de 0,1, porque pasaron 9 horas y no 15,5.

## Para seguir
Bruto mayor que lo que pide la puerta; neto con t de 2 o más desde 2018; mejor que las rupturas sin contexto y que el calendario corrido; mismo signo en años pares e impares. Con unas 14 casillas, el mejor t esperable por azar es cercano a 1,7.
