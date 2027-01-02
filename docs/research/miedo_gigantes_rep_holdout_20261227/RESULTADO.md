# Miedo caro con gigantes en corto desde 2019: gana algo, pero no concluye y el tercer factor casi no agrega (resultado, 2026-12-27)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`MIEDO_GIGANTES_REP_HOLDOUT_20261227`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/miedo_gigantes_rep_holdout_20261227/leer.py`, `docs/research/miedo_gigantes_rep_holdout_20261227/verificar.py`.

**Veredicto: NO_CONCLUYE: en REP y HOLDOUT juntos, desde febrero de 2019, deja 125,82 USD netos por día con un micro en cada índice (en DESC eran 319,52), sin seguridad (t 0,81), y le gana a los demás días de miedo por sólo 46,94.**

Lectura en dos preguntas: ¿gana? No se puede afirmar: 125,82 USD por día, de −22,45 a 293,26 (p 0,0796, t 0,81). Sin los cinco mejores días, −97,31. ¿De dónde? Más del miedo que del tercer factor: los demás días de miedo dieron 78,88; la diferencia es 46,94 (p 0,3679). En REP resta y en HOLDOUT suma.

## Un micro en NQ, ES, RTY e YM, USD de hoy por día
| Corte | Días | Neto | t | Mediana | Sin los 5 mejores | Otros días de miedo | Diferencia | p de la diferencia |
|---|---|---|---|---|---|---|---|---|
| REP y HOLDOUT (decide) | 65 | 125,82 | 0,81 | 132,67 | −97,31 | 78,88 | 46,94 | 0,3679 |
| REP | 28 | 51,11 | 0,34 | 152,07 | −199,66 | 138,7 | −87,59 | 0,5841 |
| HOLDOUT | 37 | 182,36 | 0,73 | 12,03 | −227,17 | 1,27 | 181,09 | 0,1214 |
| DESC (donde se eligió) | 112 | 319,52 | 1,85 | 171,71 | 78,56 | −35,34 | 354,85 | 0,021 |

## Por índice, REP y HOLDOUT
| Índice | Días | Neto | t |
|---|---|---|---|
| NQ | 64 | 101,77 | 1,3 |
| ES | 65 | 35,33 | 0,83 |
| YM | 65 | 9,92 | 0,34 |
| RTY | 65 | −19,64 | −0,8 |

## Por año, REP y HOLDOUT
| Año | Días | Suma en USD |
|---|---|---|
| 2019 | 4 | 3.371 |
| 2020 | 21 | 4.250 |
| 2021 | 9 | −727,0 |
| 2022 | 3 | −2.383 |
| 2024 | 19 | −1.087 |
| 2025 | 5 | 2.653 |
| 2026 | 4 | 2.101 |

## Qué se aprendió
- Hipótesis de Nico: el tercer factor sería real desde 2019. El signo acompaña y conserva 39 % de lo medido, pero estos datos no la prueban ni la descartan.
- La potencia era baja (0,45 con el efecto entero) y hubo menos días de los esperados: 65 contra 84.
- Las 259 operaciones rehechas desde las velas crudas dan lo mismo.

## Límites
- Los precios de estos meses ya se habían usado en otras reglas; la combinación con ventas en corto, no.
- Un día (2021-10-08) queda en el borde del tercio y entra o sale según cómo se cuenten las 250 sesiones.
- Unos pocos días de 2019, 2020 y 2025 hacen toda la ganancia.

## Sin medir
- TERMINAL (desde 2026-10-01).
- Otros tercios, la última hora y la versión con caída de ayer: no se miden sobre estos datos.

Frecuencia: 65 días en REP y HOLDOUT desde febrero de 2019: unos 1,6 por mes de esos tramos, 6 operaciones por mes entre los cuatro índices.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: excluye — la sesión con empalme y la siguiente a un hueco no operan.
