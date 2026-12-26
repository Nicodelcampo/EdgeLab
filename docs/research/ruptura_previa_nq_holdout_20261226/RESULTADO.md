# Ruptura previa del Nasdaq: a favor en HOLDOUT, pero floja desde 2025 (resultado, 2026-12-26)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`RUPTURA_PREVIA_NQ_HOLDOUT_20261226`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/ruptura_previa_nq_holdout_20261226/regla.py`, `docs/research/ruptura_previa_nq_holdout_20261226/verificar.py`, `docs/research/ruptura_previa_nq_holdout_20261226/contraste.py`, `docs/research/ruptura_previa_nq_holdout_20261226/reciente.py`, `edgelab/sdk/regla_fija.py`.

**Veredicto: A_FAVOR según el criterio fijado: neto 0,3994 R por operación en HOLDOUT (p 0,0136) contra 0,3274 en DESC. No confirma: la lectura es informativa (A6-2) y LORD++ no rechaza (nivel 0,0109). Desde 2025 el neto baja a 0,196 R y depende de tres días.**

Lectura en dos preguntas: ¿gana? Sí en el total de HOLDOUT, también con costo adverso (0,3879 R). En 2025 y 2026, juntando DESC y HOLDOUT, no se puede afirmar: 0,196 R, intervalo de −0,075 a 0,504. ¿De dónde? Del contexto: la misma ruptura en días con 0 o 1 contexto pierde −0,2178 R. La diferencia es 0,6172 R, intervalo de 0,24 a 1,008.

## DESC y HOLDOUT, con historia continua
| Bloque | Ops | Bruto R | Neto R | Neto adverso | R por mes | Sharpe | p | Aciertos |
|---|---|---|---|---|---|---|---|---|
| DESC | 429 | 0,3754 | 0,3274 | 0,3152 | 3,053 | 1,79 | 0,0002 | 0,319 |
| HOLDOUT | 197 | 0,4446 | 0,3994 | 0,3879 | 3,7465 | 1,71 | 0,0136 | 0,34 |

## Con y sin contexto, neto en R
| Bloque | Con contexto | Sin contexto | Diferencia | Desde | Hasta | p de una cola |
|---|---|---|---|---|---|---|
| DESC | 0,3274 | −0,0558 | 0,3832 | 0,104 | 0,67 | 0,0046 |
| HOLDOUT | 0,3994 | −0,2178 | 0,6172 | 0,24 | 1,008 | 0,0018 |

## Por año, DESC y HOLDOUT juntos (REP sin leer)
| Período | Ops | Neto R | Total R | Desde | Hasta | Total sin las 3 mejores |
|---|---|---|---|---|---|---|
| 2020 | 90 | 0,284 | 25,5 | −0,085 | 0,674 | 3,3 |
| 2021 | 82 | 0,25 | 20,5 | −0,127 | 0,666 | 0,6 |
| 2022 | 98 | 0,499 | 48,9 | 0,132 | 0,883 | 27,1 |
| 2023 | 100 | 0,358 | 35,8 | −0,006 | 0,747 | 13,3 |
| 2024 | 101 | 0,574 | 58,0 | 0,143 | 1,022 | 33,1 |
| 2025 | 93 | 0,138 | 12,8 | −0,219 | 0,532 | −14,2 |
| 2026 | 62 | 0,283 | 17,6 | −0,145 | 0,747 | −2,7 |
| 2020-2024 | 471 | 0,401 | 188,7 | 0,226 | 0,585 | 161,2 |
| 2025-2026 | 155 | 0,196 | 30,4 | −0,075 | 0,504 | 3,3 |
| desde 2025-03 | 151 | 0,172 | 25,9 | −0,117 | 0,484 | −1,1 |

## Qué se aprendió
- El efecto no se achicó en HOLDOUT: 9,38 operaciones por mes y 78,68 R en total, dentro de lo esperado.
- Desde 2025 rinde cerca de la mitad que antes. La diferencia, 0,205 R, tiene un intervalo de −0,143 a 0,543: no se distingue del azar.
- Sorteando operaciones de 2020 a 2024, una racha de 155 tan mala o peor sale 0,136 de las veces. En el orden real casi no había ocurrido (0,003 de los tramos).
- El costo no explica la baja: pasó de 0,052 a 0,032 R. Bajó el bruto, de 0,453 a 0,228.
- La ganancia está concentrada: las 10 mejores operaciones de HOLDOUT suman 69,6 R y sin ellas quedan 9,07. La peor caída fue −15,44 R.
- Reescrita día por día desde las velas (`verificar.py`): 197 de 197 días y lados iguales; sólo 2 difieren en más de un centésimo de R. Los 10 días de más de esa versión son feriados, medias jornadas o noches que abrieron tarde, que la regla no opera.

## Límites
- Potencia declarada: 0,34 con la mitad del efecto medido.
- La regla y el arranque en 2020 se eligieron mirando DESC.
- HOLDOUT no es del todo virgen: otra regla de la apertura del NQ ya se había leído en estos meses.
- La mirada de 2025 en adelante y los intervalos por año se agregaron después de leer: describen, no deciden.
- El deslizamiento de la apertura no está medido, y el stop es corto.

## Sin medir
- REP (sin leer para esta regla).
- Operación en papel o en vivo.
- Deslizamiento real en la apertura.

Frecuencia: 9,38 operaciones por mes en HOLDOUT y 9,33 en DESC.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: excluye — sesión con empalme, la siguiente y las que siguen a un hueco.
