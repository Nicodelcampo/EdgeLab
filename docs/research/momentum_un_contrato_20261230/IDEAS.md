# Seis de momentum en un solo contrato por día, con contexto (2026-12-30)

Escrito y subido antes de medir. Sólo DESC.

**Motivo.** Cada una de las seis reglas de `momentum_con_motivo_20261226` sigue a alguien obligado: stops viejos que saltan, vendidos o comprados atrapados de noche, fondos apalancados que rebalancean al cierre, vendidos apretados según el COT. Solas avisan poco. El contexto (ayer de ida y vuelta, VIX sin salto, noche a favor; dos de tres) quita los días en que otro flujo compite.

**Qué cambia respecto de `tendencia_en_rebanadas_20261227`:** aquella canasta no pedía contexto e incluía cobre y petróleo. Con una por día dio +24,6 USD (t 3,6) y a la mitad no ayudaba a la cuenta.

**Ya visto, y por eso no cuenta como prueba:** con contexto las seis juntas dan +0,040 rangos netos por operación (t 2,5), y desde 2020 un contrato chico deja 15 USD en ES, 7 en YM, 9 en RTY y 28 en NQ. Las seis salieron de 583 celdas de estos mismos datos. ACUERDO y CIERRE_CONFIRMADO ya gastaron REP y HOLDOUT (bruto afuera 0,000 y +0,031).

## Reglas congeladas
| | Qué hace |
|---|---|
| **A, principal** | Primer aviso del día con contexto, un contrato. Si avisan varios índices en el mismo minuto: Russell, Dow, S&P (de más a menos lugar según `donde`). Sin Nasdaq, donde no hay lugar a esas horas |
| B | Igual, sin pedir contexto (cuánto aporta) |
| C | Igual que A, con el Nasdaq primero |
| D | Igual que A, con contratos enteros para arriesgar unos 240 USD por operación |
| E | Igual que A, hasta dos por día |

## Contra qué se compara
- **Placebo:** el mismo día del aviso se cambia por otro del mismo año, en el mismo mercado, a la misma hora, con el mismo lado y stop. 500 sorteos. Quita lo que se gana sólo por ir comprado, por la hora o por el stop.
- Las operaciones de control de esas reglas (sin el motivo) elegidas de la misma forma.

## Criterio para A
1. Neto con t de 2 o más; positivo antes de 2018, en 2018-2019, en 2020-2022 y en 2023-2026.
2. p de 0,05 o menos contra el placebo.
3. En la cuenta, conservando 28,5 % (lo que conservó el promedio de las que tenían motivo), acompaña a ORB_NQ (`en_cuenta.juzgar`).

Si falla la 3 no se pide REP, aunque pasen las otras. B a E son vecinos: no se elige el mejor.
