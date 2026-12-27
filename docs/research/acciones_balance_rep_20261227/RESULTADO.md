# Ruptura de apertura en acciones con balance: replica en REP (resultado, 2026-12-27)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`ACCIONES_BALANCE_REP_20261227`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `edgelab/sdk/regla_fija.py`, `docs/research/acciones_rupturas_picos_20261226/motor.py`, `docs/research/acciones_balance_rep_20261227/verificar.py`.

**Veredicto: REPLICA según el criterio fijado: neto 0,1961 % por día operado en REP (p 0,0361; hacía falta 0,10 o menos) contra 0,1932 en DESC. Un minuto tarde sigue positiva (0,1077), así que cumple la condición de operable. LORD++, que pide 0,010937333410740489, no rechaza: no está confirmada.**

Lectura en dos preguntas: ¿gana? Sí: Sharpe 0,95, entre 0,28 y 1,82. Sin los 10 mejores días queda 0,0497. ¿De dónde? Del balance: las otras rupturas de las mismas 20 acciones, sin balance, dan −0,0158 % (p placebo 0,0025).

## Neto en % por día operado; decide sólo la primera fila
| Corte | Ops | Días | Neto | t | 1 min tarde | Sin 10 mejores días |
|---|---|---|---|---|---|---|
| **REP (decide)** | 1.763 | 561 | 0,1961 | 2,18 | 0,1077 | 0,0497 |
| DESC | 5.614 | 1.895 | 0,1932 | 3,45 | 0,0741 | 0,1271 |
| REP hasta 2010-06 | 201 | 101 | 0,5788 | 2,06 | 0,5211 | −0,0524 |
| REP 2010-07 a 2016 | 472 | 180 | 0,0668 | 0,48 | −0,0782 | −0,2057 |
| REP desde 2017 | 1.090 | 280 | 0,1411 | 1,19 | 0,0795 | −0,0649 |
| REP, comprar | 981 | 445 | 0,2435 | 2,05 | 0,1396 | 0,0421 |
| REP, vender | 782 | 415 | −0,0273 | −0,22 | −0,144 | −0,2257 |

## Qué se aprendió
- El tamaño se repite casi igual que en DESC, y las tres épocas de REP son positivas, aunque por separado sólo la primera pasa t de 2.
- En REP ganan las compras y no las ventas; en DESC era al revés. No se separa la regla por lado: sería elegir mirando REP.
- Rehecha vela por vela con otro código, coincide en 561 de 561 días, con una diferencia máxima de 0,0 %.

## Límites
- Potencia declarada: 0,73 con el efecto de DESC y 0,36 con la mitad.
- La lista de balances sólo tiene empresas que siguen cotizando, lo que favorece las compras. Es la punta que ganó en REP.
- El costo es estimado (medio spread en cada punta, comisión y deslizamiento), no medido con órdenes reales.
- Opera acciones individuales: no entra en las cuentas prop de futuros.

## Sin medir
- HOLDOUT (sellado).
- Operación en papel o en vivo.

Frecuencia: 13,36 días por mes en REP y 12,55 en DESC, con unas 40 operaciones por mes.
Diagnóstico de grilla: una regla fija; sin elección de parámetros en esta campaña.
K68: no aplica — acciones al contado; los días de división se sacan.
