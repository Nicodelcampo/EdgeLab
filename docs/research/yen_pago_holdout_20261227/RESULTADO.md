# Yen tras el pago de los importadores: en HOLDOUT casi no gana (resultado, 2026-12-27)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`YEN_PAGO_HOLDOUT_20261227`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/yen_pago_holdout_20261227/leer.py`, `docs/research/yen_pago_holdout_20261227/verificar.py`, `edgelab/sdk/fichas.py`, `edgelab/sdk/calendario_japon.py`.

**Veredicto: NO_CONCLUYE según el criterio fijado: neto 0,0298 R en HOLDOUT (p 0,2966) contra 0,1844 en DESC y 0,1305 en REP; con costo adverso queda en −0,0028. LORD++ no rechaza. No va a una cuenta: fuera de DESC y desde 2020 deja 0,009 R.**

Lectura en dos preguntas: ¿gana? Casi nada: el bruto baja de 0,2498 a 0,0933 R y el costo se lleva dos tercios. Desde 2020 HOLDOUT da −0,068 R. ¿De dónde? De los días de pago, pero poco: los otros días a la misma hora dan −0,0369 R (p placebo 0,0848). El sentido se repite en los tres bloques; el tamaño no.

## R por operación (1 R es el stop); decide sólo la fila HOLDOUT
| Corte | Ops | Bruto R | Neto R | t | Total R | Neto sin las 3 mejores | USD por contrato |
|---|---|---|---|---|---|---|---|
| **HOLDOUT (decide)** | 114 | 0,093 | 0,03 | 0,5 | 3,4 | −0,01 | 30 |
| REP | 66 | 0,195 | 0,131 | 1,2 | 8,6 | −0,002 | 53 |
| DESC | 224 | 0,25 | 0,184 | 3,9 | 41,3 | 0,139 | 103 |
| Fuera de DESC | 180 | 0,131 | 0,067 | 1,2 | 12,0 | 0,017 | 38 |
| Fuera de DESC, desde 2020 | 62 | 0,091 | 0,009 | 0,1 | 0,5 | −0,062 | 14 |
| Fuera de DESC, día 25 | 92 | 0,018 | −0,044 | −0,7 | −4,1 | −0,098 | −7 |
| Fuera de DESC, último hábil | 88 | 0,249 | 0,183 | 2,1 | 16,1 | 0,086 | 86 |
| HOLDOUT hasta 2012 | 35 | 0,17 | 0,129 | 1,1 | 4,5 | 0,014 | 82 |
| HOLDOUT 2013-2019 | 40 | 0,105 | 0,038 | 0,5 | 1,5 | −0,047 | 20 |
| HOLDOUT desde 2020 | 39 | 0,013 | −0,068 | −0,7 | −2,6 | −0,169 | −6 |
| HOLDOUT, día 25 | 54 | 0,029 | −0,034 | −0,4 | −1,8 | −0,114 | 11 |
| HOLDOUT, último hábil | 60 | 0,151 | 0,087 | 1,1 | 5,2 | 0,025 | 47 |
| Los tres bloques | 404 | 0,197 | 0,132 | 3,7 | 53,3 | 0,099 | 74 |

## Qué se aprendió
- La potencia era 0,90 con el efecto de DESC: un neto de 0,0298 descarta en la práctica que la ventaja sea de ese tamaño.
- El último hábil da positivo en los tres bloques y el día 25 sólo en DESC. Es una lectura hecha después de mirar: no se congela una regla nueva con eso, porque ya no quedan meses para probarla.
- La versión rehecha vela por vela coincide en 114 de 114 operaciones.

## Límites
- La mitad del efecto de DESC tenía potencia 0,36: una ventaja chica sigue siendo posible, pero no paga el costo.
- El total de los tres bloques está inflado, porque la regla se eligió en DESC.

## Sin medir
- Operación en vivo o en papel.

Frecuencia: 1,9 operaciones por mes en HOLDOUT.
Diagnóstico de grilla: una regla fija; sin elección de parámetros en esta campaña.
K68: excluye — sesión con cambio de contrato, la siguiente y las que siguen a un hueco.
