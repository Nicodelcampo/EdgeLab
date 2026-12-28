# Borrador de pre-registro: t_siete_causas_20261228 (`T_SIETE_CAUSAS`, 1 prueba)

Estado: PREPARADO. No se registró ninguna apertura ni se leyó nada fuera de DESC. Falta la autorización de Nico.
Frecuencia: 4,5 operaciones por mes con siete causas o más; T completa, unas 17.
Lectura en dos preguntas: Pregunta 1, si esos días ganan neto. Pregunta 2, si ganan más que los demás días de T; es la que importa.

## Regla congelada (`PLAN.json`, `leer.py`)
- Módulo T en NQ sin cambios. Puntaje: cuántas de diez causas están a favor al entrar, todas conocidas antes de la entrada (`mejorar_todas_20261227`).
- Grupo alto: siete o más. El corte no se mueve ni se leen vecinos: en DESC, ocho o más da más (+0,160, 95 operaciones), pero se eligió siete antes.
- Neto en rangos medios de 20 días, con el costo de hoy.
- DESC desde 2018: 270 operaciones a +0,0755 (t 3,7) contra +0,0248 en las otras 789. Con doble tamaño esos días, el t de T pasa de 3,6 a 4,1.

## Qué datos quedan limpios
| Datos | Estado | Operaciones esperadas |
|---|---|---|
| 1 de octubre al 13 de noviembre de 2026 | **ya leídos para T** el 2026-11-16 (26 operaciones, `fundedsyncstack_20261115/RESULTADO_HOLDOUT.md`) | no sirven como prueba limpia |
| 16 de noviembre a hoy | sin leer | unas 4 |
| REP desde 2018 | T ya vista; el puntaje, nunca | unas 80 |
| HOLDOUT intercalado desde 2018 | sin lectura encontrada para T; el puntaje, nunca | unas 125 |

Por eso la lectura es sobre REP y HOLDOUT juntos desde 2018. Los datos nuevos no entran.

## Decisión, escrita antes de leer
- `A_FAVOR`: el grupo alto gana neto con p ≤ 0,05, sigue ganando con costo adverso y rinde más que el resto con p ≤ 0,10 (meses enteros remuestreados).
- `EN_CONTRA`: el grupo alto no gana, o no rinde más que el resto.
- `NO_CONCLUYE`: lo demás.
- Uso: sólo `A_FAVOR` habilita más tamaño esos días. Con cualquier otro resultado, T sigue con un solo tamaño.

## Qué puede pasar (`leer.py chances`, meses de DESC remuestreados)
| Si la verdad es | A_FAVOR | NO_CONCLUYE | EN_CONTRA |
|---|---|---|---|
| el efecto medido | 79 % | 19 % | 2 % |
| la mitad | 41 % | 44 % | 14 % |
| las causas no sirven | 10 % | 39 % | 51 % |

## Avisos
- El puntaje salió de mirar 19 reglas, y cinco de las diez causas ya se habían visto en ellas: el efecto de DESC está inflado.
- Que el grupo alto gane solo no alcanza: T ya gana sin separar.
- Las operaciones quedan sólo en local; se publican totales.

K68: excluye — la sesión de un empalme y la siguiente.
