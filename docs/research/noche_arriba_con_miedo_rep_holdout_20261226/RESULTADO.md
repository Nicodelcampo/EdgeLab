# Noche arriba con miedo: en REP gana mucho, en HOLDOUT nada, y junta no concluye (resultado, 2026-12-26)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`NOCHE_ARRIBA_CON_MIEDO_REP_HOLDOUT_20261226`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/noche_arriba_con_miedo_rep_holdout_20261226/leer.py`, `docs/research/noche_arriba_con_miedo_rep_holdout_20261226/verificar.py`, `edgelab/sdk/regla_fija.py`.

**Veredicto: NO_CONCLUYE: en REP y HOLDOUT juntos el neto es 0,1943 R por día (p 0,1156) contra 0,3142 en DESC. LORD++ no rechaza. No va a una cuenta.**

Lectura en dos preguntas: ¿gana? No se puede afirmar: intervalo de −0,06 a 0,43 R; con costo adverso, 0,1818. REP solo da 0,6007 con 17 días y HOLDOUT −0,0032 con 35; decidía la suma. ¿De dónde? El miedo separa en la dirección esperada, sin probarse: con el VIX sobre su media 0,1943 R, debajo −0,058 (p 0,0914). Comprar sin la señal rinde 0,0321 R (p placebo 0,1122).

## Neto por día operado, promedio de los índices con señal
| Corte | Días | Operaciones | Bruto R | Neto R | Desde | Hasta | Total R | Sharpe | p | Sin señal | Total sin los 3 mejores días |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Meses nuevos (decide) | 52 | 114 | 0,2316 | 0,1943 | −0,06 | 0,43 | 10,1 | 0,4 | 0,1156 | 0,0321 | 5,66 |
| DESC | 113 | 223 | 0,3517 | 0,3142 | 0,17 | 0,455 | 35,5 | 0,89 | 0,001 | 0,0664 | 27,03 |
| REP | 17 | 42 | 0,6338 | 0,6007 | 0,208 | 0,886 | 10,21 | 1,3 | 0,004 | 0,0093 | 6,39 |
| HOLDOUT | 35 | 72 | 0,0363 | −0,0032 | −0,311 | 0,291 | −0,11 | −0,01 | 0,535 | 0,0468 | −4,44 |
| Todo | 165 | 337 | 0,3139 | 0,2764 | 0,151 | 0,402 | 45,61 | 0,7 | 0,0009 | 0,0525 | 37,13 |
| Nuevos 2006-2012 | 16 | 33 | 0,3942 | 0,3399 | −0,034 | 0,682 | 5,44 | 0,8 | 0,0854 | −0,0756 | 1,32 |
| Nuevos 2013-2019 | 15 | 31 | 0,0572 | 0,0041 | −0,605 | 0,565 | 0,06 | 0,01 | 0,5315 | 0,0646 | −3,63 |
| Nuevos 2020-2026 | 21 | 50 | 0,2324 | 0,2191 | −0,127 | 0,527 | 4,6 | 0,66 | 0,1211 | 0,097 | 0,76 |

## Con miedo contra sin miedo, misma señal
| Corte | Días con miedo | Días sin | Con miedo R | Sin miedo R | Diferencia | p |
|---|---|---|---|---|---|---|
| REP y HOLDOUT | 52 | 49 | 0,1943 | −0,058 | 0,2522 | 0,0914 |
| REP | 17 | 20 | 0,6007 | −0,0125 | 0,6133 | 0,0126 |
| HOLDOUT | 35 | 29 | −0,0032 | −0,0893 | 0,0861 | 0,3669 |

## Meses nuevos, por índice
| Índice | Operaciones | Bruto R | Neto R |
|---|---|---|---|
| ES | 36 | 0,1006 | 0,0552 |
| NQ | 39 | 0,3519 | 0,3219 |
| YM | 26 | 0,1977 | 0,1618 |
| RTY | 13 | −0,1349 | −0,1509 |

## Qué se aprendió
- Depende de pocos días: sin los tres mejores, el total de los meses nuevos baja de 10,1 a 5,66 R.
- 2014 y 2022 concentran la pérdida de HOLDOUT.
- Operó menos de lo esperado: 52 días contra unos 82, en parte (no medido) porque los bloques son cortos y una operación que podría pasar a otro no cuenta. La potencia real fue menor que la declarada.
- La regla sin filtro suma acá 101 días, no los 127 de la canasta de 15. Aquella lectura descartaba una operación sólo si salía en otro bloque, y así quedaban de más las que cierran rápido, que son las ganadoras. El motor ya lo decide por calendario.
- La versión rehecha desde los minutos coincide en las 42 operaciones de REP y las 72 de HOLDOUT.

## Límites
- No prueba que la regla no sirva: la mitad del efecto de DESC sigue dentro del intervalo.
- Los días no eran vírgenes: la regla sin filtro ya se había leído en ellos.
- El filtro de VIX se eligió mirando DESC, entre 17 contextos.
- Cruza noches y no lleva stop: no entra en una cuenta que obliga a cerrar todos los días.

## Sin medir
- La versión plana al cierre en REP o HOLDOUT.
- La regla con stop: no se mide sobre estos datos.

Frecuencia: 0,5 días por mes en los meses nuevos y 0,67 en toda la historia.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: excluye — si entre la señal y las cinco sesiones siguientes hay un empalme o un hueco, no opera.
