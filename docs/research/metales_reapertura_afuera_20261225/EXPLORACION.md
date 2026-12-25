# Los metales devuelven el golpe de la reapertura: aguanta en datos que no la eligieron

Estado: EXPLORACION, sólo días DESC; REP y HOLDOUT sin leer. 2026-12-25. Una regla congelada, una lectura (17 filas con cortes y placebos).

> **Corrección del 2026-12-25 (tarde).** El rango medio cruzaba los huecos entre tramos DESC. Rehecho con sesiones seguidas y el spread nocturno medido de SIL y MHG (`regimenes_oro_20261225/CORREGIDO.txt`): platino y paladio, bruto +0,048 (t 3,3, 482 noches): la prueba se sostiene. Futuros: neto +0,027 (t 1,9), desde 2019 +0,060 (t 2,4), años pares +0,012 (t 0,7). Las tablas de abajo son las anteriores. Ver `docs/incidents/RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md`.

## Respuesta
**La pista pasa su prueba de afuera.** En platino y paladio (2005 a 2026), que nadie había mirado, da bruto +0,044 ATR por noche (t 3,4). En oro, plata y cobre de años anteriores a la muestra original, +0,079 (t 2,6). **Lo que falta saber es el costo real de noche**: al costo del repo gana, al doble no.

## Regla
Referencia 18:05 de Nueva York. Si entre 18:06 y 20:00 el precio atraviesa 0,2 ATR, entrar en contra en el minuto siguiente y salir a las 02:00. Sin stop. Unas 6 noches por mes entre los tres metales con futuro chico.

## Prueba (OANDA, bruto en ATR, agrupado por noche)
| Corte | Noches | 1 min después | t | 15 min más tarde | t | Años + |
|---|---|---|---|---|---|---|
| **Platino + paladio** | 663 | +0,044 | 3,4 | +0,034 | 2,5 | 16/22 |
| Platino | 501 | +0,056 | 3,4 | +0,048 | 2,8 | 16/22 |
| Paladio | 327 | +0,032 | 1,7 | +0,026 | 1,3 | 13/20 |
| 2005-2011 / 2012-2018 / 2019-2026 | 153 / 295 / 215 | +0,006 / +0,044 / +0,071 | 0,2 / 2,7 / 3,2 | | | |
| **Oro + plata + cobre, antes** | 103 | +0,079 | 2,6 | +0,052 | 1,7 | 6/7 |
| Placebo, referencia 09:30 | 2.105 | +0,004 | 0,5 | +0,007 | 0,9 | 11/22 |
| Placebo, referencia 12:00 | 1.685 | +0,028 | 4,4 | +0,018 | 3,1 | 17/22 |

Sin los 10 mejores días la principal queda en +0,026.

## En futuros, neto (réplica con código propio, `NETO_FUTUROS.txt`; entrada a mercado un minuto después)
| | Noches | Bruto | Neto | t | Neto con costo x1,5 | x2 |
|---|---|---|---|---|---|---|
| MGC + SIL + MHG | 725 | +0,072 | +0,033 | 2,5 | +0,013 | −0,006 |
| Sólo plata | 403 | +0,108 | +0,070 | 3,0 | +0,050 | +0,031 |
| Desde 2019 | 280 | +0,094 | +0,064 | 2,6 | +0,049 | +0,034 |

Por operación desde 2019: MGC +43 USD (desvío 308), SIL +335 (desvío 1.281, muy grande para una cuenta de 50K), MHG +10.

## En contra
- El mediodía, otra hora flaca, también devuelve (+0,028): una parte es reversión común de horas con poco volumen. Lo propio de la reapertura sería la diferencia, cerca de +0,02 en platino y paladio.
- El recorte a metales se hizo con la reserva original ya vista. La prueba de acá es la que lo compensa.
- Platino y paladio no se midieron netos: OANDA no trae el spread y de noche es ancho.
- En divisas la misma regla no da nada (contado: bruto +0,030, t 1,9; neto +0,007, t 0,4).
- Años flojos en futuros: 2016, 2018 y 2024. En la cuenta Lucid de 50K hoy no suma (ver `futuros_flujos_hora_fija_20261225`).

## Qué sigue
1. Medir con ticks el spread de MGC, SIL y MHG entre 18:05 y 20:00 y a las 02:00. Es lo que decide.
2. Papel mientras tanto. Si el costo real es menor o igual al del repo, calcular potencia y proponer pre-registro.

Reproducir: `bajar.py <tmp>`, `probar.py <tmp>`.
