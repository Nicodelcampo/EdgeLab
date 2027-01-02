# Cierre del Nasdaq con VIX alto: afuera gana un tercio y no concluye (resultado, 2026-12-29)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`CIERRE_NQ_REP_HOLDOUT_20261229`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/cierre_nq_rep_holdout_20261229/leer.py`, `docs/research/cierre_nq_rep_holdout_20261229/verificar.py`.

**Veredicto: NO_CONCLUYE: en REP y HOLDOUT juntos deja 8,46 USD netos por micro (p 0,152; se pedía 0,05), 36 % de lo que daba en DESC (23,36). No se suma a T y ORB_NQ.**

Lectura en dos preguntas: ¿gana? Poco y sin certeza: 8,46 USD por operación, t 1,13; 7,46 con costo adverso y 0,74 sin las cinco mejores. ¿De dónde? La tensión vuelve a separar para el mismo lado, sin alcanzar el corte: sin tensión pierde −4,15, diferencia 12,61 (p 0,0914; a igual año y tamaño, 0,1345).

## USD netos por operación, un micro
| Corte | Operaciones | Neto | t | p | Sin tensión | Diferencia | p de la diferencia |
|---|---|---|---|---|---|---|---|
| REP y HOLDOUT desde 2020 (decide) | 236 | 8,46 | 1,13 | 0,152 | −4,15 | 12,61 | 0,0914 |
| REP | 99 | 1,78 | 0,15 | 0,4579 | −6,96 | 8,75 | 0,2951 |
| HOLDOUT | 137 | 13,29 | 1,42 | 0,0576 | −2,34 | 15,63 | 0,079 |
| DESC (donde se encontró) | 375 | 23,36 | 3,06 | 0,0002 | −3,0 | 26,36 | 0,0002 |
| Nuevos, 2020-2022 | 149 | 14,08 | 1,46 | 0,075 | 1,59 | 12,49 | 0,1416 |
| Nuevos, desde 2023 | 87 | −1,16 | −0,1 | 0,5213 | −6,87 | 5,71 | 0,3445 |
| Nuevos, 2012-2019 | 215 | −2,71 | −0,81 | 0,769 | −4,86 | 2,15 | 0,2725 |
| Nuevos, compras | 139 | 12,04 | 1,44 | 0,081 | −7,61 | 19,65 | 0,0266 |
| Nuevos, ventas | 97 | 3,33 | 0,24 | 0,4199 | −0,06 | 3,39 | 0,4109 |

## Por año, REP y HOLDOUT
| Año | Operaciones | Neto |
|---|---|---|
| 2020 | 72 | 34,61 |
| 2021 | 16 | 25,92 |
| 2022 | 61 | −13,27 |
| 2023 | 28 | 29,54 |
| 2024 | 36 | −4,19 |
| 2025 | 12 | −63,83 |
| 2026 | 11 | −1,05 |

## Qué se aprendió
- Desde 2023 fuera de DESC no gana (−1,16 USD, 87 operaciones): casi todo lo ganado es de 2020 y principios de 2021.
- En DESC las ventas ganaban casi el triple que las compras; afuera es al revés (3,33 contra 12,04). Ese reparto era ruido.
- Al lado de T y ORB_NQ, en los mismos meses: de 832 a 889 USD por mes y Sharpe de 2,32 a 2,38. Descontadas las dos quedan 7,07 USD por operación, t 0,9.
- Medida en rangos diarios en vez de USD conserva más (0,0217 contra 0,0330; t 1,8). La unidad escrita antes era USD: no cambia la decisión.
- El verificador, desde velas y VIX crudos, da las mismas operaciones y el mismo neto.

## Límites
- Hubo 236 operaciones y no las 285 esperadas: menos días con VIX alto en esos meses. La potencia real fue algo menor que la declarada.
- Con la mitad de la ventaja, el plan daba 51 % de chance de no concluir: esto no prueba que valga cero, prueba que no alcanza para operarla.
- La suma con T y ORB_NQ es descriptiva: las dos ya se habían leído en estos meses.

## Sin medir
- Último holdout (desde el 2026-10-01): sellado hasta que Nico lo diga.
- Otros niveles, horas o mercados: no se miden sobre estos datos.

Frecuencia: 236 operaciones en 35 meses de REP y HOLDOUT: 6,7 por mes.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: excluye — la sesión de un empalme y la siguiente.
