# Ruptura previa del Nasdaq: en REP suma, pero no concluye (resultado, 2026-12-26)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`RUPTURA_PREVIA_NQ_REP_20261226`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/ruptura_previa_nq_rep_20261226/leer.py`, `docs/research/ruptura_previa_nq_holdout_20261226/regla.py`, `docs/research/ruptura_previa_nq_holdout_20261226/verificar.py`, `edgelab/sdk/regla_fija.py`.

**Veredicto: NO_CONCLUYE según el criterio fijado: neto 0,1769 R en REP (p 0,1718), cerca de la mitad que en DESC. LORD++ no rechaza (nivel 0,0036). Fuera de DESC, REP y HOLDOUT juntos dan 0,3051 R (p 0,0102, descriptivo).**

Lectura en dos preguntas: ¿gana? En REP no se puede afirmar: intervalo del neto de −0,094 a 0,47. Fuera de DESC el neto es positivo, de 0,109 a 0,507, pero se sostiene en HOLDOUT, que ya se conocía al abrir REP. ¿De dónde? En REP el contexto no se distingue: sin él la ruptura también suma, 0,0755 R (p placebo 0,2668). En DESC y en HOLDOUT perdía.

## La regla entera, desde 2020
| Corte | Ops | Neto R | Desde | Hasta | Total R | Sharpe | p | Sin contexto | Total sin las 3 mejores |
|---|---|---|---|---|---|---|---|---|---|
| DESC | 429 | 0,3274 | 0,144 | 0,517 | 140,44 | 1,79 | 0,0002 | −0,0558 | 110,84 |
| REP | 145 | 0,1769 | −0,094 | 0,47 | 25,65 | 0,84 | 0,1718 | 0,0755 | −0,68 |
| HOLDOUT | 197 | 0,3994 | 0,14 | 0,672 | 78,68 | 1,71 | 0,0136 | −0,2178 | 55,23 |
| Todo | 771 | 0,3175 | 0,188 | 0,453 | 244,77 | 1,58 | 0,0 | −0,078 | 212,72 |
| Fuera de DESC | 342 | 0,3051 | 0,109 | 0,507 | 104,33 | 1,37 | 0,0102 | −0,1077 | 75,42 |
| 2020-2024 | 571 | 0,3704 | 0,218 | 0,529 | 211,49 | 1,71 | 0,0 | −0,083 | 183,33 |
| 2025-2026 | 200 | 0,1664 | −0,084 | 0,425 | 33,27 | 1,16 | 0,0587 | −0,0636 | 2,93 |
| 2025-2026 fuera de DESC | 102 | 0,0537 | −0,279 | 0,413 | 5,48 | 0,4 | 0,3396 | −0,1104 | −21,53 |

## Total por año, en R
| Año | DESC | REP | HOLDOUT | Todo |
|---|---|---|---|---|
| 2020 | 30,667 | −10,57 | −5,127 | 14,969 |
| 2021 | 9,803 | 19,628 | 10,701 | 40,132 |
| 2022 | 20,908 | 12,627 | 27,994 | 61,529 |
| 2023 | 24,078 | 4,604 | 11,73 | 40,412 |
| 2024 | 27,185 | −3,541 | 30,806 | 54,451 |
| 2025 | 11,007 | −2,871 | 1,801 | 9,937 |
| 2026 | 16,79 | 5,776 | 0,771 | 23,337 |

## Qué se aprendió
- La regla entera suma 244,77 R en 771 operaciones y ningún año pierde. Incluye DESC, donde se eligió: está inflada.
- 2025 y 2026 siguen flojos: 0,1664 R por operación contra 0,3704 antes. Fuera de DESC quedan 0,0537 R en 102 operaciones: casi nada.
- Gana pocas veces y mucho: acierta 0,327, con hasta 16 pérdidas seguidas y una caída de −16,71 R.
- Reescrita día por día desde las velas: 145 de 145 días y lados iguales; 1 difiere en más de un centésimo de R.

## Límites
- REP se abrió sabiendo que HOLDOUT había salido a favor.
- Potencia declarada: 0,62 con el efecto medido y 0,27 con la mitad.
- REP no es del todo virgen: el ORB con contexto, pariente cercana, ya se había leído en estos meses.
- La caída de los cortes sueltos salta entre meses separados: la que vale es la de la regla entera.
- Los días de embargo entre bloques no están calculados.
- El deslizamiento de la apertura no está medido, y el stop es corto.

## Sin medir
- Operación en papel o en vivo.
- Deslizamiento real en la apertura.

Frecuencia: 10,36 operaciones por mes en REP y 9,52 en la regla entera.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: excluye — sesión con empalme, la siguiente y las que siguen a un hueco.
