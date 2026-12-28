# T con siete causas o más: esos días rinden más del doble que el resto también fuera de DESC (resultado a favor) (resultado, 2026-12-28)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`T_SIETE_CAUSAS_20261228`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/t_siete_causas_20261228/leer.py`, `docs/research/t_siete_causas_20261228/verificar.py`, `docs/research/t_siete_causas_20261228/cuenta.py`.

**Veredicto: A_FAVOR: en REP y HOLDOUT juntos desde 2018, las operaciones de T con siete causas o más dejan 0,0679 rangos netos (en DESC, 0,0755) contra 0,0287 de las demás. Cumple el criterio escrito antes de leer; la diferencia sola es moderada (p 0,062).**

Lectura en dos preguntas: ¿gana? Sí: 0,0679 rangos medios por operación, t 3,0583, p 0,0002; 0,067 con costo adverso y 0,0497 sin las cinco mejores. ¿De dónde? Una parte es T, que gana siempre (0,0287 en el resto), y otra las causas: 0,0393 de diferencia (p 0,062; barajando dentro del año, 0,0552). La diferencia tiene el mismo signo en REP y en HOLDOUT.

## Rangos netos por operación
| Corte | Con 7 o más | Neto | t | Resto | Neto del resto | Diferencia | p de la diferencia | Sin las 5 mejores |
|---|---|---|---|---|---|---|---|---|
| REP y HOLDOUT (decide) | 202 | 0,0679 | 3,0583 | 596 | 0,0287 | 0,0393 | 0,062 | 0,0497 |
| REP | 90 | 0,0559 | 1,7087 | 233 | 0,0216 | 0,0344 | 0,1502 | 0,0182 |
| HOLDOUT | 112 | 0,0776 | 2,5699 | 363 | 0,0332 | 0,0444 | 0,1112 | 0,0458 |
| DESC (donde se eligió) | 270 | 0,0755 | 3,6597 | 789 | 0,0248 | 0,0507 | 0,0104 | 0,059 |

## Tamaño: t de T por día
| Corte | Un solo tamaño | Doble con 7 o más |
|---|---|---|
| REP y HOLDOUT | 3,4143 | 3,7185 |
| DESC | 3,581 | 4,065 |

## Por año, REP y HOLDOUT
| Año | Con 7 o más | Neto | Neto del resto |
|---|---|---|---|
| 2018 | 35 | 0,0771 | 0,0443 |
| 2019 | 20 | 0,0344 | 0,0062 |
| 2020 | 28 | 0,0614 | −0,0515 |
| 2021 | 19 | 0,0164 | 0,0448 |
| 2022 | 34 | 0,1027 | −0,006 |
| 2023 | 7 | 0,0287 | 0,0665 |
| 2024 | 20 | 0,1276 | 0,0648 |
| 2025 | 25 | 0,0222 | 0,0655 |
| 2026 | 14 | 0,1079 | 0,0049 |

## Qué se aprendió
- El grupo alto ganó los nueve años. Rindió más que el resto en seis de nueve; en 2021, 2023 y 2025, menos.
- Conserva 90 % de lo que ganaba en DESC y 78 % de la diferencia.
- Las diez causas, rehechas desde las velas crudas sin el código original, ponen al 99,4 % de las operaciones en el mismo grupo; con esa versión la diferencia es 0,0348.
- En una Lucid Flex 50K, 12 meses, sólo DESC (`CUENTA.csv`): pasar de un micro siempre a dos micros con siete o más sube el neto de T sola de 2.083 a 3.118 USD y el riesgo de terminar perdiendo de 14 % a 17 %. Si queda la mitad del bruto, de 719 a 893 USD y de 41 % a 51 %.

## Límites
- T sola ya se había visto en estos meses: que gane no es prueba nueva. Lo nuevo es la diferencia, y sola no pasa 5 %.
- El control más exigente por cantidad de pruebas de la familia (LibroLord, nivel 0,011) no la da por probada.
- No se agrega a `config/conservacion.json`: T no era virgen en estos meses y mediría de más.
- La mejora de cuenta no se midió fuera de DESC.

## Sin medir
- Último holdout (desde el 2026-10-01): queda para después, por decisión de Nico.
- Otros cortes del puntaje: no se miden sobre estos datos.

Frecuencia: 202 operaciones con siete causas o más en 45 meses de REP y HOLDOUT: 4,5 por mes; T completa, unas 18.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: excluye — la sesión de un empalme y la siguiente.
