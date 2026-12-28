# T, R y Z juntas aguantan fuera de DESC; en una cuenta de 50K conviene T original (resultado a favor) (resultado, 2026-12-28)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`CANASTA_INTRADIA_T_20261228`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/canasta_intradia_t_20261228/leer.py`, `docs/research/canasta_intradia_t_20261228/verificar.py`, `docs/research/canasta_intradia_t_20261228/patas_trz.py`, `docs/research/canasta_intradia_t_20261228/tamanos.py`.

**Veredicto: A_FAVOR: con un micro de NQ por regla, T+R+Z deja 1.214 USD por mes en REP y HOLDOUT desde 2020 (en DESC, 1.840). Cumple el criterio escrito antes de leer. Dentro de la canasta, en una Lucid Flex 50K, T original; T con causas cuando va sola o con más colchón.**

Lectura en dos preguntas: ¿gana? Sí: 1.214 USD por mes, t 3,75, p 0,0002; 1.191 con costo adverso y 967,0 sin los cinco mejores días. ¿De dónde? T pone 755 USD por mes, R 262 y Z 195. Juntas son más parejas que T sola: Sharpe 2,24 contra 1,72. Con las mismas entradas y salidas y el lado al azar da −90 USD por mes (p 0,0002).

## REP y HOLDOUT desde 2020, un micro por regla (la cuenta va con la mitad de la ventaja)
| Qué | USD por mes | t | Sharpe | Mayor caída | Trimestres ganados | Cuenta 12 meses | Pierde |
|---|---|---|---|---|---|---|---|
| T+R+Z (decide) | 1.214 | 3,75 | 2,24 | 5.749 | 0,79 | 1.374 | 0,326 |
| T+R+Z, T con causas | 1.603 | 3,81 | 2,27 | 6.756 | 0,75 | 1.544 | 0,436 |
| T original | 755,0 | 2,89 | 1,72 | 3.903 | 0,67 | 605,0 | 0,422 |
| T con causas | 1.144 | 3,1 | 1,85 | 4.794 | 0,67 | 1.118 | 0,432 |
| R | 264,0 | 1,78 | 1,06 | 3.105 | 0,62 | −13,0 | 0,843 |
| Z | 195,0 | 2,2 | 1,31 | 1.101 | 0,67 | −109,0 | 0,968 |
| Las ocho juntas | 3.563 | 3,53 | 2,11 | 13.765 | 0,75 | −254,0 | 0,939 |
| Som | 394,0 | 1,02 | 0,61 | 8.470 | 0,71 | 369,0 | 0,66 |
| Franklin | 373,0 | 1,77 | 1,06 | 3.078 | 0,62 | −244,0 | 0,823 |
| V | 254,0 | 1,5 | 0,9 | 2.796 | 0,71 | −38,0 | 0,768 |
| ORB_NQ | 755,0 | 3,2 | 1,91 | 2.711 | 0,71 | 572,0 | 0,451 |
| RUPTURA_PREVIA | 573,0 | 2,7 | 1,61 | 4.432 | 0,58 | 641,0 | 0,533 |

## T+R+Z por tramo
| Tramo | USD por mes | t | Sharpe | Mayor caída | Trimestres ganados | Cuenta 12 meses | Pierde |
|---|---|---|---|---|---|---|---|
| REP | 1.169 | 2,24 | 2,11 | 5.603 | 0,79 | 1.212 | 0,357 |
| HOLDOUT | 1.244 | 3,02 | 2,32 | 5.814 | 0,71 | 1.721 | 0,283 |
| DESC (donde se eligió) | 1.840 | 5,64 | 2,96 | 5.690 | 0,89 | 1.517 | 0,362 |

## USD por año, REP y HOLDOUT
| Año | T+R+Z | Con causas | Las ocho |
|---|---|---|---|
| 2020 | 830 | 3.790 | 7.877 |
| 2021 | 3.065 | 2.719 | 17.269 |
| 2022 | 10.154 | 15.535 | 32.077 |
| 2023 | 7.515 | 7.507 | 21.774 |
| 2024 | 8.289 | 11.081 | 22.399 |
| 2025 | 6.441 | 6.967 | 9.346 |
| 2026 | 4.639 | 6.444 | 9.375 |

## Qué se aprendió
- T+R+Z ganó los siete años y conserva 66 % de lo que dejaba en DESC.
- T original o con causas en la canasta: con causas suma 170 USD a la cuenta de 12 meses, pero pierde 44 % de las veces contra 33 %. Pasa el límite de 5 puntos escrito antes: original.
- T sola: con causas deja 1.118 USD contra 605 y pierde casi igual (43 % contra 42 %).
- Las ocho juntas ganaron los siete años y dejan casi el triple, pero caen 13.765 USD: en una cuenta de 50K pierden 94 % de las veces.

## Límites
- Todas las reglas ya se habían visto en estos meses por separado: dice que la canasta aguanta, no es un descubrimiento.
- T+R+Z salió de 383 combinaciones: lo de DESC está inflado; lo de acá, menos.
- Son dólares al precio de hoy del NQ. Las compras dejaron 774 USD por mes y las ventas 438.
- Los micros no se parten: con menos ventaja no se puede bajar de uno por regla.
- No se agrega a `config/conservacion.json`: no eran datos vírgenes.

## Sin medir
- Último holdout (desde el 2026-10-01): queda para después, por decisión de Nico.
- Repartir las ocho reglas en varias cuentas.

Frecuencia: 23,0 operaciones por mes entre las tres; en 22 % de los días con operación coinciden dos o más.
Diagnóstico de grilla: una canasta fija declarada; la elección se hizo antes y sólo en DESC (`EXPLORACION.md`).
K68: excluye — la sesión de un empalme y la siguiente.
