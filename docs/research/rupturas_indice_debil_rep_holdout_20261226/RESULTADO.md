# El filtro de índice débil no funciona fuera de DESC: saca los días buenos (resultado, 2026-12-26)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`RUPTURAS_INDICE_DEBIL_REP_HOLDOUT_20261226`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/rupturas_indice_debil_rep_holdout_20261226/leer.py`, `docs/research/rupturas_indice_debil_rep_holdout_20261226/verificar.py`, `docs/research/rupturas_indice_debil_rep_holdout_20261226/intervalo.py`.

**Veredicto: EN_CONTRA: en REP y HOLDOUT juntos los días que el filtro deja rinden 0,1913 R y los que saca 0,2471 R (diferencia −0,0558, p 0,6501); en DESC la diferencia era 0,3195. LORD++ no rechaza. No se usa.**

Lectura en dos preguntas: ¿gana? Las dos reglas con filtro suman 96,79 R contra 170,41 sin filtro, y la peor caída sube de 19,2 a 26,58 R. Ganan por la regla, no por el filtro. ¿De dónde? El filtro no separa días buenos de malos: queda debajo de lo que logra un filtro corrido en el tiempo (percentil 95 del azar: 0,2329). El intervalo de la diferencia, por meses, va de −0,294 a 0,168 R y deja afuera el efecto de DESC.

## Neto por día de cada regla, según el filtro
| Corte | Días que deja | Días que saca | Deja R | Saca R | Diferencia | Azar p95 | p |
|---|---|---|---|---|---|---|---|
| Meses nuevos (decide) | 506 | 298 | 0,1913 | 0,2471 | −0,0558 | 0,2329 | 0,6501 |
| DESC | 696 | 327 | 0,336 | 0,0165 | 0,3195 | 0,1754 | 0,002 |
| REP | 209 | 125 | 0,1188 | 0,1114 | 0,0074 | 0,3471 | 0,4908 |
| HOLDOUT | 297 | 173 | 0,2423 | 0,3451 | −0,1028 | 0,3136 | 0,7018 |
| Nuevos, ORB_NQ | 304 | 158 | 0,1627 | 0,1052 | 0,0575 | 0,1296 | 0,225 |
| Nuevos, RUPTURA_PREVIA | 202 | 140 | 0,2343 | 0,4071 | −0,1728 | 0,4325 | 0,7357 |
| Nuevos 2020-2024 | 299 | 199 | 0,3474 | 0,2209 | 0,1265 | 0,3102 | 0,2568 |
| Nuevos 2025-2026 | 121 | 86 | −0,1827 | 0,3507 | −0,5334 | 0,4452 | 0,9686 |

## Las dos reglas juntas, sin filtro y con filtro
| Corte | Total sin | Total con | R por mes sin | R por mes con | Caída sin | Caída con |
|---|---|---|---|---|---|---|
| Meses nuevos (decide) | 170,41 | 96,79 | 3,787 | 2,151 | 19,2 | 26,58 |
| DESC | 239,28 | 233,88 | 3,988 | 3,898 | 18,95 | 12,1 |
| REP | 38,76 | 24,83 | 2,153 | 1,38 | 15,0 | 17,61 |
| HOLDOUT | 131,65 | 71,96 | 4,876 | 2,665 | 12,07 | 16,44 |
| Nuevos, ORB_NQ | 66,08 | 49,46 | 1,468 | 1,099 | 6,72 | 6,37 |
| Nuevos, RUPTURA_PREVIA | 104,33 | 47,33 | 2,981 | 1,352 | 23,24 | 23,87 |
| Nuevos 2020-2024 | 147,82 | 103,87 | 5,913 | 4,155 | 19,2 | 20,88 |
| Nuevos 2025-2026 | 8,05 | −22,11 | 0,805 | −2,211 | 17,16 | 23,14 |

## Meses nuevos por año, total en R
| Año | Días que deja | Días que saca | Deja | Saca |
|---|---|---|---|---|
| 2018 | 45 | 3 | 10,67 | 1,35 |
| 2019 | 41 | 10 | 4,35 | −1,84 |
| 2020 | 72 | 32 | −9,67 | 0,03 |
| 2021 | 45 | 43 | 30,22 | 9,87 |
| 2022 | 61 | 28 | 33,18 | 14,34 |
| 2023 | 40 | 70 | 11,77 | 15,52 |
| 2024 | 81 | 26 | 38,37 | 4,2 |
| 2025 | 65 | 38 | −2,89 | 1,4 |
| 2026 | 56 | 48 | −19,22 | 28,76 |

## Qué se aprendió
- En REP la diferencia es 0,0074 y en HOLDOUT −0,1028: ninguno de los dos la muestra.
- En 2025 y 2026 fue al revés: lo que saca rindió 0,3507 R por día y lo que deja −0,1827. 2026 pesa mucho en eso.
- ORB_NQ queda a favor sin probarse (0,0575 R, p 0,225); RUPTURA_PREVIA, en contra.
- El p de DESC (0,002) no servía de prueba: el filtro se eligió entre unas 35 medidas sobre esos mismos años y el par se eligió por ser donde más ayudaba.
- El filtro rehecho desde los minutos toma la misma decisión en 804 de 804 días, y las operaciones son las mismas ya publicadas.

## Límites
- Un efecto de la mitad del de DESC queda en el borde del intervalo: no se descarta un efecto chico.
- Los meses no eran vírgenes: las dos reglas ya se habían leído ahí sin filtro.
- Las dos reglas se parecen, así que los días no son del todo independientes.
- La caída se mide sobre meses salteados puestos en orden.

## Sin medir
- El mismo filtro en las otras familias fuera de DESC.
- La versión con gamma en REP o HOLDOUT: es la misma apuesta y no se lee.

Frecuencia: 11,2 días por mes con filtro en los meses nuevos.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: excluye — la sesión con cambio de contrato no opera; el filtro usa precios sin esos saltos.
