# Canasta de las 15 reglas que operan poco: en REP y HOLDOUT suma, pero no concluye (resultado, 2026-12-26)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`CANASTA_TOTAL_REP_HOLDOUT_20261226`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/canasta_total_rep_holdout_20261226/leer.py`, `docs/research/canasta_total_rep_holdout_20261226/verificar.py`, `docs/research/canasta_total_rep_holdout_20261226/descriptivo.py`.

**Veredicto: NO_CONCLUYE: 4,75 % por año a 10 % de desvío en REP y HOLDOUT juntos (Sharpe 0,46, p 0,0745), un cuarto de lo que daba en DESC (18,89 %). El corte era p de cinco centésimas; LORD++ no rechaza. No pasa a una cuenta.**

Lectura en dos preguntas: ¿gana? Suma, sin llegar al corte: Sharpe de −0,06 a 1,18; con costo adverso, 2,16 % por año. HOLDOUT solo da 9,18 % (p 0,003) y REP −1,9 %. Decidía la suma, así que HOLDOUT solo no confirma. ¿De dónde? Las señales eligen mejor que el azar: las mismas patas en otras fechas pierden (−25,48 contra 45,5, p 0,0025, 14 patas). Parte de esa diferencia es que el azar sólo paga costos.

## Canasta de las 15 sin leer, en % de la cuenta
| Corte | Meses | % por año | Con costo adverso | Sharpe | Desde | Hasta | p | Peor mes | Total sin los 3 mejores meses |
|---|---|---|---|---|---|---|---|---|---|
| REP y HOLDOUT (decide) | 105 | 4,75 | 2,16 | 0,46 | −0,06 | 1,18 | 0,0745 | −16,37 | 22,19 |
| DESC | 143 | 18,89 | 16,16 | 1,89 | 1,42 | 2,47 | 0,0 | −8,94 | 191,38 |
| REP | 42 | −1,9 | −4,31 | −0,15 | −0,88 | 1,1 | 0,6296 | −16,37 | −18,56 |
| HOLDOUT | 63 | 9,18 | 6,47 | 1,17 | 0,61 | 1,8 | 0,003 | −4,86 | 28,86 |
| Todo | 248 | 12,9 | 10,23 | 1,25 | 0,87 | 1,69 | 0,0 | −16,37 | 232,9 |
| Nuevos 2006-2012 | 35 | 3,54 | – | 0,55 | −0,24 | 1,41 | 0,1728 | −4,86 | 0,96 |
| Nuevos 2013-2019 | 35 | 8,98 | – | 0,8 | −0,04 | 2,14 | 0,0717 | −10,98 | 7,79 |
| Nuevos 2020-2026 | 35 | 1,72 | – | 0,14 | −0,52 | 1,56 | 0,435 | −16,37 | −8,69 |

## Canasta de 18, con ORB, ruptura previa y PÁNICO, ya leídas (descriptiva)
| Corte | Meses | % por año | Con costo adverso | Sharpe | Desde | Hasta | p | Peor mes | Total sin los 3 mejores meses |
|---|---|---|---|---|---|---|---|---|---|
| REP y HOLDOUT | 105 | 7,59 | 4,97 | 0,69 | 0,12 | 1,5 | 0,0123 | −19,09 | 47,35 |
| DESC | 143 | 22,65 | 19,85 | 2,27 | 1,85 | 2,79 | 0,0 | −7,76 | 234,59 |
| REP | 42 | −0,97 | −3,43 | −0,07 | −0,76 | 1,18 | 0,575 | −19,09 | −19,45 |
| HOLDOUT | 63 | 13,3 | 10,57 | 1,74 | 1,2 | 2,39 | 0,0001 | −5,3 | 51,37 |
| Todo | 248 | 16,27 | 13,55 | 1,53 | 1,11 | 2,01 | 0,0 | −19,09 | 301,02 |

## Por pata, neto en R por día operado (descriptivo: no se eligen ganadoras)
| Pata | Días DESC | DESC | Días nuevos | REP y HOLDOUT | REP | HOLDOUT | Sharpe nuevos |
|---|---|---|---|---|---|---|---|
| NOCHE_ARRIBA | 206 | 0,1996 | 127 | 0,1088 | 0,2824 | 0,0033 | 0,45 |
| IBS_CON_MIEDO | 191 | 0,2407 | 96 | 0,0321 | −0,5914 | 0,4406 | 0,05 |
| IBS_SESION | 359 | 0,0341 | 261 | 0,0236 | 0,0621 | −0,0011 | 0,21 |
| REVERSION_DE_DIA | 202 | 0,1106 | 121 | −0,0154 | −0,0492 | 0,0101 | −0,1 |
| DEVUELVE_CON_MIEDO | 236 | 0,1069 | 143 | −0,0449 | −0,0218 | −0,0625 | −0,38 |
| SKEW25 | 295 | 0,0698 | 230 | 0,038 | −0,0566 | 0,0935 | 0,36 |
| PCR30 | 445 | 0,0522 | 307 | 0,0282 | 0,0543 | 0,013 | 0,3 |
| PRIMA_QQQ | 433 | 0,11 | 263 | 0,0699 | −0,0148 | 0,1318 | 0,37 |
| METALES_03 | 258 | 0,0687 | 196 | −0,0127 | −0,0051 | −0,0171 | −0,16 |
| ORO_MADRUGADA | 518 | 0,0926 | 368 | 0,0279 | 0,0968 | −0,0211 | 0,22 |
| ENERGIA_AL_REVES | 426 | 0,0352 | 292 | −0,001 | −0,0076 | 0,0023 | −0,02 |
| SIGUE_FED | 87 | 0,1164 | 71 | 0,0774 | −0,1217 | 0,1925 | 0,36 |
| TESTIMONIO | 46 | 0,0948 | 25 | 0,0728 | −0,0135 | 0,1064 | 0,24 |
| TESOROS_FIN_MES | 72 | 0,1635 | 60 | 0,0007 | 0,002 | 0,0001 | 0,0 |
| TERCER_VIERNES | 137 | 0,0554 | 100 | 0,0341 | −0,0211 | 0,0693 | 0,38 |
| ORB_NQ | 594 | 0,1598 | 462 | 0,1373 | 0,0634 | 0,1885 | 1,9 |
| RUPTURA_PREVIA | 429 | 0,3274 | 342 | 0,3051 | 0,1769 | 0,3994 | 1,37 |
| PANICO | 234 | 0,1732 | 112 | 0,0435 | −0,0911 | 0,1307 | 0,18 |

## Correlación mensual, toda la historia
| Pata | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 NOCHE_ARRIBA |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 IBS_CON_MIEDO | 0,01 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 3 IBS_SESION | 0,05 | 0,26 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 4 REVERSION_DE_DIA | 0,18 | 0,37 | 0,39 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 5 DEVUELVE_CON_MIEDO | 0,1 | 0,3 | 0,25 | 0,57 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 6 SKEW25 | −0,01 | 0,3 | 0,07 | 0,18 | 0,09 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 PCR30 | −0,02 | 0,03 | 0,21 | 0,17 | 0,02 | 0,18 |  |  |  |  |  |  |  |  |  |  |  |  |
| 8 PRIMA_QQQ | 0,15 | 0,29 | 0,26 | 0,27 | 0,08 | 0,34 | 0,39 |  |  |  |  |  |  |  |  |  |  |  |
| 9 METALES_03 | 0,04 | 0,18 | 0,06 | 0,05 | 0,06 | −0,02 | −0,11 | 0,06 |  |  |  |  |  |  |  |  |  |  |
| 10 ORO_MADRUGADA | −0,06 | −0,11 | −0,01 | −0,19 | −0,07 | −0,13 | 0,09 | 0,04 | 0,09 |  |  |  |  |  |  |  |  |  |
| 11 ENERGIA_AL_REVES | −0,02 | 0,03 | 0,02 | −0,01 | −0,08 | 0,15 | 0,03 | 0,15 | 0,08 | 0,07 |  |  |  |  |  |  |  |  |
| 12 SIGUE_FED | −0,1 | −0,02 | −0,08 | −0,15 | −0,19 | 0,18 | −0,09 | −0,07 | 0,03 | 0,06 | 0,1 |  |  |  |  |  |  |  |
| 13 TESTIMONIO | 0,08 | −0,11 | 0,06 | 0,01 | −0,05 | 0,01 | 0,07 | 0,07 | 0,01 | 0,03 | −0,02 | −0,07 |  |  |  |  |  |  |
| 14 TESOROS_FIN_MES | 0,12 | −0,07 | −0,14 | −0,09 | −0,0 | −0,05 | −0,04 | −0,02 | 0,03 | 0,04 | −0,05 | −0,01 | 0,11 |  |  |  |  |  |
| 15 TERCER_VIERNES | −0,02 | −0,1 | −0,08 | −0,03 | 0,01 | −0,13 | 0,04 | −0,09 | −0,1 | −0,03 | 0,03 | 0,06 | −0,04 | 0,07 |  |  |  |  |
| 16 ORB_NQ | 0,07 | −0,02 | 0,1 | −0,05 | 0,06 | −0,06 | 0,02 | −0,16 | −0,03 | −0,04 | −0,06 | −0,01 | −0,18 | 0,02 | −0,22 |  |  |  |
| 17 RUPTURA_PREVIA | −0,07 | 0,03 | 0,03 | −0,06 | −0,11 | 0,0 | −0,07 | 0,09 | 0,15 | 0,07 | −0,07 | 0,04 | 0,0 | −0,06 | −0,22 | 0,46 |  |  |
| 18 PANICO | −0,05 | 0,54 | 0,21 | 0,27 | 0,22 | 0,32 | 0,1 | 0,24 | 0,04 | −0,04 | 0,23 | 0,01 | −0,06 | −0,03 | −0,07 | −0,07 | −0,1 |  |

## Qué se aprendió
- Las patas casi no se mueven juntas: correlación media 0,048 en toda la historia, 0,035 en los meses nuevos y −0,031 en el 10 % de los peores meses.
- El grupo que sí va junto es el de comprar índices caídos: REVERSION_DE_DIA, DEVUELVE_CON_MIEDO, IBS_CON_MIEDO e IBS_SESION. 7 de 105 pares pasan de tres décimas.
- Febrero de 2020 solo cuesta −16,37 %, casi todo de IBS_CON_MIEDO (−11,95 %). Sin ese mes el Sharpe sería 0,78; se cuenta, no se descuenta.
- El problema no es la correlación, es que cada pata rinde mucho menos fuera de DESC: las 15 bajan, y cinco quedan en cero o pierden.
- La lista exacta pedida (sin PCR30 ni TERCER_VIERNES) da 3,78 % por año (p 0,1409), y con PÁNICO 3,87 % (p 0,1472).
- Control aparte: 5.714 operaciones de REP y HOLDOUT con precios buscados de nuevo en las velas, 0 diferencias; la suma de la canasta coincide.

## Límites
- No prueba que la canasta no sirva: la mitad del efecto de DESC sigue dentro del intervalo.
- Sacar ahora las patas flojas o ponerle freno a IBS_CON_MIEDO sería ajustar a la lectura.
- REP ya se había visto para IBS por sesión, y HOLDOUT para el IBS del Dow y el Russell.
- NOCHE_ARRIBA, IBS_CON_MIEDO y TESOROS_FIN_MES cruzan noches.
- Los datos de opciones terminan en diciembre de 2025.
- El control de precios no cubre METALES_03, ORB ni ruptura previa, que entran por un disparador, ni las salidas por stop.

## Sin medir
- Canasta con otros pesos o menos patas: no se mide sobre estos datos.
- Encaje de la canasta en una cuenta con sus reglas de pérdida.

Frecuencia: unos 25 días de pata por mes en los meses nuevos.
Diagnóstico de grilla: una canasta fija con riesgo parejo; sin elección de parámetros ni de pesos en esta campaña.
K68: excluye — sesión con empalme, la siguiente y las que siguen a un hueco.
